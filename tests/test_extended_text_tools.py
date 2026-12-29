from nexora import extra_tools
from nexora.core import build_registry


def test_case_converters_and_word_helpers():
    assert extra_tools.camel_case("hello world") == "helloWorld"
    assert extra_tools.snake_case("Hello World") == "hello_world"
    assert extra_tools.kebab_case("Hello World") == "hello-world"
    assert extra_tools.reverse_words("one two three") == "three two one"
    assert extra_tools.unique_words("A b a B c") == "A b c"


def test_html_url_and_markdown_helpers():
    assert extra_tools.html_unescape(extra_tools.html_escape("<b>hi</b>")) == "<b>hi</b>"
    assert extra_tools.strip_html("<b>hello</b>") == "hello"
    assert extra_tools.url_domain("https://Example.com/path") == "example.com"
    assert extra_tools.is_valid_url("example.com")
    assert not extra_tools.is_valid_url("not a url")
    table = extra_tools.markdown_table("name|age\nAli|16")
    assert "| name | age |" in table and "| Ali | 16 |" in table


def test_diff_counts_quotes_and_key_value():
    assert "--- قبل" in extra_tools.text_diff("a", "b")
    assert extra_tools.text_diff("same", "same") == "تفاوتی پیدا نشد."
    assert extra_tools.count_lines("a\nb") == 2
    assert extra_tools.count_words("سلام دنیا") == 2
    assert extra_tools.count_characters("abc") == 3
    assert extra_tools.unquote_lines(extra_tools.quote_lines("a\nb")) == "a\nb"
    assert '"name": "Ali"' in extra_tools.parse_key_value("name=Ali")
    assert len(extra_tools.text_fingerprint("Hello  world")) == 64


def test_extended_commands_registered():
    registry = build_registry()
    context = {"registry": registry}
    assert registry.dispatch(".camel hello world", context) == "helloWorld"
    assert registry.dispatch(".domain https://example.com/a", context) == "example.com"
    assert registry.dispatch(".words سلام دنیا", context) == "2"
    assert ".اثرمتن متن" in registry.help_text()
    assert registry.dispatch(".اثرمتن Hello  world", context) == extra_tools.text_fingerprint("Hello  world")
