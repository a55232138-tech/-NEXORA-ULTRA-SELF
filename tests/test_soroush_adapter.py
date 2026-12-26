import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_adapter_registers_owner_only_handler_and_dispatches(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, session):
            captured["session"] = session
            captured["handlers"] = {}
        def on_message(self, filter_value):
            def decorator(fn):
                captured["handlers"][filter_value] = fn
                return fn
            return decorator
        def start(self):
            captured["started"] = True
        def run_until_disconnected(self):
            captured["ran"] = True
    fake_filters = types.SimpleNamespace(me=object(), group=object())
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = fake_filters
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda line: "OK" if line == ".ping" else None)
    assert captured["session"] == "test-session"
    assert fake_filters.me in captured["handlers"]
    assert fake_filters.group in captured["handlers"]
    assert captured["started"] is True
    assert captured["ran"] is True



def test_group_party_handler_replies_to_group_participants(monkeypatch):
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

    group_filter = object()
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = types.SimpleNamespace(me=object(), group=group_filter)
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda _line: None)
    replies = []

    class Message:
        chat_id = 123
        sender_id = 456
        raw_text = ".party start math"
        async def reply(self, text):
            replies.append(text)

    asyncio.run(captured["handlers"][group_filter](None, Message()))
    assert replies and "بازی math شروع شد" in replies[0]
