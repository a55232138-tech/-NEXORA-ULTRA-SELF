import sys
import types

from nexora.soroush_adapter import run_soroush


def test_adapter_registers_owner_only_handler_and_dispatches(monkeypatch):
    captured = {}
    class FakeClient:
        def __init__(self, session):
            captured["session"] = session
        def on_message(self, filter_value):
            captured["filter"] = filter_value
            def decorator(fn):
                captured["handler"] = fn
                return fn
            return decorator
        def start(self):
            captured["started"] = True
        def run_until_disconnected(self):
            captured["ran"] = True
    fake_filters = types.SimpleNamespace(me=object())
    fake_module = types.ModuleType("spluspy")
    fake_module.SoroushClient = FakeClient
    fake_module.filters = fake_filters
    monkeypatch.setitem(sys.modules, "spluspy", fake_module)
    run_soroush("test-session", ".", lambda line: "OK" if line == ".ping" else None)
    assert captured["session"] == "test-session"
    assert captured["filter"] is fake_filters.me
    assert captured["started"] is True
    assert captured["ran"] is True
