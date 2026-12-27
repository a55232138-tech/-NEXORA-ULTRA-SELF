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


def test_scheduled_message_is_delivered_and_removed():
    async def scenario():
        sent = []
        async def sender(chat_id, text):
            sent.append((chat_id, text))
        manager = ScheduledMessageManager(sender)
        manager.MIN_DELAY_SECONDS = 0.01
        manager.schedule(9, datetime.now().astimezone() + timedelta(seconds=0.05), "scheduled")
        await asyncio.sleep(0.1)
        assert sent == [(9, "scheduled")]
        assert manager.status(9) is None
    asyncio.run(scenario())


def test_scheduled_jobs_persist_and_restore_after_restart(tmp_path):
    async def scenario():
        path = tmp_path / "scheduled.sqlite3"
        async def sender(_chat_id, _text):
            raise AssertionError("far-future test job must not be sent")
        first = ScheduledMessageManager(sender, path)
        first.schedule(77, datetime.now().astimezone() + timedelta(hours=2), "پیام پایدار")
        first.shutdown()

        reopened = ScheduledMessageManager(sender, path)
        restored_status = reopened.status(77)
        assert restored_status is not None
        assert restored_status.text == "پیام پایدار"
        assert restored_status.task is None
        assert reopened.restore() == 1
        assert reopened.status(77).task is not None
        assert reopened.cancel(77)
        assert reopened.status(77) is None
        reopened.shutdown()

    asyncio.run(scenario())
