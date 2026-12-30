"""Reminders (notification-3.6), in-app and by Web Push: every hour on the hour and at start-up for everyone, and at once
for food just added or changed (2026-12-11). Email was dropped (2026-11-20). One process only: a second API worker would
run the job twice, harmless because generation skips what was already raised today, but wasteful."""

import logging
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core import events
from app.core.config import settings
from app.core.db import SessionLocal
from app.modules.advisory.application import use_cases
from app.modules.advisory.domain.notifications import Due
from app.modules.advisory.domain.plan import Meal
from app.modules.advisory.infrastructure.plan_repository import meals_of_food
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from app.modules.notification.infrastructure.push import WebPushSender

log = logging.getLogger(__name__)


async def raise_reminders() -> int:
    """Each user's reminders once their chosen hour has come (local time); before it, from midnight on, only for food
    whose day has come today (user decision 2026-12-11). A run that misses the hour (the app was off) still catches up
    later that day: generation skips what was already raised today."""
    total = 0
    now = datetime.now(ZoneInfo(settings.timezone))
    async with SessionLocal() as session:
        advisory, entries, push = (
            SqlAdvisoryRepository(session),
            SqlEntryRepository(session),
            WebPushSender(session),
        )
        planned: dict[uuid.UUID, dict[uuid.UUID, Meal]] = {}  # per kitchen: its members share one menu
        for user_id, household_id, days_before, hour in await advisory.members():
            try:
                if household_id not in planned:
                    planned[household_id] = await meals_of_food(session, household_id)
                total += len(
                    await use_cases.generate_notifications(
                        advisory, entries, user_id, household_id, now.date(), push, days_before, reached_today=now.hour < hour, planned=planned[household_id]
                    )
                )
            except Exception:  # one person's failure must not cost everyone after them this hour's reminders
                log.exception("Reminders failed for user %s", user_id)
                await session.rollback()
    log.info("Raised %d reminders", total)
    return total


async def remind_now(household_id: uuid.UUID, actor: uuid.UUID, entry_ids: list[uuid.UUID]) -> None:
    """Food just scanned, added or changed that needs attention: told at once instead of at tomorrow's daily hour. The
    reminder is in every member's bell; only the person who did it gets the push and the note (user decision
    2026-12-11). Runs after the response, with a session of its own; a failure is logged, the food is stored already."""
    try:
        today = datetime.now(ZoneInfo(settings.timezone)).date()
        async with SessionLocal() as session:
            advisory, entries = SqlAdvisoryRepository(session), SqlEntryRepository(session)
            told: list[Due] = []
            raised = False
            planned = await meals_of_food(session, household_id)
            for user_id, home, days_before, _ in await advisory.members(household_id):
                push = WebPushSender(session) if user_id == actor else None
                made = await use_cases.generate_notifications(
                    advisory, entries, user_id, home, today, push, days_before, only=set(entry_ids), planned=planned
                )
                raised = raised or bool(made)
                if user_id == actor:
                    told = made
        if not raised:
            return  # each event makes every open app of the kitchen load its data again
        # Every open app of the kitchen reloads its bell; the actor's also says it (KitchenSync)
        names = ", ".join(d.name for d in told[:3]) + (" …" if len(told) > 3 else "")
        events.publish(household_id, actor, "stock", "reminded", names or None, len(told))
    except Exception:
        log.exception("Could not remind about entries just changed")


def start() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        raise_reminders,
        "cron",
        minute=0,
        timezone=ZoneInfo(settings.timezone),
        next_run_time=datetime.now(ZoneInfo(settings.timezone)),
        id="reminders",
        max_instances=1,
    )
    scheduler.start()
    return scheduler
