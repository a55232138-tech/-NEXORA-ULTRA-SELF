"""SplusPy adapter. Account commands are restricted to the owner's outgoing messages."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from nexora.repeating import RepeatManager
from nexora.games import GroupPartyGames
from nexora.scheduling import ScheduledMessageManager
from nexora.polls import GroupPollManager
from nexora.autoreply import AutoReplyManager
from nexora.welcome import GroupWelcomeManager
from nexora.profile_clock import ProfileClockManager
from nexora.reminder_service import ReminderNotifier
from nexora.group_games import GroupTicTacToe, TwoPlayerDuel

MEDIA_DIR = Path('runtime_media')
MODEL_DIR = Path('models/vosk-fa')

# Persian command names are first-class aliases; English names remain compatible.
PERSIAN_COMMAND_ALIASES = {
    "راهنما": "help", "پنل": "panel", "منو": "menu", "وضعیت": "status",
    "پینگ": "ping", "ابزار": "tools", "ابزارها": "tools", "بازی": "games",
    "محاسبه": "calc", "شمارش": "count", "برعکس": "reverse", "پاکسازی": "clean",
    "سبک": "style", "کدگذاری": "b64enc", "بازگشایی": "b64dec", "هش": "sha256",
    "فاصله": "cleanws", "تکراریها": "dedupe", "مرتبسازیخط": "sortlines",
    "فراوانی": "freq", "مورس": "morse", "رمزمورس": "unmorse",
    "چرخش۱۳": "rot13", "دودویی": "bin", "متندودویی": "unbin",
    "شانزده": "hex", "قالبجیسون": "jsonfmt", "فشردهجیسون": "jsonmin",
    "لینکها": "urls", "ایمیلها": "emails", "پنهان": "mask",
    "سرواژه": "acronym", "رمز": "password", "شناسه": "uuid",
    "تاس": "dice", "زمانجهانی": "utc", "کمل": "camel", "اسنیک": "snake",
    "کیب": "kebab", "مرتبسازیواژه": "sortwords", "واژهیونیک": "uniquewords",
    "درهمریزیخط": "shufflelines", "گریزhtml": "htmlesc",
    "بازکردنhtml": "htmlunesc", "حذفhtml": "striphtml",
    "دامنه": "domain", "اعتبارلینک": "isurl", "جدول": "mdtable",
    "تفاوت": "diff", "خطوط": "lines", "واژهها": "words",
    "پوشاندن": "redact", "نقلقول": "quote", "لغونقلقول": "unquote",
    "انتخاب": "choose", "عددتصادفی": "randint", "شیرخط": "coin",
    "گوی": "8ball", "درهمریزی": "scramble", "آمارمتن": "wordlines",
    "بدوننشانه": "nopunct", "حروفمتناوب": "altcase",
    "اسلاگ": "slug", "قرینه": "palindrome", "بازکردنشانزده": "unhex",
    "جیسونکلید": "kvjson", "اثرمتن": "fingerprint", "شکستنخط": "wrap",
    "حذفخطخالی": "noblank", "وارونواژه": "revwords",
    "بیس۳۲": "base32", "بازکردنبیس۳۲": "unbase32",
    "بیس۶۴وب": "b64url", "بازکردنبیس۶۴وب": "unb64url",
    "پاکسازیخط": "trimlines", "وارونخط": "revlines",
    "اعتبارجیسون": "jsoncheck", "پاراگراف": "paragraphs",
    "هشتگها": "hashtags", "منشنها": "mentions",
    "واژهیکتا": "unique", "جملهها": "sentences", "زمانمطالعه": "readingtime",
    "عنوانی": "title", "جمله": "sentence", "فراوانینویسه": "chars",
    "حروفاول": "initials", "تکرارمتن": "repeattext",
    "نشانی": "slug", "رمزتصادفی": "password", "زمان": "time",
    "رقمفارسی": "digits", "لینککدگذاری": "urlenc", "لینکبازگشایی": "urldec",
    "فشرده": "zip", "استخراج": "unzip", "متنخوان": "ocr",
    "مشخصات": "me", "گفتگوها": "dialogs", "پروفایل": "profile",
    "بایگانی": "archive", "بازگردانی": "unarchive", "پیوستن": "join",
    "ترک": "leave", "نامکاربری": "username", "کانال": "createchannel",
    "اطلاعاتگفتگو": "chatinfo", "اطلاعاتکاربر": "userinfo",
    "ارسالرسانه": "sendmedia", "ارسالفایل": "senddoc", "ارسالویس": "sendvoice",
    "یادآورها": "reminders", "متنآماده": "snippet", "ذخیرهپیوند": "bookmark",
    "وضعیتغیبت": "afkstatus", "گروه": "creategroup", "مسدود": "block",
    "رفعمسدود": "unblock", "واکنش": "react", "خواندن": "markread",
    "خواندنهمه": "readall", "سنجاق": "pin", "حذف": "delete",
    "کپی": "copy", "فوروارد": "forward", "خلاصه": "summarize",
    "ترجمه": "translate", "بازنویسی": "rewrite", "هوش": "ai",
    "ویس": "tts", "گفتاربهمتن": "stt", "کیوآر": "qr", "ساعت": "clock",
    "دردسترسنیستم": "afk", "بازگشتم": "back", "یادداشت": "note",
    "کار": "task", "یادآور": "remind", "نشانک": "bookmark",
    "عادت": "habit", "نظرسنجی": "poll", "بازیگروهی": "party",
    "دوز": "tttgroup", "رقابت": "duel", "تکرار": "repeat",
    "زمانبندی": "schedule", "خروج": "leave", "سکوت": "mute",
    "رفعسکوت": "unmute", "اخراج": "kick", "خوشامد": "welcome",
    "ارتقا": "promote", "تنزل": "demote",
}

def _normalize_command(token: str) -> str:
    name = token.lstrip(".").lower()
    return "." + PERSIAN_COMMAND_ALIASES.get(name, name)


async def _delete_after(message, delay: int = 60) -> None:
    """Delete a command/result message after its short-lived display window."""
    await asyncio.sleep(delay)
    try:
        await message.delete()
    except Exception:
        logging.debug("Timed message cleanup failed", exc_info=True)


async def _edit_and_expire(message, text: str, buttons=None, delay: int = 60) -> None:
    """Edit the command in place, then remove it after one minute."""
    try:
        if buttons is None:
            await message.edit(text)
        else:
            await message.edit(text, buttons=buttons)
        asyncio.create_task(_delete_after(message, delay))
    except Exception:
        logging.exception("Could not edit command; falling back to a temporary reply")
        sent = await message.reply(text, **({"buttons": buttons} if buttons is not None else {}))
        if sent is not None and hasattr(sent, "delete"):
            asyncio.create_task(_delete_after(sent, delay))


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
            rows.append(f"{getattr(entity, 'id', '؟')} — {title}")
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


def _panel(section: str = "") -> str:
    """Short Persian command hub; each button opens one focused section."""
    pages = {
        "": (
            "⚡ NEXORA ULTRA\n"
            "سلف شخصی؛ سریع، جمع‌وجور، حرفه‌ای.\n"
            "برای اجرای هر فرمان، همان خط را کپی و ارسال کن.\n\n"
            "👤 .پنل حساب   حساب و گفتگوها\n"
            "🎙 .پنل رسانه   ویس، عکس و فایل\n"
            "🧠 .پنل هوش     دستیار هوشمند\n"
            "🛠 .پنل ابزار   ابزارهای متن\n"
            "🎮 .پنل بازی    بازی و رقابت\n"
            "📌 .پنل شخصی   یادداشت و کارها\n"
            "⏱ .پنل زمان    ساعت و زمان‌بندی\n\n"
            "📚 .راهنما فهرست همه فرمان‌ها\n"
            "🧰 .ابزارها ابزارهای متنی | 🟢 .وضعیت"
        ),
        "حساب": (
            "👤 حساب و گفتگو\n"
            ".مشخصات | .گفتگوها\n"
            ".پروفایل نام|بیو ویرایش پروفایل\n"
            ".نامکاربری نام تغییر نام کاربری\n"
            ".اطلاعاتگفتگو | .اطلاعاتکاربر شناسه\n"
            ".پیوستن لینک | .ترک\n"
            ".بایگانی شناسه | .بازگردانی شناسه\n"
            ".مسدود شناسه | .رفعمسدود شناسه"
        ),
        "رسانه": (
            "🎙 رسانه و پیام\n"
            ".ویس متن تبدیل متن به گفتار\n"
            ".گفتاربهمتن روی فایل WAV پاسخ بده\n"
            ".متنخوان روی عکس پاسخ بده\n"
            ".کیوآر متن ساخت کد تصویری\n"
            ".ارسالرسانه مسیر|توضیح\n"
            ".ارسالفایل مسیر|توضیح\n"
            ".ارسالویس مسیر|توضیح\n"
            ".واکنش ❤️ | .سنجاق | .خواندنهمه"
        ),
        "هوش": (
            "🧠 دستیار هوشمند\n"
            ".هوش پرسش پاسخ هوشمند\n"
            ".خلاصه خلاصه‌سازی پیام\n"
            ".ترجمه پیام\n"
            ".بازنویسی پیام\n\n"
            "برای اجرای بدون کلید، مدل محلی را در نشانی محلی یا شبکه معرفی کن."
        ),
        "ابزار": (
            "🛠 ابزارهای متن\n"
            ".شمارش متن | .واژهها متن | .خطوط متن | .فراوانینویسه متن\n"
            ".برعکس متن | .وارونواژه متن | .وارونخط متن\n"
            ".فاصله متن | .پاکسازیخط متن | .حذفخطخالی متن\n"
            ".کدگذاری متن | .بازگشایی کد | .بیس۳۲ متن | .بازکردنبیس۳۲ کد\n"
            ".قالبجیسون داده | .فشردهجیسون داده | .اعتبارجیسون داده\n"
            ".هشتگها متن | .منشنها متن | .لینکها متن | .ایمیلها متن\n"
            ".هش متن | .اثرمتن متن\n"
            ".رمز [طول] | .شناسه | .تاس [وجه]\n"
            "فهرست کامل: .ابزارها"
        ),
        "بازی": (
            "🎮 بازی و رقابت\n"
            ".بازی فهرست بازی‌ها\n"
            ".بازیگروهی راهنما\n"
            ".دوز شروع\n"
            ".رقابت شروع سنگ‌کاغذقیچی\n"
            ".رقابت شروع حدس عدد\n"
            ".نظرسنجی ساخت پرسش|گزینه۱|گزینه۲"
        ),
        "شخصی": (
            "📌 مدیریت شخصی\n"
            ".یادداشت متن\n"
            ".کار افزودن متن\n"
            ".یادآور تاریخ-ساعت متن\n"
            ".یادآورها\n"
            ".نشانک افزودن عنوان|پیوند\n"
            ".متنآماده تنظیم نام|متن\n"
            ".عادت افزودن نام\n"
            ".عادت انجام شناسه"
        ),
        "زمان": (
            "⏱ ساعت و زمان‌بندی\n"
            ".ساعت نام|پیشوند\n"
            ".ساعت بیو|پیشوند\n"
            ".ساعت وضعیت | .ساعت خاموش\n"
            ".دردسترسنیستم متن | .بازگشتم\n"
            ".وضعیتغیبت\n"
            ".تکرار ۱۰|متن\n"
            ".زمانبندی تاریخ|متن"
        ),
    }
    key = (section or "").strip().lower()
    aliases = {"home": "", "اصلی": "", "خانه": "", "ابزارها": "ابزار", "بازیها": "بازی"}
    key = aliases.get(key, key)
    if key not in pages:
        return "❔ بخش پیدا نشد.\n.پنل برای صفحه اصلی"
    return "╭─ ⚡ NEXORA ULTRA\n" + pages[key] + "\n╰─ .پنل بازگشت به خانه"

def run_soroush(session_name: str, prefix: str, dispatch: Callable[[str], str | None], timezone_name: str = "Asia/Tehran", productivity_store=None) -> None:
    # SPlusPy 2.2.11 exports the client as `Client`, not
    # `SoroushClient`. Keep the latter as a compatibility fallback for
    # older releases and lightweight test doubles.
    try:
        import spluspy
    except ImportError as exc:
        raise RuntimeError(
            "کتابخانه SPlusPy قابل بارگذاری نیست؛ جزئیات خطا: "
            + f"{type(exc).__name__}: {exc}"
        ) from exc

    SoroushClient = getattr(spluspy, "Client", None)
    if SoroushClient is None:
        SoroushClient = getattr(spluspy, "SoroushClient", None)
    filters = getattr(spluspy, "filters", None)
    Button = getattr(spluspy, "Button", None)

    if SoroushClient is None or filters is None:
        missing = []
        if SoroushClient is None:
            missing.append("Client")
        if filters is None:
            missing.append("filters")
        raise RuntimeError(
            "نسخه SPlusPy بارگذاری شد، اما اجزای ضروری پیدا نشدند: "
            + ", ".join(missing)
            + f" | مسیر: {getattr(spluspy, '__file__', 'نامشخص')}"
        )

    client = SoroushClient(session_name)
    repeat = RepeatManager(lambda chat_id, text: client.send_message(chat_id, text))
    scheduler = ScheduledMessageManager(
        lambda chat_id, text: client.send_message(chat_id, text),
        getattr(productivity_store, "db_path", None),
    )
    party_games = GroupPartyGames(getattr(productivity_store, 'db_path', None))
    polls = GroupPollManager(getattr(productivity_store, 'db_path', None))
    auto_reply = AutoReplyManager()
    welcome = GroupWelcomeManager(getattr(productivity_store, 'db_path', None))
    profile_clock = ProfileClockManager()
    reminder_notifier = (ReminderNotifier(productivity_store, lambda chat_id, text: client.send_message(chat_id, text))
                         if productivity_store is not None else None)
    group_ttt = GroupTicTacToe()
    duels = TwoPlayerDuel()

    @client.on_message(filters.private)
    async def on_private_incoming(_client, message):
        if reminder_notifier is not None:
            reminder_notifier.start()
        if getattr(message, "out", False):
            return
        sender = getattr(message, "sender_id", None)
        if sender is None:
            return
        response = auto_reply.response_for(int(sender))
        if response:
            try:
                await message.reply(response)
            except Exception:
                logging.exception("Private auto reply failed")

    @client.on_message(filters.new_chat_members)
    async def on_new_group_member(_client, message):
        if reminder_notifier is not None:
            reminder_notifier.start()
        welcome_text = welcome.get(getattr(message, "chat_id", 0))
        if welcome_text:
            try:
                await message.reply(welcome_text)
            except Exception:
                logging.exception("Could not send group welcome message")

    @client.on_message(filters.left_chat_member)
    async def on_group_member_left(_client, message):
        if reminder_notifier is not None:
            reminder_notifier.start()
        goodbye_text = welcome.get_goodbye(getattr(message, "chat_id", 0))
        if goodbye_text:
            try:
                await message.reply(goodbye_text)
            except Exception:
                logging.exception("Could not send group goodbye message")

    @client.on_message(filters.group)
    async def on_group_party_message(_client, message):
        if getattr(message, "out", False):
            return
        if reminder_notifier is not None:
            reminder_notifier.start()
        raw = getattr(message, "raw_text", None) or getattr(message, "text", "") or ""
        command, _, args = raw.partition(" ")
        normalized = _normalize_command(command)
        if normalized not in {".party", ".poll", ".tttgroup", ".duel"}:
            return
        sender = (getattr(message, "sender_id", None)
                  or getattr(getattr(message, "from_user", None), "id", None)
                  or getattr(message, "user_id", None))
        if sender is None:
            response = "❌ شناسه شرکت‌کننده از رویداد سروش دریافت نشد؛ فرمان اجرا نشد."
        elif normalized == ".party":
            response = party_games.handle(message.chat_id, int(sender), args or "help")
        elif normalized == ".poll":
            response = polls.handle(message.chat_id, int(sender), args or "help")
        elif normalized == ".tttgroup":
            response = group_ttt.handle(message.chat_id, int(sender), args or "help")
        elif normalized == ".duel":
            response = duels.handle(message.chat_id, int(sender), args or "help")
        try:
            sent = await message.reply(response)
            if sent is not None and hasattr(sent, "delete"):
                asyncio.create_task(_delete_after(sent, 60))
        except Exception:
            logging.exception("Could not send group game response")

    @client.on_message(filters.me)
    async def on_own_message(_client, message):
        raw = getattr(message, "raw_text", None) or getattr(message, "text", "") or ""
        if reminder_notifier is not None:
            reminder_notifier.start()
        scheduler.restore()
        if not raw.startswith(prefix):
            return
        command_token = raw.split(" ", 1)[0]
        command = _normalize_command(command_token[len(prefix):])
        args = raw[len(command_token):].strip()
        canonical_raw = command + raw[len(command_token):]

        try:
            if command in {".party", ".poll", ".tttgroup", ".duel"} and getattr(message, "is_group", False):
                owner_id = getattr(message, "sender_id", None)
                if owner_id is None:
                    me = await client.get_me()
                    owner_id = getattr(me, "id", None)
                if owner_id is None:
                    response = "❌ شناسه صاحب حساب از سروش دریافت نشد."
                elif command == ".party":
                    response = party_games.handle(message.chat_id, int(owner_id), args or "help")
                elif command == ".poll":
                    response = polls.handle(message.chat_id, int(owner_id), args or "help")
                elif command == ".tttgroup":
                    response = group_ttt.handle(message.chat_id, int(owner_id), args or "help")
                else:
                    response = duels.handle(message.chat_id, int(owner_id), args or "help")
            elif command == ".remind":
                if productivity_store is None:
                    response = "❌ ذخیره‌ساز یادآورها در دسترس نیست."
                elif args.startswith("done "):
                    response = dispatch(canonical_raw)
                else:
                    due_text, sep, body = args.partition(" ")
                    if not sep or not body.strip():
                        response = "روش: .remind YYYY-MM-DDTHH:MM متن"
                    else:
                        try:
                            reminder_id = productivity_store.add_reminder(due_text, body, chat_id=message.chat_id)
                            response = f"⏰ یادآور #{reminder_id} در همین گفتگو ثبت شد."
                        except ValueError:
                            response = "❌ تاریخ نامعتبر است؛ قالب YYYY-MM-DDTHH:MM را استفاده کن."
            elif command in {".ai", ".summarize", ".translate", ".rewrite"}:
                from nexora.ai_tools import generate_response, AIConfigurationError, AIRequestError
                prompt = args
                if not prompt and command != ".ai":
                    quoted = await message.get_reply_message()
                    prompt = (getattr(quoted, "raw_text", None) or getattr(quoted, "text", "") or "") if quoted else ""
                if not prompt:
                    response = "روش: .ai پرسش | یا روی پیام پاسخ بده و .summarize / .translate / .rewrite را بفرست."
                else:
                    instructions = {
                        ".ai": "دستیار فارسی دقیق و کاربردی باش؛ اگر مطمئن نیستی شفاف بگو.",
                        ".summarize": "متن زیر را به فارسی خلاصه کن و نکته‌های اصلی را نگه دار.",
                        ".translate": "متن زیر را به فارسی روان ترجمه کن؛ اگر متن فارسی است به انگلیسی ترجمه کن.",
                        ".rewrite": "متن زیر را با نگارش روان، حرفه‌ای و بدون تغییر معنا بازنویسی کن.",
                    }[command]
                    try:
                        response = await asyncio.to_thread(generate_response, prompt, instructions)
                    except (AIConfigurationError, AIRequestError, ValueError) as exc:
                        response = f"❌ {exc}"
            elif command == ".repeat":
                if not getattr(message, "is_group", False):
                    response = "❌ زمان‌بندی تکرار فقط داخل گروه فعال می‌شود."
                elif args == "stop":
                    response = "🛑 تکرار این گروه متوقف شد." if repeat.stop(message.chat_id) else "تکراری برای این گروه فعال نیست."
                elif args == "status":
                    job = repeat.status(message.chat_id)
                    response = (f"🔁 فعال | هر {job.interval_seconds // 60} دقیقه | "
                                f"{job.sent}/{repeat.MAX_SENDS} ارسال انجام شده\nمتن: {job.text}"
                                if job else "تکراری برای این گروه فعال نیست.")
                else:
                    minutes_text, sep, body = args.partition("|")
                    if not sep or not minutes_text.strip().isdigit():
                        response = "روش: .repeat 10|متن موردنظر (حداقل ۵ دقیقه)\nتوقف: .repeat stop"
                    else:
                        job = repeat.start(message.chat_id, int(minutes_text.strip()), body)
                        response = (f"✅ زمان‌بندی همین گروه ثبت شد.\n"
                                    f"فاصله: هر {job.interval_seconds // 60} دقیقه\n"
                                    f"حداکثر: {repeat.MAX_SENDS} ارسال؛ توقف: .repeat stop")
            elif command in {".sendmedia", ".senddoc", ".sendvoice"}:
                path_text, sep, caption = args.partition("|")
                source = Path(path_text.strip()).expanduser()
                if not source.is_file():
                    response = "❌ فایل پیدا نشد. روش: .sendmedia مسیر-فایل|توضیح"
                else:
                    await client.send_file(
                        message.chat_id, str(source), caption=caption.strip() if sep else None,
                        force_document=(command == ".senddoc"),
                        voice_note=(command == ".sendvoice"),
                    )
                    response = "✅ فایل ارسال شد."
            elif command == ".stt":
                reply = await message.get_reply_message()
                if reply is None:
                    response = "برای تبدیل گفتار باید روی فایل WAV پاسخ بدهی: .stt"
                elif not MODEL_DIR.is_dir():
                    response = "❌ مدل فارسی Vosk پیدا نشد؛ پوشه مدل را در models/vosk-fa قرار بده."
                else:
                    target = MEDIA_DIR / f"stt_{message.chat_id}_{getattr(message, 'id', 'latest')}.wav"
                    try:
                        MEDIA_DIR.mkdir(parents=True, exist_ok=True)
                        await reply.download(file=str(target))
                        from nexora.audio_tools import speech_to_text
                        transcript = await asyncio.to_thread(speech_to_text, target, MODEL_DIR)
                        response = "🗣 متن تشخیص‌داده‌شده:\n" + (transcript[:3500] or "گفتاری شناسایی نشد.")
                    except (RuntimeError, ValueError, OSError) as exc:
                        response = f"❌ تبدیل گفتار انجام نشد؛ فایل باید WAV مونو PCM16 باشد: {exc}"
                    finally:
                        try:
                            target.unlink(missing_ok=True)
                        except OSError:
                            logging.exception("Could not remove temporary STT file")
            elif command == ".ocr":
                reply = await message.get_reply_message()
                if reply is None:
                    response = "برای OCR باید روی پیام عکس پاسخ بدهی: .ocr fas"
                else:
                    target = MEDIA_DIR / f"ocr_{message.chat_id}_{getattr(message, 'id', 'latest')}.img"
                    language = args.strip() or "fas"
                    try:
                        MEDIA_DIR.mkdir(parents=True, exist_ok=True)
                        await reply.download(file=str(target))
                        from nexora.media_tools import image_to_text
                        extracted = await asyncio.to_thread(image_to_text, target, language)
                        response = "📝 متن استخراج‌شده:\n" + (extracted[:3500] or "متنی شناسایی نشد.")
                    except (RuntimeError, ValueError, OSError) as exc:
                        response = f"❌ OCR انجام نشد: {exc}"
                    finally:
                        try:
                            target.unlink(missing_ok=True)
                        except OSError:
                            logging.exception("Could not remove temporary OCR file")
            elif command == ".qr":
                if not args:
                    response = "روش: .qr متن یا لینک"
                else:
                    target = MEDIA_DIR / f"qr_{message.chat_id}_{getattr(message, 'id', 'latest')}.png"
                    try:
                        from nexora.media_tools import create_qr
                        await asyncio.to_thread(create_qr, args, target)
                        await client.send_photo(message.chat_id, str(target), caption="QR ساخته‌شده توسط NEXORA")
                        response = "✅ تصویر QR ارسال شد."
                    except (RuntimeError, ValueError, OSError) as exc:
                        response = f"❌ ساخت QR انجام نشد: {exc}"
                    finally:
                        try:
                            target.unlink(missing_ok=True)
                        except OSError:
                            logging.exception("Could not remove temporary QR file")
            elif command == ".tts":
                if not args:
                    response = "روش: .tts متن فارسی"
                else:
                    target = MEDIA_DIR / f"tts_{message.chat_id}_{getattr(message, 'id', 'latest')}.mp3"
                    try:
                        from nexora.audio_tools import text_to_speech
                        await asyncio.to_thread(text_to_speech, args, target)
                        await client.send_voice(message.chat_id, str(target))
                        response = "🎙 پیام صوتی ساخته و ارسال شد."
                    except (RuntimeError, ValueError, OSError) as exc:
                        response = f"❌ تبدیل متن به گفتار انجام نشد: {exc}"
                    finally:
                        try:
                            target.unlink(missing_ok=True)
                        except OSError:
                            logging.exception("Could not remove temporary TTS file")
            elif command == ".clock":
                if args.lower() == "off":
                    response = "🕒 ساعت پروفایل خاموش شد." if profile_clock.stop() else "ساعت پروفایل از قبل خاموش بود."
                elif args.lower() == "status":
                    response = "🕒 " + profile_clock.status()
                elif args.lower() == "preview":
                    response = "پیش‌نمایش: " + profile_clock.render("", timezone_name)
                else:
                    field, sep, clock_prefix = args.partition("|")
                    try:
                        profile_clock.start(client, field.strip(), clock_prefix.strip() if sep else "", timezone_name)
                        response = f"✅ ساعت پروفایل روی {field.strip()} فعال شد."
                    except ValueError as exc:
                        response = f"❌ {exc}\nروش: .clock name|پیشوند یا .clock bio|پیشوند"
            elif command == ".goodbye":
                if not getattr(message, "is_group", False):
                    response = "❌ تنظیم خداحافظی فقط داخل گروه انجام می‌شود."
                elif args.lower() == "off":
                    response = "✅ پیام خداحافظی خاموش شد." if welcome.disable_goodbye(message.chat_id) else "پیام خداحافظی از قبل خاموش بود."
                elif args:
                    try:
                        welcome.set_goodbye(message.chat_id, args)
                        response = "✅ پیام خداحافظی این گروه تنظیم شد."
                    except ValueError as exc:
                        response = f"❌ {exc}"
                else:
                    response = "پیام خداحافظی: " + (welcome.get_goodbye(message.chat_id) or "خاموش")
            elif command == ".welcome":
                if not getattr(message, "is_group", False):
                    response = "❌ تنظیم خوش‌آمدگویی فقط داخل گروه انجام می‌شود."
                elif args.lower() == "off":
                    response = "✅ خوش‌آمدگویی خاموش شد." if welcome.disable(message.chat_id) else "خوش‌آمدگویی از قبل خاموش بود."
                elif args:
                    try:
                        welcome.set(message.chat_id, args)
                        response = "✅ پیام خوش‌آمدگویی این گروه تنظیم شد."
                    except ValueError as exc:
                        response = f"❌ {exc}"
                else:
                    response = "پیام خوش‌آمدگویی: " + (welcome.get(message.chat_id) or "خاموش")
            elif command == ".afk":
                try:
                    auto_reply.enable(args)
                    response = "🌙 پاسخ خودکار پیوی فعال شد."
                except ValueError as exc:
                    response = f"❌ {exc}"
            elif command == ".back":
                auto_reply.disable()
                response = "☀️ پاسخ خودکار غیرفعال شد."
            elif command == ".afkstatus":
                response = "🌙 وضعیت پاسخ خودکار: " + auto_reply.status()
            elif command == ".react":
                if not args:
                    response = "روش: .react ❤️"
                else:
                    await message.react(args)
                    response = f"✅ واکنش {args} ثبت شد."
            elif command == ".readall":
                await client.read_chat_history(message.chat_id)
                response = "✅ تاریخچه این گفتگو به‌عنوان خوانده‌شده علامت خورد."
            elif command == ".markread":
                await message.mark_read()
                response = "✅ پیام به‌عنوان خوانده‌شده علامت خورد."
            elif command == ".pin":
                await message.pin()
                response = "📌 پیام سنجاق شد."
            elif command == ".createchannel":
                title, sep, about = args.partition("|")
                if not title.strip():
                    response = "روش: .createchannel عنوان|توضیحات"
                else:
                    await client.create_channel(title.strip(), about.strip() if sep else "")
                    response = "✅ کانال ساخته شد."
            elif command == ".creategroup":
                title, sep, users_text = args.partition("|")
                users = [int(item.strip()) for item in users_text.split(",") if item.strip().isdigit()] if sep else []
                if not title.strip() or not users:
                    response = "روش: .creategroup عنوان|شناسه۱,شناسه۲"
                else:
                    await client.create_group(title.strip(), users)
                    response = "✅ گروه ساخته شد."
            elif command == ".username":
                if not args:
                    response = "روش: .username نام-کاربری"
                else:
                    await client.update_username(args.lstrip("@"))
                    response = "✅ نام کاربری به‌روزرسانی شد."
            elif command == ".join":
                if not args:
                    response = "روش: .join لینک-دعوت یا نام-گروه"
                else:
                    joined = await client.join_chat(args)
                    response = f"✅ درخواست پیوستن انجام شد: {getattr(joined, 'title', args)}"
            elif command == ".leave":
                target = int(args) if args.isdigit() else message.chat_id
                await message.edit("👋 خروج از گفتگو انجام شد.")
                await client.leave_chat(target)
                return
            elif command == ".chatinfo":
                chat = await client.get_chat(message.chat_id)
                title = getattr(chat, "title", None) or getattr(chat, "name", None) or "گفتگو"
                count = getattr(chat, "participants_count", None)
                response = f"💬 {title}\nشناسه: {message.chat_id}" + (f"\nاعضا: {count}" if count is not None else "")
            elif command == ".userinfo":
                if not args.isdigit():
                    response = "روش: .userinfo شناسه-کاربر"
                else:
                    user = await client.get_user(int(args))
                    if user is None:
                        response = "❌ کاربر پیدا نشد."
                    else:
                        full_name = " ".join(filter(None, [getattr(user, "first_name", ""), getattr(user, "last_name", "")]))
                        username = getattr(user, "username", None)
                        response = f"👤 {full_name or 'بدون نام'}\nشناسه: {getattr(user, 'id', args)}" + (f"\nنام کاربری: @{username}" if username else "")
            elif command in {".promote", ".demote"}:
                if not getattr(message, "is_group", False):
                    response = "❌ مدیریت مدیران فقط داخل گروه انجام می‌شود."
                elif not args.isdigit():
                    response = f"روش: {command} شناسه-کاربر"
                else:
                    await client.edit_admin(message.chat_id, int(args), is_admin=(command == ".promote"))
                    response = "⭐ کاربر مدیر شد." if command == ".promote" else "مدیریت کاربر برداشته شد."
            elif command in {".mute", ".unmute", ".kick"}:
                if not getattr(message, "is_group", False):
                    response = "❌ مدیریت اعضا فقط در گروه انجام می‌شود."
                else:
                    parts = args.split()
                    if not parts or not parts[0].isdigit():
                        response = f"روش: {command} شناسه-کاربر" + (" دقیقه" if command == ".mute" else "")
                    elif command == ".mute":
                        minutes = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 60
                        if not 1 <= minutes <= 10080:
                            response = "مدت سکوت باید بین ۱ تا ۱۰۰۸۰ دقیقه باشد."
                        else:
                            until = datetime.now(timezone.utc) + timedelta(minutes=minutes)
                            await client.edit_permissions(message.chat_id, int(parts[0]), until_date=until, send_messages=False)
                            response = f"🔇 کاربر برای {minutes} دقیقه محدود شد."
                    elif command == ".unmute":
                        await client.edit_permissions(message.chat_id, int(parts[0]), send_messages=True)
                        response = "🔊 محدودیت ارسال پیام برداشته شد."
                    else:
                        await client.kick_participant(message.chat_id, int(parts[0]))
                        response = "👢 کاربر از گروه اخراج شد."
            elif command == ".block":
                if not args.isdigit():
                    response = "روش: .block شناسه-کاربر"
                else:
                    ok = await client.block_user(int(args))
                    response = "🚫 کاربر مسدود شد." if ok else "❌ مسدودسازی انجام نشد."
            elif command == ".unblock":
                if not args.isdigit():
                    response = "روش: .unblock شناسه-کاربر"
                else:
                    ok = await client.unblock_user(int(args))
                    response = "✅ مسدودیت کاربر برداشته شد." if ok else "❌ رفع مسدودیت انجام نشد."
            elif command in {".copy", ".forward"}:
                reply = await message.get_reply_message()
                if reply is None or not args.isdigit():
                    response = f"روش: {command} شناسه-گفتگوی-مقصد (روی پیام موردنظر پاسخ بده)"
                elif command == ".copy":
                    await reply.copy(int(args))
                    response = "✅ پیام بدون سربرگ فوروارد کپی شد."
                else:
                    await reply.forward(int(args))
                    response = "✅ پیام فوروارد شد."
            elif command == ".delete":
                await message.delete()
                return
            elif command == ".schedule":
                if not (getattr(message, "is_group", False) or getattr(message, "is_channel", False)):
                    response = "❌ زمان‌بندی فقط در گروه یا کانال فعال است."
                elif args == "stop":
                    response = "🛑 پیام زمان‌بندی‌شده لغو شد." if scheduler.cancel(message.chat_id) else "پیام زمان‌بندی‌شده‌ای وجود ندارد."
                elif args == "status":
                    job = scheduler.status(message.chat_id)
                    response = (f"🗓 زمان ارسال: {job.run_at.isoformat(timespec='minutes')}\nمتن: {job.text}"
                                if job else "پیام زمان‌بندی‌شده‌ای وجود ندارد.")
                else:
                    when, sep, body = args.partition("|")
                    if not sep:
                        response = "روش: .schedule 2027-01-01T10:30|متن پیام\nلغو: .schedule stop"
                    else:
                        try:
                            job = scheduler.schedule(message.chat_id, datetime.fromisoformat(when.strip()), body)
                            response = f"✅ پیام برای {job.run_at.isoformat(timespec='minutes')} زمان‌بندی شد."
                        except (ValueError, TypeError) as exc:
                            response = f"❌ {exc}"
            elif command in {".panel", ".menu"}:
                response = _panel(args.strip())
            elif command == ".tools":
                response = ("🧰 ابزارهای متن و داده:\n.count متن\n.reverse متن\n.clean متن\n"
                            ".style bold متن\n.urlenc متن\n.urldec متن\n.b64enc متن\n.b64dec متن\n.sha256 متن\n"
                            ".cleanws متن\n.dedupe چندخط\n.sortlines چندخط\n.freq متن\n.slug متن\n"
                            ".morse TEXT\n.unmorse کد\n.rot13 متن\n.bin متن\n.unbin کد\n.hex متن\n.unhex کد\n"
                            ".jsonfmt JSON\n.jsonmin JSON\n.urls متن\n.emails متن\n.mask متن\n.palindrome متن\n"
                            ".acronym عبارت\n.password [طول]\n.uuid\n.dice [وجه]\n.utc\n"
                            ".title متن\n.sentence متن\n.camel متن\n.snake متن\n.kebab متن\n.wrap 72|متن\n"
                            ".revwords متن\n.sortwords متن\n.uniquewords متن\n.shufflelines متن\n"
                            ".htmlesc متن\n.htmlunesc متن\n.striphtml متن\n.domain URL\n.isurl URL\n"
                            ".mdtable داده\n.diff قبل||بعد\n.lines متن\n.words متن\n.chars متن\n.redact متن\n"
                            ".quote متن\n.unquote متن\n.choose گزینه۱، گزینه۲\n.kvjson key=value\n.fingerprint متن\\n.base32 متن\\n.unbase32 کد\\n.b64url متن\\n.unb64url کد\\n.trimlines چندخط\\n.revlines چندخط\\n.jsoncheck JSON\\n.paragraphs متن")
            elif command in {".me", ".dialogs", ".profile", ".archive", ".unarchive"}:
                response = await _account_command(client, message, canonical_raw)
            else:
                response = dispatch(raw)
            if response:
                # A panel must remain usable even when the installed SPlusPy
                # version cannot build or send native keyboard buttons.
                if command in {".panel", ".menu"}:
                    if Button is not None:
                        try:
                            keyboard = [
                                [Button.text(".پنل حساب"), Button.text(".پنل رسانه")],
                                [Button.text(".پنل هوش"), Button.text(".پنل ابزار")],
                                [Button.text(".پنل بازی"), Button.text(".پنل شخصی")],
                                [Button.text(".پنل زمان"), Button.text(".راهنما")],
                                [Button.text(".وضعیت"), Button.text(".بازی")],
                                [Button.text(".پنل"), Button.text(".پینگ")],
                            ]
                            await _edit_and_expire(message, response, buttons=keyboard)
                        except Exception:
                            logging.exception("Panel keyboard failed; falling back to text-only panel")
                            await _edit_and_expire(message, response)
                    else:
                        await _edit_and_expire(message, response)
                else:
                    await _edit_and_expire(message, response)
        except Exception:
            logging.exception("Soroush command failed: %s", command)
            try:
                await _edit_and_expire(message, "❌ اجرای فرمان ناموفق بود؛ جزئیات در nexora.log ثبت شد.")
            except Exception:
                logging.exception("Could not edit command message")

    print("اتصال NEXORA به سروش‌پلاس در حال اجراست.")
    try:
        client.start()
        client.run_until_disconnected()
    finally:
        repeat.stop_all()
        scheduler.shutdown()
        profile_clock.stop()
        if reminder_notifier is not None:
            reminder_notifier.stop()
