import pytest

from portfolio.core.sanitize import clean_text, is_allowed_url


def test_clean_text_normalizes_whitespace_and_drops_control_characters():
    assert clean_text("  a\u00a0b\n\tc\u200b\x00d  ") == "a b cd"


def test_clean_text_truncates_with_ellipsis():
    result = clean_text("x" * 50, max_length=10)
    assert len(result) == 10
    assert result.endswith("…")


@pytest.mark.parametrize("value", [None, 1, ["a"], {"a": 1}])
def test_clean_text_non_strings_become_empty(value):
    assert clean_text(value) == ""


@pytest.mark.parametrize(
    ("url", "allowed"),
    [
        ("https://github.com/farevalon", True),
        ("https://doi.org/10.1/x", True),
        ("http://github.com/farevalon", False),
        ("https://github.com.evil.com/", False),
        ("https://user@github.com/", False),
        ("javascript:alert(1)", False),
        ("https://github.com/" + "a" * 3000, False),
        (None, False),
    ],
)
def test_is_allowed_url(url, allowed):
    assert is_allowed_url(url) is allowed
