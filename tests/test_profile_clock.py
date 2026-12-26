import asyncio
from datetime import datetime, timezone

import pytest

from nexora.profile_clock import ProfileClockManager


def test_profile_clock_render_and_validation():
    now = datetime(2026, 12, 26, 9, 5, tzinfo=timezone.utc)
    assert ProfileClockManager.render("ساعت ", "UTC", now) == "ساعت ۰۹:۰۵"
    clock = ProfileClockManager()
    with pytest.raises(ValueError):
        clock.start(object(), "invalid")
    with pytest.raises(ValueError):
        clock.start(object(), "name", "x" * 49)
    with pytest.raises(ValueError):
        clock.start(object(), "bio", timezone_name="Not/AZone")


def test_profile_clock_start_stop_lifecycle():
    class FakeClient:
        async def update_profile(self, **kwargs):
            pass
    async def scenario():
        clock = ProfileClockManager()
        clock.start(FakeClient(), "name", "NEXORA ", "UTC")
        assert "روشن" in clock.status()
        assert clock.stop()
        assert clock.status() == "خاموش"
        assert not clock.stop()
    asyncio.run(scenario())
