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

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def add_note(self, body: str) -> int:
        body = body.strip()
        if not body or len(body) > 2000:
            raise ValueError("note must contain 1..2000 characters")
        with self._connect() as db:
            cur = db.execute("INSERT INTO notes(body,created_at) VALUES(?,?)",
                             (body, datetime.now().astimezone().isoformat(timespec="seconds")))
            return int(cur.lastrowid)

    def list_notes(self, limit: int = 20) -> list[tuple[int,str]]:
        with self._connect() as db:
            return db.execute("SELECT id,body FROM notes ORDER BY id DESC LIMIT ?",
                              (max(1,min(limit,100)),)).fetchall()

    def add_reminder(self, due_at: str, body: str) -> int:
        due = datetime.fromisoformat(due_at)
        body = body.strip()
        if not body or len(body) > 1000:
            raise ValueError("reminder text must contain 1..1000 characters")
        with self._connect() as db:
            cur = db.execute("INSERT INTO reminders(body,due_at) VALUES(?,?)",
                             (body, due.isoformat(timespec="minutes")))
            return int(cur.lastrowid)

    def list_reminders(self, limit: int = 20) -> list[tuple[int,str,str,int]]:
        with self._connect() as db:
            return db.execute("SELECT id,due_at,body,done FROM reminders ORDER BY due_at LIMIT ?",
                              (max(1,min(limit,100)),)).fetchall()

def local_time(zone: str) -> str:
    now = datetime.now(ZoneInfo(zone))
    return now.strftime("%Y-%m-%d %H:%M:%S %Z")
