import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_reply_copy_and_forward_commands(monkeypatch):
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

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    actions, responses = [], []

    class Replied:
        async def copy(self, chat_id):
            actions.append(("copy", chat_id))
        async def forward(self, chat_id):
            actions.append(("forward", chat_id))

    class Message:
        id = 1
        chat_id = 2
        async def get_reply_message(self):
            return Replied()
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        msg.raw_text = ".copy 123"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".forward 456"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions == [("copy", 123), ("forward", 456)]
    assert "کپی شد" in responses[0]
    assert "فوروارد شد" in responses[1]
