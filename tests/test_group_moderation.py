import asyncio
import sys
import types
from datetime import datetime, timedelta

from nexora.soroush_adapter import run_soroush


def test_single_user_group_moderation_commands(monkeypatch):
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
        async def edit_permissions(self, chat_id, user_id, **kwargs):
            actions.append(("permissions", chat_id, user_id, kwargs))
        async def kick_participant(self, chat_id, user_id):
            actions.append(("kick", chat_id, user_id))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class Message:
        chat_id = 222
        is_group = True
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".mute 123 15"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".unmute 123"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".kick 456"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions[0][0:3] == ("permissions", 222, 123)
    assert actions[0][3]["send_messages"] is False
    assert actions[0][3]["until_date"] > datetime.now().astimezone() - timedelta(minutes=1)
    assert actions[1][3]["send_messages"] is True
    assert actions[2] == ("kick", 222, 456)
    assert "15 دقیقه" in responses[0]
    assert "برداشته شد" in responses[1]
    assert "اخراج شد" in responses[2]
