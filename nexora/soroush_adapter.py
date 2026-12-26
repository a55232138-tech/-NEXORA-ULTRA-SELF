"""SplusPy adapter. Commands are handled only on messages sent by the account owner."""
from __future__ import annotations

from typing import Callable


def run_soroush(session_name: str, prefix: str, dispatch: Callable[[str], str | None]) -> None:
    try:
        from spluspy import SoroushClient, filters
    except ImportError as exc:
        raise RuntimeError("SplusPy نصب نیست؛ ابتدا pip install -r requirements.txt را اجرا کن.") from exc

    client = SoroushClient(session_name)

    @client.on_message(filters.me)
    async def on_own_message(_client, message):
        raw = getattr(message, "raw_text", None) or getattr(message, "text", "") or ""
        if not raw.startswith(prefix):
            return
        response = dispatch(raw)
        if response:
            await message.reply(response)

    print("اتصال NEXORA به سروش‌پلاس در حال اجراست.")
    client.run_until_disconnected()
