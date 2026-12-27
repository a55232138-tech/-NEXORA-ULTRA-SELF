import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_promote_and_demote_single_group_member(monkeypatch):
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
        async def edit_admin(self, chat_id, user_id, **kwargs):
            actions.append((chat_id, user_id, kwargs))

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class Message:
        chat_id = 321
        is_group = True
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".promote 123"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".demote 123"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions == [(321, 123, {"is_admin": True}), (321, 123, {"is_admin": False})]
    assert "مدیر شد" in responses[0]
    assert "برداشته شد" in responses[1]
