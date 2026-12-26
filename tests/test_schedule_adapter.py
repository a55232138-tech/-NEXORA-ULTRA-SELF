import asyncio
import sys
import types
from datetime import datetime, timedelta

from nexora.soroush_adapter import run_soroush


def test_owner_can_schedule_and_cancel_one_group_message(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, _session):
            self.handlers = captured.setdefault("handlers", {})
        def on_message(self, filter_value):
            def decorator(fn):
                self.handlers[filter_value] = fn
                return fn
            return decorator
        def start(self):
            pass
        def run_until_disconnected(self):
            pass

    me_filter, group_filter = object(), object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=group_filter, private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _line: None)
    replies = []

    class Message:
        chat_id = 987
        is_group = False
        is_channel = True
        async def edit(self, text):
            replies.append(text)
        async def reply(self, text):
            replies.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".schedule " + (datetime.now().astimezone() + timedelta(minutes=5)).isoformat(timespec="minutes") + "|جلسه شروع شد"
        await captured["handlers"][me_filter](None, msg)
        assert any("زمان‌بندی شد" in item for item in replies)
        msg.raw_text = ".schedule status"
        await captured["handlers"][me_filter](None, msg)
        assert any("زمان ارسال" in item for item in replies)
        msg.raw_text = ".schedule stop"
        await captured["handlers"][me_filter](None, msg)
        assert any("لغو شد" in item for item in replies)
    asyncio.run(scenario())
