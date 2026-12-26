"""Local productivity storage. Data stays in nexora_data.sqlite3 on this device."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


class ProductivityStore:
    def __init__(self, db_path: str | Path = "nexora_data.sqlite3"):
        self.db_path = str(db_path)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS notes(
                id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL,
                created_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS reminders(
                id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL,
                due_at TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)""")
            db.execute("""CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL,
                created_at TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)""")

    def _connect(self):
        return sqlite3.connect(self.db_path)

    @staticmethod
    def _bounded_limit(limit: int) -> int:
        return max(1, min(int(limit), 100))

    def add_note(self, body: str) -> int:
        body = body.strip()
        if not body or len(body) > 2000:
            raise ValueError("note must contain 1..2000 characters")
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO notes(body,created_at) VALUES(?,?)",
                (body, datetime.now().astimezone().isoformat(timespec="seconds")),
            )
            return int(cur.lastrowid)

    def list_notes(self, limit: int = 20) -> list[tuple[int, str]]:
        with self._connect() as db:
            return db.execute(
                "SELECT id,body FROM notes ORDER BY id DESC LIMIT ?",
                (self._bounded_limit(limit),),
            ).fetchall()

    def search_notes(self, query: str, limit: int = 20) -> list[tuple[int, str]]:
        query = query.strip()
        if not query:
            return []
        with self._connect() as db:
            return db.execute(
                "SELECT id,body FROM notes WHERE body LIKE ? ORDER BY id DESC LIMIT ?",
                (f"%{query}%", self._bounded_limit(limit)),
            ).fetchall()

    def delete_note(self, note_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute("DELETE FROM notes WHERE id=?", (int(note_id),))
            return cur.rowcount > 0

    def add_reminder(self, due_at: str, body: str) -> int:
        due = datetime.fromisoformat(due_at)
        body = body.strip()
        if not body or len(body) > 1000:
            raise ValueError("reminder text must contain 1..1000 characters")
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO reminders(body,due_at) VALUES(?,?)",
                (body, due.isoformat(timespec="minutes")),
            )
            return int(cur.lastrowid)

    def list_reminders(self, limit: int = 20, include_done: bool = False):
        sql = "SELECT id,due_at,body,done FROM reminders"
        if not include_done:
            sql += " WHERE done=0"
        sql += " ORDER BY due_at LIMIT ?"
        with self._connect() as db:
            return db.execute(sql, (self._bounded_limit(limit),)).fetchall()

    def complete_reminder(self, reminder_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute(
                "UPDATE reminders SET done=1 WHERE id=?", (int(reminder_id),)
            )
            return cur.rowcount > 0

    def add_task(self, body: str) -> int:
        body = body.strip()
        if not body or len(body) > 1000:
            raise ValueError("task must contain 1..1000 characters")
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO tasks(body,created_at) VALUES(?,?)",
                (body, datetime.now().astimezone().isoformat(timespec="seconds")),
            )
            return int(cur.lastrowid)

    def list_tasks(self, include_done: bool = False, limit: int = 50):
        sql = "SELECT id,body,done FROM tasks"
        if not include_done:
            sql += " WHERE done=0"
        sql += " ORDER BY id DESC LIMIT ?"
        with self._connect() as db:
            return db.execute(sql, (self._bounded_limit(limit),)).fetchall()

    def complete_task(self, task_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute("UPDATE tasks SET done=1 WHERE id=?", (int(task_id),))
            return cur.rowcount > 0

    def delete_task(self, task_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute("DELETE FROM tasks WHERE id=?", (int(task_id),))
            return cur.rowcount > 0


def local_time(zone: str) -> str:
    now = datetime.now(ZoneInfo(zone))
    return now.strftime("%Y-%m-%d %H:%M:%S %Z")
