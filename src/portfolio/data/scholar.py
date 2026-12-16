"""Citation figures from a public Google Scholar profile.

Google Scholar has no API. Its robots.txt allows profile pages (``/citations?user=…``) but not paging through them,
so the server reads the first page once a day and takes only the three numbers in the citation box. Scholar entries
carry no DOIs, so they are not merged into the publication list. ResearchGate is not read at all: it answers
automated requests with a CAPTCHA.
"""

import re
from typing import Any
from urllib.parse import urlencode

import requests

from portfolio.core.config import SETTINGS, Settings
from portfolio.data.models import ScholarMetrics

SCHOLAR_ID = re.compile(r"^[A-Za-z0-9_-]{12}$")
# The citation box: citations, h-index, i10-index, each for "All" and "Since <year>".
_STAT_CELL = re.compile(r'<td class="gsc_rsb_std">(\d{1,7})</td>')


class ScholarUnavailable(RuntimeError):
    """The Google Scholar profile could not be read (network, blocked, or the page layout changed)."""


def parse_metrics(page: Any) -> ScholarMetrics:
    """Read citations, h-index and i10-index (all years) from a Scholar profile page."""
    if not isinstance(page, str):
        raise ScholarUnavailable("unexpected Scholar response")
    cells = [int(value) for value in _STAT_CELL.findall(page)]
    if len(cells) < 6:
        raise ScholarUnavailable("citation box not found (blocked, or the page layout changed)")
    return ScholarMetrics(citations=cells[0], h_index=cells[2], i10_index=cells[4])


def fetch_metrics(scholar_id: str, settings: Settings = SETTINGS) -> ScholarMetrics:
    """Download one Scholar profile page and read its citation figures.

    Raises:
        ValueError: if ``scholar_id`` does not look like a Scholar profile id.
        ScholarUnavailable: on network errors, timeouts, HTTP errors (Scholar answers bots with 429), oversized
            responses or an unrecognised page.
    """
    if not SCHOLAR_ID.match(scholar_id):
        raise ValueError(f"not a Google Scholar profile id: {scholar_id!r}")
    query = urlencode({"user": scholar_id, "hl": "en"})
    try:
        response = requests.get(
            f"{settings.scholar_base}/citations?{query}",
            headers={"User-Agent": settings.user_agent},
            timeout=settings.scholar_timeout_s,
        )
        response.raise_for_status()
        if len(response.content) > settings.scholar_max_bytes:
            raise ScholarUnavailable("Scholar response too large")
        page = response.text
    except requests.RequestException as error:
        raise ScholarUnavailable(f"Scholar request failed: {type(error).__name__}") from error
    return parse_metrics(page)
