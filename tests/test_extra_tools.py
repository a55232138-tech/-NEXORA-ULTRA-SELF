import pytest

from nexora import extra_tools
from nexora.core import build_registry


def test_text_cleanup_and_line_tools():
    assert extra_tools.normalize_whitespace("  سلام   دنیا\n") == "سلام دنیا"
    assert extra_tools.dedupe_lines("a\na\nb\n") == "a\nb"
    assert extra_tools.sort_lines("c\na\nb") == "a\nb\nc"
    assert "سلام: 2" in extra_tools.word_frequency("سلام دنیا سلام")


def test_slug_and_morse_roundtrip():
    assert extra_tools.slugify("Hello, World!") == "hello-world"
    assert extra_tools.morse_decode(extra_tools.morse_encode("SOS 42")) == "SOS 42"


def test_binary_and_hex_roundtrip_utf8():
    value = "سلام Nexora"
    assert extra_tools.from_binary(extra_tools.to_binary(value)) == value
    assert extra_tools.from_hex(extra_tools.to_hex(value)) == value
    with pytest.raises(ValueError):
        extra_tools.from_binary("101")


def test_json_helpers():
    source = '{"b": 2, "a": [1, 2]}'
    assert '"a"' in extra_tools.pretty_json(source)
    assert extra_tools.compact_json(source) == '{"b":2,"a":[1,2]}'
    with pytest.raises(ValueError):
        extra_tools.pretty_json("{bad")


def test_extract_and_mask():
    text = "https://example.com test@example.org +989121234567"
    assert extra_tools.extract_urls(text) == ["https://example.com"]
    assert extra_tools.extract_emails(text) == ["test@example.org"]
    masked = extra_tools.mask_text(text)
    assert "test@example.org" not in masked
    assert "989121234567" not in masked


def test_misc_utilities():
    assert extra_tools.is_palindrome("A man, a plan, a canal: Panama")
    assert extra_tools.acronym("National Aeronautics Space") == "NAS"
    assert len(extra_tools.random_uuid()) == 36
    assert len(extra_tools.secure_password(24)) == 24
    with pytest.raises(ValueError):
        extra_tools.secure_password(4)
    assert 1 <= extra_tools.dice(6) <= 6


def test_extra_commands_are_registered_and_work():
    registry = build_registry()
    context = {"registry": registry}
    assert registry.dispatch(".slug Hello World", context) == "hello-world"
    assert registry.dispatch(".morse SOS", context) == "... --- ..."
    assert ".قالبجیسون JSON" in registry.help_text()
    assert registry.dispatch('.قالبجیسون {"b":2,"a":1}', context).startswith("{\n  \"a\": 1,")
    assert registry.dispatch(".uuid", context)


def test_extra_text_and_party_helpers():
    assert extra_tools.remove_blank_lines("a\n\n b ") == "a\n b "
    assert extra_tools.reverse_words("one two three") == "three two one"
    assert extra_tools.title_case("hello world") == "Hello World"
    assert extra_tools.sentence_case("hELLO WORLD") == "Hello world"
    assert extra_tools.initials("National Aeronautics Space") == "N A S"
    assert extra_tools.repeat_text("ha", 3) == "ha\nha\nha"
    assert extra_tools.random_choice("red, blue") in {"red", "blue"}
    assert 5 <= extra_tools.random_integer("5 9") <= 9
    assert extra_tools.coin_flip() in {"شیر 🦁", "خط 👑"}
    assert extra_tools.eight_ball()
    assert extra_tools.scramble_word("hello") != "hello"
    assert "واژه‌ها: 2" in extra_tools.word_count_lines("hello world")
    assert extra_tools.strip_punctuation("hi, there!") == "hi there"
    assert extra_tools.alternating_case("abcdef") == "AbCdEf"
    assert extra_tools.wrap_text("one two three four", 10)
    with pytest.raises(ValueError):
        extra_tools.random_integer("9 2")



def test_new_encodings_and_text_helpers_roundtrip():
    value = "سلام Nexora?"
    assert extra_tools.base32_decode(extra_tools.base32_encode(value)) == value
    assert extra_tools.urlsafe_base64_decode(extra_tools.urlsafe_base64_encode(value)) == value
    assert extra_tools.trim_lines("  a  \n b ") == "a\nb"
    assert extra_tools.reverse_lines("one\ntwo\nthree") == "three\ntwo\none"
    assert extra_tools.validate_json('{"ok":true}').startswith("JSON معتبر")
    assert extra_tools.validate_json("{bad").startswith("نامعتبر")
    assert extra_tools.count_paragraphs("one\n\ntwo") == 2


def test_new_commands_are_registered_and_dispatchable():
    registry = build_registry()
    context = {"registry": registry}
    encoded = registry.dispatch(".base32 سلام", context)
    assert registry.dispatch(".unbase32 " + encoded, context) == "سلام"
    assert registry.dispatch(".jsoncheck [1,2]", context).startswith("JSON معتبر")
    assert registry.dispatch(".paragraphs اول\n\nدوم", context) == "2"



def test_social_text_and_reading_analysis():
    assert extra_tools.extract_hashtags("سلام #خبر #خبر #سروش") == "#خبر\n#سروش"
    assert extra_tools.extract_mentions("@alpha hello @beta @alpha") == "@alpha\n@beta"
    assert extra_tools.count_unique_words("One one TWO") == 2
    assert extra_tools.count_sentences("سلام! خوبی؟ بله.") == 3
    assert "3 واژه" in extra_tools.estimated_reading_time("one two three")
