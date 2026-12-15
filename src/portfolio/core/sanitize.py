"""Validation and cleaning for text and links that end up on the page.

Content from external sources (ORCID) is data: it is cleaned and truncated, then shown only in table cells (never
as Markdown), so it can neither inject formatting or links nor blow up the layout.
"""

import re
import unicodedata
from urllib.parse import urlparse

from portfolio.core.config import ALLOWED_LINK_HOSTS

_WHITESPACE = re.compile(r"\s+")


def clean_text(value: object, max_length: int = 300) -> str:
    """Return ``value`` as a single line of printable text, at most ``max_length`` characters.

    Non-strings become ``""``. Control and format characters are dropped and whitespace runs (including
    non-breaking spaces) collapse to one space. Longer text is cut and ends with an ellipsis.
    """
    if not isinstance(value, str):
        return ""
    text = "".join(ch for ch in value if unicodedata.category(ch)[0] != "C" or ch in "\t\n\r")
    text = _WHITESPACE.sub(" ", text).strip()
    if len(text) > max_length:
        text = text[: max_length - 1].rstrip() + "…"
    return text


def is_allowed_url(url: object, allowed_hosts: frozenset[str] = ALLOWED_LINK_HOSTS) -> bool:
    """Return True if ``url`` is an https URL without credentials on one of ``allowed_hosts``."""
    if not isinstance(url, str) or len(url) > 2000:
        return False
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and parsed.hostname in allowed_hosts
        and parsed.username is None
        and parsed.password is None
    )
