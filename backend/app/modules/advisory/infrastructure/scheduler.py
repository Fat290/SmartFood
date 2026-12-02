"""In-process scheduler (notification-3.6): raise reminders for every user at start-up and then hourly, in-app and
by Web Push to subscribed devices. Email was dropped (2026-11-20). One process only: a second API worker would run the job twice, harmless
because generation skips what was already raised today, but wasteful."""

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import settings
from app.core.db import SessionLocal
from app.modules.advisory.application import use_cases
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.inventory.infrastructure.repository import SqlEntryRepository
from app.modules.notification.infrastructure.push import WebPushSender

log = logging.getLogger(__name__)


async def raise_reminders() -> int:
    """Each user's reminders once their chosen hour has come (local time). A run that misses the hour (the app was
    off) still catches up later that day: generation skips what was already raised today."""
    total = 0
    now = datetime.now(ZoneInfo(settings.timezone))
    async with SessionLocal() as session:
        advisory, entries, push = (
            SqlAdvisoryRepository(session),
            SqlEntryRepository(session),
            WebPushSender(session),
        )
        for user_id, household_id, days_before, hour in await advisory.members():
            if now.hour >= hour:
                total += await use_cases.generate_notifications(
                    advisory,
                    entries,
                    user_id,
                    household_id,
                    now.date(),
                    push,
                    days_before,
                )
    log.info("Raised %d reminders", total)
    return total


def start() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        raise_reminders,
        "interval",
        hours=1,
        next_run_time=datetime.now(),
        id="reminders",
        max_instances=1,
    )
    scheduler.start()
    return scheduler
