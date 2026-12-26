from nexora.text_tools import decorate, persian_digits, reverse_text

def test_persian_digits():
    assert persian_digits("2026") == "۲۰۲۶"

def test_reverse():
    assert reverse_text("abc") == "cba"

def test_styles():
    assert decorate("ABC", "bold") != "ABC"


def test_text_stats_and_encodings():
    from nexora.text_tools import (
        text_stats, url_encode, url_decode, base64_encode, base64_decode, sha256_text
    )
    assert text_stats("سلام دنیا")["words"] == 2
    assert url_decode(url_encode("سلام دنیا")) == "سلام دنیا"
    assert base64_decode(base64_encode("سلام")) == "سلام"
    assert len(sha256_text("سلام")) == 64


def test_base64_rejects_invalid_input():
    import pytest
    from nexora.text_tools import base64_decode
    with pytest.raises(ValueError):
        base64_decode("%%%")
