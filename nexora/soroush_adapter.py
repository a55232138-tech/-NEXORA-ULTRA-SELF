"""SplusPy adapter. Account-management commands run only from the owner's messages."""
from __future__ import annotations

from typing import Callable


async def _account_command(client, message, raw: str):
    command, _, args = raw.partition(" ")
    args = args.strip()
    if command == ".me":
        me = await client.get_me()
        return f"👤 حساب متصل: {getattr(me, 'first_name', '')} | شناسه: {getattr(me, 'id', 'نامشخص')}"
    if command == ".dialogs":
        dialogs = await client.get_dialogs(limit=50)
        rows = []
        for item in dialogs:
            entity = getattr(item, "entity", None)
            title = (getattr(entity, "title", None) or
                     " ".join(filter(None, [getattr(entity, "first_name", None),
                                             getattr(entity, "last_name", None)])) or "بدون عنوان")
            peer_id = getattr(entity, "id", "؟")
            rows.append(f"{peer_id} — {title}")
        return "💬 گفتگوهای اخیر:\n" + ("\n".join(rows) if rows else "گفتگویی پیدا نشد.")
    if command == ".profile":
        parts = args.split("|", 1)
        if len(parts) != 2 or not all(part.strip() for part in parts):
            return "روش: .profile نام|بیو"
        await client.update_profile(first_name=parts[0].strip(), about=parts[1].strip())
        return "✅ نام و بیوی پروفایل به‌روزرسانی شد."
    if command in {".archive", ".unarchive"}:
        if not args.isdigit():
            return f"روش: {command} شناسه-گفتگو"
        if command == ".archive":
            await client.archive_chat(int(args))
            return "✅ گفتگو بایگانی شد."
        await client.unarchive_chat(int(args))
        return "✅ گفتگو از بایگانی خارج شد."
    return None


def run_soroush(session_name: str, prefix: str, dispatch: Callable[[str], str | None]) -> None:
    try:
        from spluspy import SoroushClient, filters
    except ImportError as exc:
        raise RuntimeError("SPlusPy نصب نیست؛ ابتدا pip install -r requirements.txt را اجرا کن.") from exc

    client = SoroushClient(session_name)

    @client.on_message(filters.me)
    async def on_own_message(_client, message):
        raw = getattr(message, "raw_text", None) or getattr(message, "text", "") or ""
        if not raw.startswith(prefix):
            return
        command = raw.split(" ", 1)[0].lower()
        if command in {".me", ".dialogs", ".profile", ".archive", ".unarchive"}:
            response = await _account_command(client, message, raw)
        else:
            response = dispatch(raw)
        if response:
            await message.reply(response)

    # SplusPy documents start() as the interactive auth/connect entry point.
    # Register handlers first, then start the client before entering its loop.
    print("اتصال NEXORA به سروش‌پلاس در حال اجراست.")
    client.start()
    client.run_until_disconnected()
