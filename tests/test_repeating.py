import asyncio
import pytest

from nexora.repeating import RepeatManager


def test_repeat_rejects_short_interval_and_empty_text():
    manager = RepeatManager(lambda _chat, _text: None)
    with pytest.raises(ValueError):
        manager.start(123, 1, "سلام")
    with pytest.raises(ValueError):
        manager.start(123, 5, "  ")


def test_repeat_job_is_scoped_and_can_be_stopped():
    async def scenario():
        sent = []

        async def sender(chat_id, text):
            sent.append((chat_id, text))

        manager = RepeatManager(sender)
        job = manager.start(1001, 5, "اطلاعیه")
        assert manager.status(1001) is job
        assert manager.status(1002) is None
        assert manager.stop(1001) is True
        await asyncio.sleep(0)
        assert manager.status(1001) is None
        assert sent == []

    asyncio.run(scenario())


def test_repeat_interval_upper_bound():
    manager = RepeatManager(lambda _chat, _text: None)
    with pytest.raises(ValueError):
        manager.start(123, 1441, "متن")
