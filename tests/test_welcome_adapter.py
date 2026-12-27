import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_group_welcome_message_sends_on_new_member_event(monkeypatch):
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

    me_filter, join_filter, left_filter = object(), object(), object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(
        me=me_filter, group=object(), private=object(), new_chat_members=join_filter, left_chat_member=left_filter
    )
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None)
    sent = []

    class OwnerMessage:
        chat_id = 333
        is_group = True
        raw_text = ".welcome خوش آمدی به گروه!"
        async def edit(self, text):
            sent.append(text)
        async def reply(self, text):
            sent.append(text)

    class JoinEvent:
        chat_id = 333
        async def reply(self, text):
            sent.append(text)

    async def scenario():
        await captured["handlers"][me_filter](None, OwnerMessage())
        await captured["handlers"][join_filter](None, JoinEvent())
    asyncio.run(scenario())
    assert any("تنظیم شد" in text for text in sent)
    assert any("خوش آمدی به گروه" in text for text in sent)
