"""The live change feed: an open app hears its own kitchen's changes, not another's, and unsubscribes when it goes."""

import asyncio
import json
import uuid

import pytest

from app.core import events


async def _always() -> bool:
    return True


async def test_a_kitchen_hears_only_its_own_changes() -> None:
    mine, other, who = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    feed = events.stream(mine, _always)
    assert await anext(feed) == ": connected\n\n"
    pending = asyncio.ensure_future(anext(feed))
    await asyncio.sleep(0)
    events.publish(other, who, "stock", "added", "Milk")  # another kitchen: never arrives here
    events.publish(mine, who, "shopping", "added", "Eggs")
    line = await asyncio.wait_for(pending, 1)
    assert json.loads(line.removeprefix("data: ")) == {"area": "shopping", "action": "added", "name": "Eggs", "count": None, "by": str(who)}
    await feed.aclose()
    assert mine not in events._subscribers  # a closed tab leaves nothing behind


async def test_a_feed_ends_when_its_reader_leaves_the_kitchen(monkeypatch: pytest.MonkeyPatch) -> None:
    """Asked again each ping: someone moved out of the kitchen (or deleted) stops hearing it."""
    monkeypatch.setattr(events, "PING_SECONDS", 0.01)
    member = [True]

    async def allowed() -> bool:
        return member[0]

    kitchen = uuid.uuid4()
    feed = events.stream(kitchen, allowed)
    assert await anext(feed) == ": connected\n\n"
    assert await anext(feed) == ": ping\n\n"  # still a member
    member[0] = False
    with pytest.raises(StopAsyncIteration):
        await anext(feed)
    assert kitchen not in events._subscribers
