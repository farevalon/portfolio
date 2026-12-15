"""Publications from the public ORCID API (no key needed).

The server makes the call, not the visitor's browser, and the result is cached (see ``ui/cached.py``). Everything
taken from the response is validated and cleaned: it is third-party data.
"""

import re
from typing import Any
from urllib.parse import quote

import requests

from portfolio.core.config import SETTINGS, Settings
from portfolio.core.sanitize import clean_text
from portfolio.data.models import Publication

ORCID_ID = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
DOI = re.compile(r"^10\.\d{4,9}/\S{1,200}$")

# ORCID work types shown on the site; preprints, datasets and "other" are skipped (they duplicate papers).
KIND_LABELS = {
    "journal-article": "Journal article",
    "conference-paper": "Conference paper",
    "book-chapter": "Book chapter",
}


class PublicationsUnavailable(RuntimeError):
    """ORCID could not be reached or returned something unusable."""


def _doi(summary: dict[str, Any], group: dict[str, Any]) -> str:
    for source in (group, summary):
        ids = (source.get("external-ids") or {}).get("external-id") or []
        for entry in ids:
            if not isinstance(entry, dict) or str(entry.get("external-id-type", "")).lower() != "doi":
                continue
            value = clean_text(entry.get("external-id-value"), 220).lower()
            if DOI.match(value):
                return value
    return ""


def _year(summary: dict[str, Any]) -> int | None:
    value = ((summary.get("publication-date") or {}).get("year") or {}).get("value")
    try:
        year = int(value)
    except (TypeError, ValueError):
        return None
    return year if 1900 <= year <= 2100 else None


def parse_works(payload: Any, max_items: int = SETTINGS.max_publications) -> list[Publication]:
    """Turn an ORCID ``/works`` response into publications, newest first.

    Keeps journal articles, conference papers and book chapters that have a valid DOI; skips anything malformed.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("group"), list):
        raise PublicationsUnavailable("unexpected ORCID response")
    publications: list[Publication] = []
    for group in payload["group"][:max_items]:
        summaries = group.get("work-summary") if isinstance(group, dict) else None
        if not summaries or not isinstance(summaries[0], dict):
            continue
        summary = summaries[0]
        kind = KIND_LABELS.get(summary.get("type", ""))
        title = clean_text(((summary.get("title") or {}).get("title") or {}).get("value"), 300)
        doi = _doi(summary, group)
        if not kind or not title or not doi:
            continue
        publications.append(
            Publication(
                year=_year(summary),
                title=title,
                venue=clean_text((summary.get("journal-title") or {}).get("value"), 200),
                kind=kind,
                doi=doi,
                url="https://doi.org/" + quote(doi, safe="/;:()._-"),
            )
        )
    publications.sort(key=lambda p: (-(p.year or 0), p.title.lower()))
    return publications


def fetch_publications(orcid_id: str, settings: Settings = SETTINGS) -> list[Publication]:
    """Download and parse the public works of ``orcid_id``.

    Raises:
        ValueError: if ``orcid_id`` is not a valid ORCID iD.
        PublicationsUnavailable: on network errors, timeouts, HTTP errors, oversized or invalid responses.
    """
    if not ORCID_ID.match(orcid_id):
        raise ValueError(f"not an ORCID iD: {orcid_id!r}")
    url = f"{settings.orcid_api_base}/{orcid_id}/works"
    try:
        response = requests.get(
            url,
            headers={"Accept": "application/json", "User-Agent": "portfolio-site"},
            timeout=settings.orcid_timeout_s,
        )
        response.raise_for_status()
        if len(response.content) > settings.orcid_max_bytes:
            raise PublicationsUnavailable("ORCID response too large")
        payload = response.json()
    except (requests.RequestException, ValueError) as error:
        raise PublicationsUnavailable(f"ORCID request failed: {type(error).__name__}") from error
    return parse_works(payload, settings.max_publications)
