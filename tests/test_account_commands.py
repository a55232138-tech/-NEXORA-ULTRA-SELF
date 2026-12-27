import asyncio
import sys
import types
from types import SimpleNamespace

from nexora.soroush_adapter import run_soroush


def test_username_join_and_leave_commands(monkeypatch):
    captured = {}
    actions = []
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
        async def update_username(self, username):
            actions.append(("username", username))
        async def join_chat(self, chat):
            actions.append(("join", chat))
            return SimpleNamespace(title="گروه")
        async def leave_chat(self, chat):
            actions.append(("leave", chat))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class Message:
        chat_id = 999
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".username @nexora"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".join https://splus.ir/invite"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".leave"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions == [("username", "nexora"), ("join", "https://splus.ir/invite"), ("leave", 999)]
    assert "به‌روزرسانی شد" in responses[0]
    assert "گروه" in responses[1]
    assert "خروج" in responses[2]
