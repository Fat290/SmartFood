"""Live changes per household (2026-11-27): when someone adds, scans, uses or throws away food, or edits the shared
cart, every open app of that kitchen hears about it at once (server-sent events) and reloads what changed.

shortcut: the subscribers live in this process, so it works with one backend process (uvicorn without workers, as the
project runs); with several workers or servers, carry the events over Postgres LISTEN/NOTIFY or Redis instead."""

import asyncio
import json
import time
import uuid
from collections import defaultdict
from collections.abc import AsyncGenerator, Awaitable, Callable
from typing import Literal

PING_SECONDS = 25  # a comment line now and then, so proxies do not close an idle stream

Area = Literal["stock", "shopping", "household", "plan"]

_subscribers: dict[uuid.UUID, set[asyncio.Queue[str]]] = defaultdict(set)


def publish(household_id: uuid.UUID, by: uuid.UUID, area: Area, action: str, name: str | None = None, count: int | None = None) -> None:
    """Tell the kitchen's open apps; call it after the change is committed. A full queue (a stuck tab) skips it."""
    data = json.dumps({"area": area, "action": action, "name": name, "count": count, "by": str(by)})
    for queue in list(_subscribers.get(household_id, ())):
        if not queue.full():
            queue.put_nowait(data)


async def stream(household_id: uuid.UUID, allowed: Callable[[], Awaitable[bool]]) -> AsyncGenerator[str]:
    """The event-stream text for one open app: `data:` lines for changes, comment lines to keep it alive. `allowed`
    is asked again every PING_SECONDS: someone removed from the kitchen, or whose account is gone, stops hearing it."""
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
    _subscribers[household_id].add(queue)
    checked = time.monotonic()
    try:
        yield ": connected\n\n"
        while True:
            try:
                line = f"data: {await asyncio.wait_for(queue.get(), PING_SECONDS)}\n\n"
            except TimeoutError:
                line = ": ping\n\n"
            if time.monotonic() - checked >= PING_SECONDS:
                if not await allowed():
                    return
                checked = time.monotonic()
            yield line
    finally:
        _subscribers[household_id].discard(queue)
        if not _subscribers[household_id]:
            del _subscribers[household_id]
