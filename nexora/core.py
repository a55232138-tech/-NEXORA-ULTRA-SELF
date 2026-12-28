from __future__ import annotations

import ast
import logging
import operator
import time
from dataclasses import dataclass
from typing import Callable

from nexora import extra_tools

@dataclass(frozen=True)
class Command:
    name: str
    usage: str
    description: str
    handler: Callable[[str, dict], str]

class CommandRegistry:
    def __init__(self) -> None:
        self._commands: dict[str, Command] = {}

    def register(self, command: Command) -> None:
        if command.name in self._commands:
            raise ValueError(f"duplicate command: {command.name}")
        self._commands[command.name] = command

    def dispatch(self, text: str, context: dict | None = None, prefix: str = ".") -> str | None:
        context = context or {}
        text = text.strip()
        if not text.startswith(prefix):
            return None
        head, _, args = text[len(prefix):].partition(" ")
        command = self._commands.get(head.lower())
        if command is None:
            return "❌ فرمان شناخته نشد؛ .help را بزن."
        try:
            return command.handler(args.strip(), context)
        except Exception:
            logging.exception("Command failed: %s", command.name)
            return "❌ اجرای فرمان با خطا روبه‌رو شد؛ جزئیات در فایل لاگ ثبت شد."

    def help_text(self) -> str:
        rows = ["📚 راهنمای فارسی NEXORA ULTRA", "هر فرمان را می‌توانی جداگانه کپی و ارسال کنی."]
        fa_names = {
            "help": "راهنما", "panel": "پنل", "menu": "منو", "tools": "ابزارها",
            "ping": "پینگ", "status": "وضعیت", "calc": "محاسبه",
            "cleanws": "فاصله", "dedupe": "تکراریها", "sortlines": "مرتبسازیخط",
            "freq": "فراوانی", "slug": "اسلاگ", "morse": "مورس", "unmorse": "رمزمورس",
            "rot13": "چرخش۱۳", "bin": "دودویی", "unbin": "متندودویی", "hex": "شانزده",
            "unhex": "بازکردنشانزده", "jsonfmt": "قالبجیسون", "jsonmin": "فشردهجیسون",
            "urls": "لینکها", "emails": "ایمیلها", "mask": "پنهان", "palindrome": "قرینه",
            "acronym": "سرواژه", "password": "رمز", "uuid": "شناسه", "dice": "تاس",
            "utc": "زمانجهانی", "base32": "بیس۳۲", "unbase32": "بازکردنبیس۳۲",
            "b64url": "بیس۶۴وب", "unb64url": "بازکردنبیس۶۴وب", "trimlines": "پاکسازیخط",
            "revlines": "وارونخط", "jsoncheck": "اعتبارجیسون", "paragraphs": "پاراگراف",
            "hashtags": "هشتگها", "mentions": "منشنها", "unique": "واژهیکتا",
            "sentences": "جملهها", "readingtime": "زمانمطالعه", "camel": "کمل",
            "snake": "اسنیک", "kebab": "کیب", "sortwords": "مرتبسازیواژه",
            "uniquewords": "واژهیونیک", "shufflelines": "درهمریزیخط", "htmlesc": "گریزhtml",
            "htmlunesc": "بازکردنhtml", "striphtml": "حذفhtml", "domain": "دامنه",
            "isurl": "اعتبارلینک", "mdtable": "جدول", "diff": "تفاوت", "lines": "خطوط",
            "words": "واژهها", "redact": "پوشاندن", "quote": "نقلقول", "unquote": "لغونقلقول",
            "kvjson": "جیسونکلید", "fingerprint": "اثرمتن", "wrap": "شکستنخط",
            "noblank": "حذفخطخالی", "revwords": "وارونواژه", "title": "عنوانی",
            "sentence": "جمله", "chars": "فراوانینویسه", "initials": "حروفاول",
            "repeattext": "تکرارمتن", "choose": "انتخاب", "randint": "عددتصادفی",
            "coin": "شیرخط", "8ball": "گوی", "scramble": "درهمریزی",
            "wordlines": "آمارمتن", "nopunct": "بدوننشانه", "altcase": "حروفمتناوب",
        }
        for command in sorted(self._commands.values(), key=lambda c: c.name):
            name = fa_names.get(command.name, command.name)
            usage = command.usage.replace("." + command.name, "." + name, 1)
            rows.append(f"{usage} — {command.description}")
        return "\n".join(rows)

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_calculate(expression: str) -> int | float:
    if not expression or len(expression) > 100:
        raise ValueError("invalid expression")
    tree = ast.parse(expression, mode="eval")
    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("power too large")
            result = _ALLOWED_BINOPS[type(node.op)](left, right)
            if abs(result) > 10**15:
                raise ValueError("result too large")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](visit(node.operand))
        raise ValueError("unsupported expression")
    return visit(tree)

def build_registry() -> CommandRegistry:
    registry = CommandRegistry()
    started = time.monotonic()
    registry.register(Command("help", ".help", "نمایش راهنمای فرمان‌ها",
                              lambda _a, ctx: ctx["registry"].help_text()))
    registry.register(Command("panel", ".panel", "نمایش پنل اصلی",
                              lambda _a, _ctx: "⚡ NEXORA ULTRA\n.help راهنما | .tools ابزارها | .games بازی‌ها | .status وضعیت"))
    registry.register(Command("menu", ".menu", "میانبر پنل اصلی",
                              lambda _a, ctx: ctx["registry"].dispatch(".panel", ctx)))
    registry.register(Command("tools", ".tools", "راهنمای ابزارهای متن",
                              lambda _a, _ctx: ".count متن | .reverse متن | .clean متن | .style bold متن | .urlenc متن | .urldec متن | .b64enc متن | .b64dec متن | .sha256 متن"))
    registry.register(Command("ping", ".ping", "بررسی پاسخ‌گویی", lambda _a, _c: "🏓 Pong"))
    registry.register(Command("status", ".status", "وضعیت هسته", lambda _a, _c: "✅ هسته فعال است"))
    registry.register(Command("calc", ".calc 12*8", "ماشین‌حساب امن",
                              lambda a, _c: f"🧮 {safe_calculate(a)}"))

    def add(name: str, usage: str, description: str, fn):
        registry.register(Command(name, usage, description, lambda a, _c: fn(a)))

    add("cleanws", ".cleanws متن", "یکنواخت‌سازی فاصله‌ها", extra_tools.normalize_whitespace)
    add("dedupe", ".dedupe چند خط", "حذف خط‌های تکراری", extra_tools.dedupe_lines)
    add("sortlines", ".sortlines چند خط", "مرتب‌سازی خط‌ها", extra_tools.sort_lines)
    add("freq", ".freq متن", "فراوانی واژه‌ها", extra_tools.word_frequency)
    add("slug", ".slug متن", "ساخت شناسه متنی URL-friendly", extra_tools.slugify)
    add("morse", ".morse TEXT", "تبدیل متن انگلیسی به مورس", extra_tools.morse_encode)
    add("unmorse", ".unmorse .- / -...", "تبدیل مورس به متن", extra_tools.morse_decode)
    add("rot13", ".rot13 متن", "کدگذاری چرخشی ROT13", extra_tools.rot13)
    add("bin", ".bin متن", "تبدیل UTF-8 به باینری", extra_tools.to_binary)
    add("unbin", ".unbin 01000001", "تبدیل باینری به متن", extra_tools.from_binary)
    add("hex", ".hex متن", "تبدیل UTF-8 به HEX", extra_tools.to_hex)
    add("unhex", ".unhex HEX", "تبدیل HEX به متن", extra_tools.from_hex)
    add("jsonfmt", ".jsonfmt JSON", "قالب‌بندی و مرتب‌سازی JSON", extra_tools.pretty_json)
    add("jsonmin", ".jsonmin JSON", "فشرده‌سازی JSON", extra_tools.compact_json)
    add("urls", ".urls متن", "استخراج لینک‌ها", lambda a: "\n".join(extra_tools.extract_urls(a)) or "لینکی پیدا نشد.")
    add("emails", ".emails متن", "استخراج ایمیل‌ها", lambda a: "\n".join(extra_tools.extract_emails(a)) or "ایمیلی پیدا نشد.")
    add("mask", ".mask متن", "پوشاندن ایمیل و شماره تلفن", extra_tools.mask_text)
    add("palindrome", ".palindrome متن", "بررسی قرینه بودن متن", lambda a: "بله ✅" if extra_tools.is_palindrome(a) else "خیر ❌")
    add("acronym", ".acronym عبارت", "ساخت سرواژه", extra_tools.acronym)
    add("password", ".password [طول]", "ساخت رمز تصادفی امن", lambda a: extra_tools.secure_password(int(a) if a else 20))
    add("uuid", ".uuid", "ساخت شناسه UUID", lambda _a: extra_tools.random_uuid())
    add("dice", ".dice [وجه]", "تاس با تعداد وجه دلخواه", lambda a: f"🎲 {extra_tools.dice(int(a) if a else 6)}")
    add("utc", ".utc", "زمان فعلی UTC", lambda _a: extra_tools.utc_timestamp())

    add("base32", ".base32 متن", "کدگذاری Base32", extra_tools.base32_encode)
    add("unbase32", ".unbase32 کد", "بازگشایی Base32", extra_tools.base32_decode)
    add("b64url", ".b64url متن", "کدگذاری Base64 سازگار با URL", extra_tools.urlsafe_base64_encode)
    add("unb64url", ".unb64url کد", "بازگشایی Base64 سازگار با URL", extra_tools.urlsafe_base64_decode)
    add("trimlines", ".trimlines متن چندخطی", "حذف فاصله ابتدا و انتهای هر خط", extra_tools.trim_lines)
    add("revlines", ".revlines متن چندخطی", "معکوس کردن ترتیب خطوط", extra_tools.reverse_lines)
    add("jsoncheck", ".jsoncheck JSON", "اعتبارسنجی JSON بدون تغییر ورودی", extra_tools.validate_json)
    add("paragraphs", ".paragraphs متن", "شمارش پاراگراف‌های متن", lambda a: str(extra_tools.count_paragraphs(a)))
    add("hashtags", ".hashtags متن", "استخراج هشتگ‌ها", extra_tools.extract_hashtags)
    add("mentions", ".mentions متن", "استخراج منشن‌ها", extra_tools.extract_mentions)
    add("unique", ".unique متن", "شمارش واژه‌های یکتا", lambda a: str(extra_tools.count_unique_words(a)))
    add("sentences", ".sentences متن", "شمارش جمله‌ها", lambda a: str(extra_tools.count_sentences(a)))
    add("readingtime", ".readingtime متن", "برآورد زمان مطالعه", extra_tools.estimated_reading_time)
    add("camel", ".camel متن", "تبدیل به camelCase", extra_tools.camel_case)
    add("snake", ".snake متن", "تبدیل به snake_case", extra_tools.snake_case)
    add("kebab", ".kebab متن", "تبدیل به kebab-case", extra_tools.kebab_case)
    add("sortwords", ".sortwords متن", "مرتب‌سازی واژه‌ها", extra_tools.sort_words)
    add("uniquewords", ".uniquewords متن", "حذف واژه‌های تکراری", extra_tools.unique_words)
    add("shufflelines", ".shufflelines متن چندخطی", "درهم‌ریختن ترتیب خطوط", extra_tools.shuffle_lines)
    add("htmlesc", ".htmlesc متن", "Escape کردن HTML", extra_tools.html_escape)
    add("htmlunesc", ".htmlunesc متن", "Unescape کردن HTML", extra_tools.html_unescape)
    add("striphtml", ".striphtml متن", "حذف تگ‌های HTML", extra_tools.strip_html)
    add("domain", ".domain آدرس", "استخراج دامنه URL", extra_tools.url_domain)
    add("isurl", ".isurl آدرس", "اعتبارسنجی ساختار URL", lambda a: "معتبر ✅" if extra_tools.is_valid_url(a) else "نامعتبر ❌")
    add("mdtable", ".mdtable سرستون|ردیف", "ساخت جدول Markdown از خطوط جداشده با |", extra_tools.markdown_table)
    add("diff", ".diff متن اول||متن دوم", "نمایش تفاوت دو متن", lambda a: extra_tools.text_diff(*a.split("||", 1)) if "||" in a else "روش: .diff متن اول||متن دوم")
    add("lines", ".lines متن", "شمارش خطوط", lambda a: str(extra_tools.count_lines(a)))
    add("words", ".words متن", "شمارش واژه‌ها", lambda a: str(extra_tools.count_words(a)))
    add("redact", ".redact متن", "پوشاندن رقم‌ها", extra_tools.redact_digits)
    add("quote", ".quote متن چندخطی", "نقل‌قول کردن خطوط", extra_tools.quote_lines)
    add("unquote", ".unquote متن", "برداشتن پیشوند نقل‌قول", extra_tools.unquote_lines)
    add("kvjson", ".kvjson key=value", "تبدیل خطوط کلید=مقدار به JSON", extra_tools.parse_key_value)
    add("fingerprint", ".fingerprint متن", "هش نرمال‌شده متن", extra_tools.text_fingerprint)
    add("wrap", ".wrap عرض|متن", "شکستن خطوط متن", lambda a: extra_tools.wrap_text(a.partition("|")[2], int(a.partition("|")[0]) if a.partition("|")[0].isdigit() else 60))
    add("noblank", ".noblank متن", "حذف خطوط خالی", extra_tools.remove_blank_lines)
    add("revwords", ".revwords متن", "معکوس کردن ترتیب واژه‌ها", extra_tools.reverse_words)
    add("title", ".title متن", "تبدیل به Title Case", extra_tools.title_case)
    add("sentence", ".sentence متن", "تبدیل به Sentence case", extra_tools.sentence_case)
    add("chars", ".chars متن", "فراوانی نویسه‌ها", extra_tools.count_characters)
    add("initials", ".initials عبارت", "حروف اول واژه‌ها", extra_tools.initials)
    add("repeattext", ".repeattext تعداد|متن", "تکرار متن برای قالب‌بندی", lambda a: extra_tools.repeat_text(a.partition("|")[2], int(a.partition("|")[0])))
    add("choose", ".choose گزینه۱، گزینه۲", "انتخاب تصادفی از گزینه‌ها", extra_tools.random_choice)
    add("randint", ".randint حداقل حداکثر", "عدد تصادفی در بازه", lambda a: str(extra_tools.random_integer(a)))
    add("coin", ".coin", "شیر یا خط", lambda _a: extra_tools.coin_flip())
    add("8ball", ".8ball", "پاسخ سرگرمی گوی جادویی", lambda _a: extra_tools.eight_ball())
    add("scramble", ".scramble کلمه", "به‌هم‌ریختن حروف کلمه", extra_tools.scramble_word)
    add("wordlines", ".wordlines متن", "آمار خط و واژه و پاراگراف", extra_tools.word_count_lines)
    add("nopunct", ".nopunct متن", "حذف علائم نگارشی", extra_tools.strip_punctuation)
    add("altcase", ".altcase متن", "حروف یکی‌درمیان بزرگ و کوچک", extra_tools.alternating_case)
    return registry
