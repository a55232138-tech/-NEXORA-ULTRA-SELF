"""Private-chat auto reply controlled by the account owner."""
from __future__ import annotations

import time


class AutoReplyManager:
    def __init__(self, cooldown_seconds: int = 1800):
        self.cooldown_seconds = max(60, int(cooldown_seconds))
        self.enabled = False
        self.text = ""
        self.last_sent: dict[int, float] = {}

    def enable(self, text: str) -> None:
        text = text.strip()
        if not text or len(text) > 1000:
            raise ValueError("متن پاسخ خودکار باید بین ۱ تا ۱۰۰۰ نویسه باشد.")
        self.text = text
        self.enabled = True
        self.last_sent.clear()

    def disable(self) -> None:
        self.enabled = False
        self.last_sent.clear()

    def response_for(self, sender_id: int, now: float | None = None) -> str | None:
        if not self.enabled or not self.text:
            return None
        current = time.monotonic() if now is None else float(now)
        previous = self.last_sent.get(int(sender_id))
        if previous is not None and current - previous < self.cooldown_seconds:
            return None
        self.last_sent[int(sender_id)] = current
        return self.text

    def status(self) -> str:
        return f"روشن: {self.text}" if self.enabled else "خاموش"
