import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_repeat_command_still_starts_group_schedule(monkeypatch):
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
        async def send_message(self, chat_id, text):
            pass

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
        raw_text = ".repeat 5|hello"
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert any("زمان‌بندی همین گروه ثبت شد" in text for text in responses)
