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
    return "\\n".join(textwrap.fill(line, width=width) for line in text.splitlines())


def remove_blank_lines(text: str) -> str:
    return "\\n".join(line for line in text.splitlines() if line.strip())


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
    return "\\n".join(f"{ch}: {count}" for ch, count in counts.most_common(30))


def initials(text: str) -> str:
    return " ".join(word[:1].upper() for word in text.split())


def repeat_text(text: str, count: int = 2) -> str:
    if not 1 <= count <= 20:
        raise ValueError("تعداد باید بین ۱ تا ۲۰ باشد.")
    if len(text) * count > 4000:
        raise ValueError("خروجی بیشتر از ۴۰۰۰ نویسه می‌شود.")
    return "\\n".join([text] * count)


def random_choice(text: str) -> str:
    import random
    choices = [item.strip() for item in re.split(r"[,،|\\n]", text) if item.strip()]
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
    words = re.findall(r"[^\\W_]+", text, flags=re.UNICODE)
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
