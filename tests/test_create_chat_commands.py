import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_create_group_and_channel_commands(monkeypatch):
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
        async def create_channel(self, title, about=""):
            actions.append(("channel", title, about))
        async def create_group(self, title, users):
            actions.append(("group", title, users))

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
        msg.raw_text = ".createchannel اخبار|کانال اطلاع‌رسانی"
        await captured["handlers"][me_filter](None, msg)
        msg.raw_text = ".creategroup تیم|123,456"
        await captured["handlers"][me_filter](None, msg)
    asyncio.run(scenario())
    assert actions == [("channel", "اخبار", "کانال اطلاع‌رسانی"), ("group", "تیم", [123, 456])]
    assert "کانال ساخته شد" in responses[0]
    assert "گروه ساخته شد" in responses[1]
