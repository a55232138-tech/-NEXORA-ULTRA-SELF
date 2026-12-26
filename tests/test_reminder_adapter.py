import asyncio
import sys
import types

from nexora.soroush_adapter import run_soroush


def test_remind_command_binds_reminder_to_current_chat(monkeypatch):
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
    added = []
    class Store:
        def add_reminder(self, due, body, chat_id=None):
            added.append((due, body, chat_id))
            return 42
        def due_reminders(self):
            return []
        def mark_reminder_notified(self, _id):
            pass
    run_soroush("test-session", ".", lambda _raw: None, "Asia/Tehran", Store())
    responses = []

    class Message:
        chat_id = 789
        raw_text = ".remind 2027-01-01T10:30 جلسه"
        async def edit(self, text):
            responses.append(text)
        async def reply(self, text):
            responses.append(text)

    asyncio.run(captured["handlers"][me_filter](None, Message()))
    assert added == [("2027-01-01T10:30", "جلسه", 789)]
    assert "در همین گفتگو ثبت شد" in responses[-1]
