"""Per-group welcome and goodbye messages, optionally persisted in SQLite."""
from __future__ import annotations

import sqlite3


class GroupWelcomeManager:
    def __init__(self, db_path=None):
        self.db_path = str(db_path) if db_path is not None else None
        self.messages = {}
        self.goodbyes = {}
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS group_welcome_messages(
                        group_id INTEGER PRIMARY KEY,
                        welcome TEXT,
                        goodbye TEXT
                    )
                """)
                for group_id, welcome, goodbye in db.execute(
                    "SELECT group_id,welcome,goodbye FROM group_welcome_messages"
                ):
                    if welcome:
                        self.messages[int(group_id)] = welcome
                    if goodbye:
                        self.goodbyes[int(group_id)] = goodbye

    def _save(self, group_id: int) -> None:
        if not self.db_path:
            return
        welcome = self.messages.get(int(group_id))
        goodbye = self.goodbyes.get(int(group_id))
        with sqlite3.connect(self.db_path) as db:
            if welcome or goodbye:
                db.execute("""
                    INSERT INTO group_welcome_messages(group_id,welcome,goodbye)
                    VALUES(?,?,?)
                    ON CONFLICT(group_id) DO UPDATE SET
                        welcome=excluded.welcome, goodbye=excluded.goodbye
                """, (int(group_id), welcome, goodbye))
            else:
                db.execute("DELETE FROM group_welcome_messages WHERE group_id=?", (int(group_id),))

    def set(self, group_id: int, text: str) -> None:
        text = text.strip()
        if not text or len(text) > 500:
            raise ValueError("متن خوش‌آمدگویی باید بین ۱ تا ۵۰۰ نویسه باشد.")
        self.messages[int(group_id)] = text
        self._save(group_id)

    def disable(self, group_id: int) -> bool:
        removed = self.messages.pop(int(group_id), None) is not None
        self._save(group_id)
        return removed

    def get(self, group_id: int) -> str | None:
        return self.messages.get(int(group_id))

    def set_goodbye(self, group_id: int, text: str) -> None:
        text = text.strip()
        if not text or len(text) > 500:
            raise ValueError("متن خداحافظی باید بین ۱ تا ۵۰۰ نویسه باشد.")
        self.goodbyes[int(group_id)] = text
        self._save(group_id)

    def disable_goodbye(self, group_id: int) -> bool:
        removed = self.goodbyes.pop(int(group_id), None) is not None
        self._save(group_id)
        return removed

    def get_goodbye(self, group_id: int) -> str | None:
        return self.goodbyes.get(int(group_id))
