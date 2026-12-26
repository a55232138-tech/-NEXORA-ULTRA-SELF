import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_block_and_unblock_are_single_user_operations(monkeypatch):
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
        async def block_user(self, user_id):
            actions.append(("block", user_id))
            return True
        async def unblock_user(self, user_id):
            actions.append(("unblock", user_id))
            return True

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    responses = []

    class Message:
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".block 123"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".unblock 456"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions == [("block", 123), ("unblock", 456)]
    assert "مسدود شد" in responses[0]
    assert "برداشته شد" in responses[1]
