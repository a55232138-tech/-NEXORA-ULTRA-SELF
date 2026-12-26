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
                due_at TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0,
                chat_id INTEGER, notified INTEGER NOT NULL DEFAULT 0)""")
            reminder_columns = {row[1] for row in db.execute("PRAGMA table_info(reminders)")}
            if "chat_id" not in reminder_columns:
                db.execute("ALTER TABLE reminders ADD COLUMN chat_id INTEGER")
            if "notified" not in reminder_columns:
                db.execute("ALTER TABLE reminders ADD COLUMN notified INTEGER NOT NULL DEFAULT 0")
            db.execute("""CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL,
                created_at TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)""")
            db.execute("""CREATE TABLE IF NOT EXISTS bookmarks(
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                url TEXT NOT NULL, created_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS snippets(
                name TEXT PRIMARY KEY, body TEXT NOT NULL, updated_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS habits(
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
                created_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS habit_checks(
                habit_id INTEGER NOT NULL, check_date TEXT NOT NULL,
                PRIMARY KEY(habit_id,check_date),
                FOREIGN KEY(habit_id) REFERENCES habits(id) ON DELETE CASCADE)""")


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

    def add_reminder(self, due_at: str, body: str, chat_id: int | None = None) -> int:
        due = datetime.fromisoformat(due_at)
        body = body.strip()
        if not body or len(body) > 1000:
            raise ValueError("reminder text must contain 1..1000 characters")
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO reminders(body,due_at,chat_id) VALUES(?,?,?)",
                (body, due.isoformat(timespec="minutes"), chat_id),
            )
            return int(cur.lastrowid)

    def list_reminders(self, limit: int = 20, include_done: bool = False):
        sql = "SELECT id,due_at,body,done FROM reminders"
        if not include_done:
            sql += " WHERE done=0"
        sql += " ORDER BY due_at LIMIT ?"
        with self._connect() as db:
            return db.execute(sql, (self._bounded_limit(limit),)).fetchall()

    def due_reminders(self, now: datetime | None = None):
        current = now or datetime.now().astimezone()
        with self._connect() as db:
            rows = db.execute(
                "SELECT id,due_at,body,chat_id FROM reminders WHERE done=0 AND notified=0 AND chat_id IS NOT NULL"
            ).fetchall()
        due = []
        for row in rows:
            due_at = datetime.fromisoformat(row[1])
            if due_at.tzinfo is None:
                due_at = due_at.replace(tzinfo=current.tzinfo)
            if due_at <= current:
                due.append(row)
        return due

    def mark_reminder_notified(self, reminder_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute(
                "UPDATE reminders SET notified=1 WHERE id=? AND done=0",
                (int(reminder_id),),
            )
            return cur.rowcount > 0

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



    def add_bookmark(self, title: str, url: str) -> int:
        from urllib.parse import urlparse
        title, url = title.strip(), url.strip()
        parsed = urlparse(url)
        if not title or len(title) > 160 or parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("bookmark requires a title and valid http(s) URL")
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO bookmarks(title,url,created_at) VALUES(?,?,?)",
                (title, url, datetime.now().astimezone().isoformat(timespec="seconds")),
            )
            return int(cur.lastrowid)

    def list_bookmarks(self, query: str = "", limit: int = 50):
        with self._connect() as db:
            if query.strip():
                pattern = f"%{query.strip()}%"
                return db.execute(
                    "SELECT id,title,url FROM bookmarks WHERE title LIKE ? OR url LIKE ? ORDER BY id DESC LIMIT ?",
                    (pattern, pattern, self._bounded_limit(limit)),
                ).fetchall()
            return db.execute(
                "SELECT id,title,url FROM bookmarks ORDER BY id DESC LIMIT ?",
                (self._bounded_limit(limit),),
            ).fetchall()

    def delete_bookmark(self, bookmark_id: int) -> bool:
        with self._connect() as db:
            cur = db.execute("DELETE FROM bookmarks WHERE id=?", (int(bookmark_id),))
            return cur.rowcount > 0

    def set_snippet(self, name: str, body: str) -> None:
        name, body = name.strip(), body.strip()
        if not name or len(name) > 80 or not body or len(body) > 4000:
            raise ValueError("snippet name/body length is invalid")
        with self._connect() as db:
            db.execute(
                """INSERT INTO snippets(name,body,updated_at) VALUES(?,?,?)
                   ON CONFLICT(name) DO UPDATE SET body=excluded.body,updated_at=excluded.updated_at""",
                (name, body, datetime.now().astimezone().isoformat(timespec="seconds")),
            )

    def get_snippet(self, name: str):
        with self._connect() as db:
            row = db.execute("SELECT body FROM snippets WHERE name=?", (name.strip(),)).fetchone()
            return row[0] if row else None

    def list_snippets(self):
        with self._connect() as db:
            return db.execute("SELECT name,updated_at FROM snippets ORDER BY name COLLATE NOCASE").fetchall()

    def delete_snippet(self, name: str) -> bool:
        with self._connect() as db:
            cur = db.execute("DELETE FROM snippets WHERE name=?", (name.strip(),))
            return cur.rowcount > 0

    def add_habit(self, name: str) -> int:
        name = name.strip()
        if not name or len(name) > 100:
            raise ValueError("habit name must contain 1..100 characters")
        with self._connect() as db:
            cur = db.execute("INSERT INTO habits(name,created_at) VALUES(?,?)",
                             (name, datetime.now().astimezone().isoformat(timespec="seconds")))
            return int(cur.lastrowid)

    def list_habits(self):
        with self._connect() as db:
            return db.execute("SELECT id,name FROM habits ORDER BY id").fetchall()

    def check_habit(self, habit_id: int, check_date: str | None = None) -> bool:
        check_date = check_date or datetime.now().date().isoformat()
        with self._connect() as db:
            exists = db.execute("SELECT 1 FROM habits WHERE id=?", (int(habit_id),)).fetchone()
            if not exists:
                return False
            cur = db.execute(
                "INSERT OR IGNORE INTO habit_checks(habit_id,check_date) VALUES(?,?)",
                (int(habit_id), check_date),
            )
            return cur.rowcount > 0

    def habit_streak(self, habit_id: int) -> int:
        with self._connect() as db:
            rows = db.execute(
                "SELECT check_date FROM habit_checks WHERE habit_id=? ORDER BY check_date DESC",
                (int(habit_id),),
            ).fetchall()
        dates = {datetime.fromisoformat(row[0]).date() for row in rows}
        if not dates:
            return 0
        today = datetime.now().date()
        cursor = today if today in dates else today.fromordinal(today.toordinal() - 1)
        if cursor not in dates:
            return 0
        streak = 0
        while cursor in dates:
            streak += 1
            cursor = cursor.fromordinal(cursor.toordinal() - 1)
        return streak

def local_time(zone: str) -> str:
    now = datetime.now(ZoneInfo(zone))
    return now.strftime("%Y-%m-%d %H:%M:%S %Z")