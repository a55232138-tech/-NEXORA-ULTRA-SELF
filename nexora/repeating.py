"""Safe per-chat repeating message scheduler for the Soroush Plus adapter."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Awaitable, Callable


@dataclass
class RepeatJob:
    chat_id: int
    text: str
    interval_seconds: int
    sent: int = 0
    task: asyncio.Task | None = None


class RepeatManager:
    """One bounded repeating message per chat; never broadcasts to other chats."""

    MIN_INTERVAL_SECONDS = 300
    MAX_INTERVAL_SECONDS = 86400
    MAX_SENDS = 24
    MAX_TEXT_LENGTH = 1000

    def __init__(self, sender: Callable[[int, str], Awaitable[object]]):
        self.sender = sender
        self.jobs: dict[int, RepeatJob] = {}

    def start(self, chat_id: int, minutes: int, text: str) -> RepeatJob:
        text = text.strip()
        if not text or len(text) > self.MAX_TEXT_LENGTH:
            raise ValueError("متن باید بین ۱ تا ۱۰۰۰ نویسه باشد.")
        if not isinstance(minutes, int) or not 5 <= minutes <= 1440:
            raise ValueError("فاصله باید بین ۵ تا ۱۴۴۰ دقیقه باشد.")
        self.stop(chat_id)
        job = RepeatJob(chat_id, text, minutes * 60)
        self.jobs[chat_id] = job
        job.task = asyncio.create_task(self._run(job))
        return job

    async def _run(self, job: RepeatJob) -> None:
        try:
            while self.jobs.get(job.chat_id) is job and job.sent < self.MAX_SENDS:
                await asyncio.sleep(job.interval_seconds)
                if self.jobs.get(job.chat_id) is not job:
                    break
                await self.sender(job.chat_id, job.text)
                job.sent += 1
        finally:
            if self.jobs.get(job.chat_id) is job:
                self.jobs.pop(job.chat_id, None)

    def stop(self, chat_id: int) -> bool:
        job = self.jobs.pop(chat_id, None)
        if job is None:
            return False
        if job.task and not job.task.done():
            job.task.cancel()
        return True

    def status(self, chat_id: int) -> RepeatJob | None:
        return self.jobs.get(chat_id)

    def stop_all(self) -> None:
        for chat_id in tuple(self.jobs):
            self.stop(chat_id)
