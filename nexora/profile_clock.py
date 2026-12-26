"""Optional minute-based profile clock for the account owner."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class ProfileClockManager:
    def __init__(self):
        self.task: asyncio.Task | None = None
        self.field: str | None = None
        self.prefix = ""
        self.timezone = "Asia/Tehran"

    @staticmethod
    def render(prefix: str, timezone_name: str, now: datetime | None = None) -> str:
        tz = ZoneInfo(timezone_name)
        current = now.astimezone(tz) if now and now.tzinfo else (now.replace(tzinfo=tz) if now else datetime.now(tz))
        digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        return prefix + current.strftime("%H:%M").translate(digits)

    async def _run(self, client):
        try:
            tz = ZoneInfo(self.timezone)
            while True:
                now = datetime.now(tz)
                next_minute = now.replace(second=0, microsecond=0) + timedelta(minutes=1)
                await asyncio.sleep(max(0.1, (next_minute - now).total_seconds()))
                value = self.render(self.prefix, self.timezone)
                if self.field == "name":
                    await client.update_profile(first_name=value)
                else:
                    await client.update_profile(about=value)
        except asyncio.CancelledError:
            raise
        except Exception:
            logging.exception("Profile clock stopped after update failure")
            self.task = None

    def start(self, client, field: str, prefix: str = "", timezone_name: str = "Asia/Tehran") -> None:
        field = field.strip().lower()
        if field not in {"name", "bio"}:
            raise ValueError("نوع ساعت باید name یا bio باشد.")
        if len(prefix) > 48:
            raise ValueError("پیشوند ساعت حداکثر ۴۸ نویسه باشد.")
        try:
            ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("منطقه زمانی معتبر نیست.") from exc
        self.stop()
        self.field, self.prefix, self.timezone = field, prefix, timezone_name
        self.task = asyncio.create_task(self._run(client))

    def stop(self) -> bool:
        if not self.task:
            self.field = None
            return False
        self.task.cancel()
        self.task = None
        self.field = None
        return True

    def status(self) -> str:
        if not self.task or self.task.done():
            return "خاموش"
        return f"روشن | مقصد: {self.field} | منطقه زمانی: {self.timezone} | پیشوند: {self.prefix}"
