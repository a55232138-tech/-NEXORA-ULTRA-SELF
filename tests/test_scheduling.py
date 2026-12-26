import asyncio
from datetime import datetime, timedelta

import pytest

from nexora.scheduling import ScheduledMessageManager


def test_schedule_status_cancel_and_validation():
    async def scenario():
        sent = []
        async def sender(chat_id, text):
            sent.append((chat_id, text))
        manager = ScheduledMessageManager(sender)
        with pytest.raises(ValueError):
            manager.schedule(1, datetime.now().astimezone() + timedelta(seconds=2), "too soon")
        job = manager.schedule(1, datetime.now().astimezone() + timedelta(hours=1), "سلام")
        assert manager.status(1) is job
        with pytest.raises(ValueError):
            manager.schedule(1, datetime.now().astimezone() + timedelta(hours=2), "duplicate")
        assert manager.cancel(1)
        assert not manager.cancel(1)
        manager.stop_all()
        await asyncio.sleep(0)
        assert sent == []
    asyncio.run(scenario())
