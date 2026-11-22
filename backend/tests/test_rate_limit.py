import pytest

from app.core.exceptions import TooManyRequests
from app.core.rate_limit import Limit


def test_limit_counts_per_key_and_resets_after_the_window() -> None:
    limit = Limit(2, 60, "slow down")
    limit.hit("a")
    limit.hit("a")
    with pytest.raises(TooManyRequests, match="slow down"):
        limit.hit("a")
    limit.hit("b")  # another user has a window of their own
    limit.window = 0  # the window is over: counting starts again
    limit.hit("a")
