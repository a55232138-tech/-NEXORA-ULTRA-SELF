"""Background delivery for chat-bound reminders."""
from __future__ import annotations

import asyncio
import logging


class ReminderNotifier:
    def __init__(self, store, sender, interval_seconds: int = 15):
        self.store = store
        self.sender = sender
        self.interval_seconds = max(5, int(interval_seconds))
        self.task: asyncio.Task | None = None

    def start(self) -> None:
        if self.task and not self.task.done():
            return
        self.task = asyncio.create_task(self._run())

    async def _run(self):
        try:
            while True:
                for reminder_id, due_at, body, chat_id in self.store.due_reminders():
                    try:
                        await self.sender(chat_id, f"⏰ یادآوری: {body}")
                    except Exception:
                        logging.exception("Reminder delivery failed: %s", reminder_id)
                        continue
                    self.store.mark_reminder_notified(reminder_id)
                await asyncio.sleep(self.interval_seconds)
        except asyncio.CancelledError:
            raise
        finally:
            self.task = None

    def stop(self) -> bool:
        if not self.task:
            return False
        self.task.cancel()
        self.task = None
        return True
