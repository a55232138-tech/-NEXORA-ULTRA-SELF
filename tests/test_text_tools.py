from nexora.text_tools import decorate, persian_digits, reverse_text

def test_persian_digits():
    assert persian_digits("2026") == "۲۰۲۶"

def test_reverse():
    assert reverse_text("abc") == "cba"

def test_styles():
    assert decorate("ABC", "bold") != "ABC"
