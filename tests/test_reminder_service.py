import asyncio

from nexora.reminder_service import ReminderNotifier


def test_reminder_notifier_delivers_and_marks_once():
    class Store:
        def __init__(self):
            self.pending = [(1, "2026-12-26T10:00", "قرار", 99)]
            self.marked = []
        def due_reminders(self):
            return list(self.pending)
        def mark_reminder_notified(self, reminder_id):
            self.marked.append(reminder_id)
            self.pending = []
    async def scenario():
        store = Store()
        sent = []
        async def sender(chat_id, text):
            sent.append((chat_id, text))
        notifier = ReminderNotifier(store, sender, interval_seconds=5)
        notifier.start()
        await asyncio.sleep(0)
        notifier.stop()
        await asyncio.sleep(0)
        assert sent == [(99, "⏰ یادآوری: قرار")]
        assert store.marked == [1]
        assert notifier.task is None
    asyncio.run(scenario())
