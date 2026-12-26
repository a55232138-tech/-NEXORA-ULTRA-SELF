"""One-shot group message scheduler; tasks are local to the running process."""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class ScheduledJob:
    chat_id: int
    run_at: datetime
    text: str
    task: asyncio.Task


class ScheduledMessageManager:
    MIN_DELAY_SECONDS = 10
    MAX_DELAY_SECONDS = 30 * 24 * 60 * 60
    MAX_TEXT_LENGTH = 4000

    def __init__(self, sender):
        self.sender = sender
        self.jobs: dict[int, ScheduledJob] = {}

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
        task = asyncio.create_task(self._deliver(chat_id, delay, text))
        job = ScheduledJob(chat_id, run_at, text, task)
        self.jobs[chat_id] = job
        return job

    async def _deliver(self, chat_id: int, delay: float, text: str):
        try:
            await asyncio.sleep(delay)
            await self.sender(chat_id, text)
        except asyncio.CancelledError:
            raise
        except Exception:
            logging.exception("Scheduled message delivery failed for chat %s", chat_id)
        finally:
            self.jobs.pop(chat_id, None)

    def cancel(self, chat_id: int) -> bool:
        job = self.jobs.pop(chat_id, None)
        if not job:
            return False
        job.task.cancel()
        return True

    def status(self, chat_id: int) -> ScheduledJob | None:
        return self.jobs.get(chat_id)

    def stop_all(self) -> None:
        for chat_id in list(self.jobs):
            self.cancel(chat_id)
