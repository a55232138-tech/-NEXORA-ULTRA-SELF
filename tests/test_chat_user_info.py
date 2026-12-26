import asyncio
import sys
import types
from types import SimpleNamespace

from nexora.soroush_adapter import run_soroush


def test_chat_and_user_info_commands(monkeypatch):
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
        async def get_chat(self, chat_id):
            return SimpleNamespace(title="گروه آزمایشی", participants_count=12)
        async def get_user(self, user_id):
            return SimpleNamespace(id=user_id, first_name="علی", last_name="رضایی", username="ali")

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class Message:
        chat_id = 222
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".chatinfo"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".userinfo 123"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert "گروه آزمایشی" in responses[0] and "اعضا: 12" in responses[0]
    assert "علی رضایی" in responses[1] and "@ali" in responses[1]
