"""Local text styling helpers; these do not send messages."""
from __future__ import annotations
import unicodedata

_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def persian_digits(text: str) -> str:
    return text.translate(_DIGITS)

def reverse_text(text: str) -> str:
    return text[::-1]

def remove_diacritics(text: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", text)
                   if unicodedata.category(ch) != "Mn")

def monospace_ascii(text: str) -> str:
    out=[]
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr(0x1D68A + ord(ch)-ord("a")))
        elif "A" <= ch <= "Z":
            out.append(chr(0x1D670 + ord(ch)-ord("A")))
        elif "0" <= ch <= "9":
            out.append(chr(0x1D7F6 + ord(ch)-ord("0")))
        else:
            out.append(ch)
    return "".join(out)

def decorate(text: str, style: str) -> str:
    styles = {
        "bold": lambda s: "".join(
            chr(0x1D400 + ord(c)-65) if "A" <= c <= "Z" else
            chr(0x1D41A + ord(c)-97) if "a" <= c <= "z" else c for c in s),
        "italic": lambda s: "".join(
            chr(0x1D434 + ord(c)-65) if "A" <= c <= "Z" else
            chr(0x1D44E + ord(c)-97) if "a" <= c <= "z" else c for c in s),
        "bubble": lambda s: "".join(
            chr(0x24B6 + ord(c)-65) if "A" <= c <= "Z" else
            chr(0x24D0 + ord(c)-97) if "a" <= c <= "z" else c for c in s),
        "fullwidth": lambda s: "".join(
            chr(ord(c)+0xFEE0) if 33 <= ord(c) <= 126 else c for c in s),
        "mono": monospace_ascii,
    }
    if style not in styles:
        raise ValueError("style must be one of: " + ", ".join(styles))
    return styles[style](text)


def text_stats(text: str) -> dict[str, int]:
    return {
        "characters": len(text),
        "characters_no_spaces": sum(not ch.isspace() for ch in text),
        "words": len(text.split()),
        "lines": len(text.splitlines()) if text else 0,
    }


def url_encode(text: str) -> str:
    from urllib.parse import quote
    return quote(text, safe="")


def url_decode(text: str) -> str:
    from urllib.parse import unquote
    return unquote(text)


def base64_encode(text: str) -> str:
    import base64
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def base64_decode(text: str) -> str:
    import base64
    try:
        raw = base64.b64decode(text.encode("ascii"), validate=True)
        return raw.decode("utf-8")
    except (ValueError, UnicodeError) as exc:
        raise ValueError("invalid UTF-8 base64 input") from exc


def sha256_text(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
