import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_profile_clock_commands_start_status_and_stop(monkeypatch):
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
        async def update_profile(self, **kwargs):
            pass

    me_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=me_filter, group=object(), private=object(), new_chat_members=object(), left_chat_member=object())
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _raw: None, "UTC")
    responses = []

    class Message:
        raw_text = ".clock name|NEXORA"
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    async def scenario():
        msg = Message()
        await captured["handlers"][me_filter](None, msg)
        assert "فعال شد" in responses[-1]
        msg.raw_text = ".clock status"
        await captured["handlers"][me_filter](None, msg)
        assert "روشن" in responses[-1]
        msg.raw_text = ".clock off"
        await captured["handlers"][me_filter](None, msg)
        assert "خاموش شد" in responses[-1]
    asyncio.run(scenario())
