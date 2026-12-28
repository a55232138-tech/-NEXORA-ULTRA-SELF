"""Extra offline utilities for text, data and small everyday tasks."""
from __future__ import annotations

import json
import re
import secrets
import string
import uuid
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import urlparse

_MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
    "3": "...--", "4": "....-", "5": ".....", "6": "-....",
    "7": "--...", "8": "---..", "9": "----.",
}
_MORSE_REV = {value: key for key, value in _MORSE.items()}


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def dedupe_lines(text: str) -> str:
    seen, rows = set(), []
    for line in text.splitlines():
        key = line.strip()
        if key and key not in seen:
            seen.add(key)
            rows.append(line)
    return "\n".join(rows)


def sort_lines(text: str, reverse: bool = False) -> str:
    return "\n".join(sorted(text.splitlines(), key=str.casefold, reverse=reverse))


def word_frequency(text: str, limit: int = 15) -> str:
    words = re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)
    counts = Counter(words)
    return "\n".join(f"{word}: {count}" for word, count in counts.most_common(max(1, min(limit, 50))))


def slugify(text: str) -> str:
    value = text.casefold().strip()
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE)
    return re.sub(r"[-\s]+", "-", value).strip("-_")


def morse_encode(text: str) -> str:
    return " / ".join(" ".join(_MORSE[ch] for ch in word if ch in _MORSE)
                      for word in text.upper().split())


def morse_decode(text: str) -> str:
    words = []
    for word in text.strip().split("/"):
        chars = []
        for code in word.split():
            if code not in _MORSE_REV:
                raise ValueError(f"کد مورس نامعتبر: {code}")
            chars.append(_MORSE_REV[code])
        words.append("".join(chars))
    return " ".join(words)


def rot13(text: str) -> str:
    import codecs
    return codecs.decode(text, "rot_13")


def to_binary(text: str) -> str:
    return " ".join(format(byte, "08b") for byte in text.encode("utf-8"))


def from_binary(text: str) -> str:
    try:
        chunks = text.split()
        if not chunks or any(not re.fullmatch(r"[01]{8}", part) for part in chunks):
            raise ValueError
        return bytes(int(part, 2) for part in chunks).decode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("ورودی باینری UTF-8 معتبر نیست.") from exc


def to_hex(text: str) -> str:
    return text.encode("utf-8").hex()


def from_hex(text: str) -> str:
    try:
        return bytes.fromhex(text).decode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("ورودی HEX معتبر نیست.") from exc


def pretty_json(text: str) -> str:
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, indent=2, sort_keys=True)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON نامعتبر در خط {exc.lineno}، ستون {exc.colno}") from exc


def compact_json(text: str) -> str:
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, separators=(",", ":"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON نامعتبر در خط {exc.lineno}، ستون {exc.colno}") from exc


def extract_urls(text: str) -> list[str]:
    found = re.findall(r"https?://[^\s<>]+", text, flags=re.IGNORECASE)
    return list(dict.fromkeys(found))


def extract_emails(text: str) -> list[str]:
    found = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return list(dict.fromkeys(found))


def mask_text(text: str) -> str:
    def email_mask(match):
        local, domain = match.group(1), match.group(2)
        return (local[:1] + "***@" + domain) if local else "***@" + domain
    text = re.sub(r"([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", email_mask, text)
    return re.sub(r"(?<!\w)(\+?\d[\d -]{6,}\d)(?!\w)",
                  lambda m: m.group(1)[:3] + "****" + m.group(1)[-2:], text)


def is_palindrome(text: str) -> bool:
    normalized = "".join(ch.casefold() for ch in text if ch.isalnum())
    return bool(normalized) and normalized == normalized[::-1]


def acronym(text: str) -> str:
    return "".join(word[0].upper() for word in re.findall(r"[^\W_]+", text, flags=re.UNICODE))


def secure_password(length: int = 20) -> str:
    if not 8 <= length <= 128:
        raise ValueError("طول رمز باید بین ۸ تا ۱۲۸ باشد.")
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def random_uuid() -> str:
    return str(uuid.uuid4())


def dice(sides: int = 6) -> int:
    import random
    if not 2 <= sides <= 1000:
        raise ValueError("تعداد وجه باید بین ۲ تا ۱۰۰۰ باشد.")
    return random.randint(1, sides)


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def wrap_text(text: str, width: int = 60) -> str:
    import textwrap
    if not 10 <= width <= 200:
        raise ValueError("عرض باید بین ۱۰ تا ۲۰۰ باشد.")
    return "\n".join(textwrap.fill(line, width=width) for line in text.splitlines())


def remove_blank_lines(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if line.strip())


def reverse_words(text: str) -> str:
    return " ".join(text.split()[::-1])


def title_case(text: str) -> str:
    return text.title()


def sentence_case(text: str) -> str:
    value = text.strip().lower()
    return value[:1].upper() + value[1:] if value else value


def count_characters(text: str) -> str:
    from collections import Counter
    counts = Counter(ch for ch in text if not ch.isspace())
    return "\n".join(f"{ch}: {count}" for ch, count in counts.most_common(30))


def initials(text: str) -> str:
    return " ".join(word[:1].upper() for word in text.split())


def repeat_text(text: str, count: int = 2) -> str:
    if not 1 <= count <= 20:
        raise ValueError("تعداد باید بین ۱ تا ۲۰ باشد.")
    if len(text) * count > 4000:
        raise ValueError("خروجی بیشتر از ۴۰۰۰ نویسه می‌شود.")
    return "\n".join([text] * count)


def random_choice(text: str) -> str:
    import random
    choices = [item.strip() for item in re.split(r"[,،|\n]", text) if item.strip()]
    if len(choices) < 2:
        raise ValueError("حداقل دو گزینه را با ویرگول جدا کن.")
    return random.choice(choices)


def random_integer(text: str) -> int:
    import random
    parts = text.split()
    if len(parts) != 2:
        raise ValueError("دو عدد حداقل و حداکثر وارد کن.")
    low, high = map(int, parts)
    if low > high or high - low > 10**9:
        raise ValueError("بازه نامعتبر است.")
    return random.randint(low, high)


def coin_flip() -> str:
    import secrets
    return secrets.choice(["شیر 🦁", "خط 👑"])


def eight_ball() -> str:
    import secrets
    return secrets.choice([
        "قطعاً بله ✅", "احتمالاً بله 🙂", "نشانه‌ها مثبت‌اند ✨",
        "فعلاً مشخص نیست 🤔", "دوباره بعداً بپرس ⏳", "احتمالاً نه 🙃",
        "بهتر است رویش حساب نکنی ❌",
    ])


def scramble_word(text: str) -> str:
    import random
    value = text.strip()
    if len(value) < 3:
        raise ValueError("کلمه باید حداقل سه حرف داشته باشد.")
    chars = list(value)
    for _ in range(10):
        random.shuffle(chars)
        result = "".join(chars)
        if result != value:
            return result
    return "".join(reversed(value))


def word_count_lines(text: str) -> str:
    lines = text.splitlines()
    words = re.findall(r"[^\W_]+", text, flags=re.UNICODE)
    return f"خطوط: {len(lines)} | واژه‌ها: {len(words)} | پاراگراف‌های غیرخالی: {sum(bool(x.strip()) for x in lines)}"


def strip_punctuation(text: str) -> str:
    import unicodedata
    return "".join(ch for ch in text if not unicodedata.category(ch).startswith("P"))


def alternating_case(text: str) -> str:
    index = 0
    out = []
    for ch in text:
        if ch.isalpha():
            out.append(ch.upper() if index % 2 == 0 else ch.lower())
            index += 1
        else:
            out.append(ch)
    return "".join(out)


def title_case(text: str) -> str:
    return text.title()


def sentence_case(text: str) -> str:
    value = normalize_whitespace(text)
    return value[:1].upper() + value[1:].lower() if value else value


def camel_case(text: str) -> str:
    words = re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)
    return (words[0] if words else "") + "".join(w[:1].upper() + w[1:] for w in words[1:])


def snake_case(text: str) -> str:
    words = re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)
    return "_".join(words)


def kebab_case(text: str) -> str:
    return snake_case(text).replace("_", "-")


def wrap_text(text: str, width: int = 72) -> str:
    import textwrap
    if not 10 <= width <= 240:
        raise ValueError("عرض باید بین ۱۰ تا ۲۴۰ باشد.")
    return "\n".join(textwrap.wrap(text, width=width, replace_whitespace=False,
                                      drop_whitespace=True, break_long_words=False))


def reverse_words(text: str) -> str:
    return " ".join(text.split()[::-1])


def sort_words(text: str, reverse: bool = False) -> str:
    words = re.findall(r"[^\W_]+", text, flags=re.UNICODE)
    return " ".join(sorted(words, key=str.casefold, reverse=reverse))


def unique_words(text: str) -> str:
    seen, result = set(), []
    for word in re.findall(r"[^\W_]+", text, flags=re.UNICODE):
        key = word.casefold()
        if key not in seen:
            seen.add(key)
            result.append(word)
    return " ".join(result)


def shuffle_lines(text: str) -> str:
    import random
    rows = text.splitlines()
    random.shuffle(rows)
    return "\n".join(rows)


def html_escape(text: str) -> str:
    import html
    return html.escape(text, quote=True)


def html_unescape(text: str) -> str:
    import html
    return html.unescape(text)


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]{0,1000}>", "", html_unescape(text))


def url_domain(url: str) -> str:
    parsed = urlparse(url if "://" in url else "https://" + url)
    host = parsed.hostname
    if (parsed.scheme not in {"http", "https"} or not host
            or any(ch.isspace() for ch in host)
            or not re.fullmatch(r"[A-Za-z0-9.-]+", host)
            or host.startswith(".") or host.endswith(".")
            or ".." in host):
        raise ValueError("آدرس معتبر نیست.")
    return host.lower()


def is_valid_url(value: str) -> bool:
    try:
        url_domain(value.strip())
        return True
    except ValueError:
        return False


def markdown_table(text: str) -> str:
    rows = [line.split("|") for line in text.splitlines() if line.strip()]
    if not rows:
        return "متنی برای جدول وجود ندارد."
    width = max(len(row) for row in rows)
    normalized = [[cell.strip() for cell in row] + [""] * (width-len(row)) for row in rows]
    header = "| " + " | ".join(normalized[0]) + " |"
    divider = "| " + " | ".join("---" for _ in range(width)) + " |"
    body = ["| " + " | ".join(row) + " |" for row in normalized[1:]]
    return "\n".join([header, divider, *body])


def text_diff(left: str, right: str) -> str:
    import difflib
    diff = difflib.unified_diff(left.splitlines(), right.splitlines(),
                                fromfile="قبل", tofile="بعد", lineterm="")
    result = "\n".join(diff)
    return result or "تفاوتی پیدا نشد."


def count_lines(text: str) -> int:
    return len(text.splitlines())


def count_words(text: str) -> int:
    return len(re.findall(r"[^\W_]+", text, flags=re.UNICODE))


def count_characters(text: str) -> int:
    return len(text)


def redact_digits(text: str) -> str:
    return re.sub(r"\\d", "•", text)


def quote_lines(text: str, prefix: str = "> ") -> str:
    return "\n".join(prefix + line for line in text.splitlines())


def unquote_lines(text: str) -> str:
    return "\n".join(re.sub(r"^\s*>\s?", "", line) for line in text.splitlines())


def random_choice(text: str) -> str:
    import random
    choices = [item.strip() for item in re.split(r"[,،|]", text) if item.strip()]
    if not choices:
        raise ValueError("گزینه‌ای وارد نشده است.")
    return random.choice(choices)


def parse_key_value(text: str) -> str:
    pairs = []
    for item in text.splitlines():
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        if key.strip():
            pairs.append((key.strip(), value.strip()))
    return json.dumps(dict(pairs), ensure_ascii=False, indent=2)


def text_fingerprint(text: str) -> str:
    import hashlib
    normalized = normalize_whitespace(text).casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()



def base32_encode(text: str) -> str:
    import base64
    return base64.b32encode(text.encode("utf-8")).decode("ascii")


def base32_decode(text: str) -> str:
    import base64
    try:
        return base64.b32decode(text.strip().upper(), casefold=True).decode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("ورودی Base32 معتبر نیست.") from exc


def urlsafe_base64_encode(text: str) -> str:
    import base64
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=")


def urlsafe_base64_decode(text: str) -> str:
    import base64
    try:
        padded = text.strip() + "=" * (-len(text.strip()) % 4)
        return base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("ورودی Base64 URL-safe معتبر نیست.") from exc


def trim_lines(text: str) -> str:
    return "\n".join(line.strip() for line in text.splitlines())


def reverse_lines(text: str) -> str:
    return "\n".join(text.splitlines()[::-1])


def validate_json(text: str) -> str:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        return f"نامعتبر ❌ — خط {exc.lineno}، ستون {exc.colno}"
    kind = type(value).__name__
    return f"JSON معتبر است ✅ (نوع ریشه: {kind})"


def count_paragraphs(text: str) -> int:
    if not text.strip():
        return 0
    return len([part for part in re.split(r"\n[ \t]*\n+", text.strip()) if part.strip()])



def extract_hashtags(text: str) -> str:
    values = re.findall(r"(?<!\\w)#[\\w\\u0600-\\u06FF]+", text, flags=re.UNICODE)
    return "\\n".join(dict.fromkeys(values)) or "هشتگی پیدا نشد."


def extract_mentions(text: str) -> str:
    values = re.findall(r"(?<![\\w@])@[A-Za-z0-9_]{2,32}", text)
    return "\\n".join(dict.fromkeys(values)) or "منشن معتبری پیدا نشد."


def count_unique_words(text: str) -> int:
    return len({word.casefold() for word in re.findall(r"[^\\W_]+", text, flags=re.UNICODE)})


def count_sentences(text: str) -> int:
    chunks = [part for part in re.split(r"[.!?؟。]+", text) if part.strip()]
    return len(chunks)


def estimated_reading_time(text: str, words_per_minute: int = 200) -> str:
    if not 60 <= words_per_minute <= 1000:
        raise ValueError("سرعت مطالعه باید بین ۶۰ تا ۱۰۰۰ واژه در دقیقه باشد.")
    words = count_words(text)
    seconds = round(words * 60 / words_per_minute)
    minutes, remainder = divmod(seconds, 60)
    return f"{words} واژه — حدود {minutes} دقیقه و {remainder} ثانیه"
