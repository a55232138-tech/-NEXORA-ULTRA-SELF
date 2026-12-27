"""Persistent one-shot message scheduler for chats the account may post to."""
from __future__ import annotations

import asyncio
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class ScheduledJob:
    chat_id: int
    run_at: datetime
    text: str
    task: asyncio.Task | None = None


class ScheduledMessageManager:
    MIN_DELAY_SECONDS = 10
    MAX_DELAY_SECONDS = 30 * 24 * 60 * 60
    MAX_TEXT_LENGTH = 4000

    def __init__(self, sender, db_path=None):
        self.sender = sender
        self.db_path = str(db_path) if db_path is not None else None
        self.jobs: dict[int, ScheduledJob] = {}
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS scheduled_messages(
                        chat_id INTEGER PRIMARY KEY,
                        run_at TEXT NOT NULL,
                        text TEXT NOT NULL
                    )
                """)

    def _save(self, chat_id: int, run_at: datetime, text: str) -> None:
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("""
                    INSERT INTO scheduled_messages(chat_id,run_at,text) VALUES(?,?,?)
                    ON CONFLICT(chat_id) DO UPDATE SET run_at=excluded.run_at,text=excluded.text
                """, (int(chat_id), run_at.isoformat(), text))

    def _delete(self, chat_id: int) -> None:
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                db.execute("DELETE FROM scheduled_messages WHERE chat_id=?", (int(chat_id),))

    def restore(self) -> int:
        """Restore persisted jobs; call only from an active asyncio event loop."""
        if not self.db_path:
            return 0
        with sqlite3.connect(self.db_path) as db:
            rows = db.execute(
                "SELECT chat_id,run_at,text FROM scheduled_messages"
            ).fetchall()
        restored = 0
        now = datetime.now().astimezone()
        for chat_id, run_at_text, text in rows:
            chat_id = int(chat_id)
            if chat_id in self.jobs:
                continue
            run_at = datetime.fromisoformat(run_at_text)
            if run_at.tzinfo is None:
                run_at = run_at.replace(tzinfo=now.tzinfo)
            delay = max(0.0, (run_at - now).total_seconds())
            task = asyncio.create_task(self._deliver(chat_id, delay, text))
            self.jobs[chat_id] = ScheduledJob(chat_id, run_at, text, task)
            restored += 1
        return restored

    def schedule(self, chat_id: int, run_at: datetime, text: str) -> ScheduledJob:
        text = text.strip()
        now = datetime.now().astimezone()
        if run_at.tzinfo is None:
            run_at = run_at.replace(tzinfo=now.tzinfo)
        delay = (run_at - now).total_seconds()
        if delay < self.MIN_DELAY_SECONDS or delay > self.MAX_DELAY_SECONDS:
            raise ValueError("زمان باید حداقل ۱۰ ثانیه و حداکثر ۳۰ روز بعد باشد.")
        if not text or len(text) > self.MAX_TEXT_LENGTH:
            raise ValueError("متن پیام باید بین ۱ تا ۴۰۰۰ نویسه باشد.")
        if chat_id in self.jobs:
            raise ValueError("برای این گروه از قبل پیام زمان‌بندی‌شده وجود دارد.")
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                exists = db.execute(
                    "SELECT 1 FROM scheduled_messages WHERE chat_id=?", (int(chat_id),)
                ).fetchone()
            if exists:
                raise ValueError("برای این گروه از قبل پیام زمان‌بندی‌شده وجود دارد.")
        self._save(chat_id, run_at, text)
        task = asyncio.create_task(self._deliver(chat_id, delay, text))
        job = ScheduledJob(chat_id, run_at, text, task)
        self.jobs[chat_id] = job
        return job

    async def _deliver(self, chat_id: int, delay: float, text: str):
        delivered = False
        try:
            await asyncio.sleep(delay)
            await self.sender(chat_id, text)
            delivered = True
        except asyncio.CancelledError:
            raise
        except Exception:
            logging.exception("Scheduled message delivery failed for chat %s", chat_id)
        finally:
            self.jobs.pop(chat_id, None)
            if delivered:
                self._delete(chat_id)

    def cancel(self, chat_id: int) -> bool:
        job = self.jobs.pop(chat_id, None)
        persisted = False
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                cur = db.execute("DELETE FROM scheduled_messages WHERE chat_id=?", (int(chat_id),))
                persisted = cur.rowcount > 0
        if job and job.task and not job.task.done():
            job.task.cancel()
        return job is not None or persisted

    def status(self, chat_id: int) -> ScheduledJob | None:
        job = self.jobs.get(int(chat_id))
        if job:
            return job
        if self.db_path:
            with sqlite3.connect(self.db_path) as db:
                row = db.execute(
                    "SELECT run_at,text FROM scheduled_messages WHERE chat_id=?",
                    (int(chat_id),),
                ).fetchone()
            if row:
                run_at = datetime.fromisoformat(row[0])
                return ScheduledJob(int(chat_id), run_at, row[1], None)
        return None

    def shutdown(self) -> None:
        """Cancel in-process tasks but keep pending rows for the next startup."""
        for job in tuple(self.jobs.values()):
            if job.task and not job.task.done():
                job.task.cancel()
        self.jobs.clear()

    def stop_all(self) -> None:
        for chat_id in tuple(self.jobs):
            self.cancel(chat_id)
