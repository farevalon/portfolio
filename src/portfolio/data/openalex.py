"""Publications from OpenAlex, the free and open index of scholarly works (no key needed).

OpenAlex adds works that are missing from ORCID and fills in venues ORCID lacks. Like ORCID, it is called by the
server, and everything taken from the response is validated and cleaned: it is third-party data.
"""

from typing import Any
from urllib.parse import quote, urlencode

import requests

from portfolio.core.config import SETTINGS, Settings
from portfolio.core.sanitize import clean_text
from portfolio.data.models import Publication
from portfolio.data.orcid import DOI, ORCID_ID, PublicationsUnavailable

# OpenAlex work types shown on the site, with the same labels as the ORCID types; preprints and the rest are skipped.
KIND_LABELS = {
    "article": "Journal article",
    "conference-paper": "Conference paper",
    "book-chapter": "Book chapter",
}
FIELDS = "doi,title,type,publication_year,primary_location"


def _source_name(work: dict[str, Any]) -> str:
    location = work.get("primary_location")
    source = location.get("source") if isinstance(location, dict) else None
    return clean_text(source.get("display_name"), 200) if isinstance(source, dict) else ""


def _year(value: Any) -> int | None:
    return value if isinstance(value, int) and 1900 <= value <= 2100 else None


def parse_works(payload: Any, max_items: int = SETTINGS.max_publications) -> list[Publication]:
    """Turn an OpenAlex ``/works`` response into publications, newest first.

    Keeps journal articles, conference papers and book chapters with a valid DOI, like the ORCID parser.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        raise PublicationsUnavailable("unexpected OpenAlex response")
    publications: list[Publication] = []
    for work in payload["results"][:max_items]:
        if not isinstance(work, dict):
            continue
        kind = KIND_LABELS.get(work.get("type", "") if isinstance(work.get("type"), str) else "")
        title = clean_text(work.get("title"), 300)
        raw_doi = work.get("doi") if isinstance(work.get("doi"), str) else ""
        doi = clean_text(raw_doi.removeprefix("https://doi.org/"), 220).lower()
        if not kind or not title or not DOI.match(doi):
            continue
        publications.append(
            Publication(
                year=_year(work.get("publication_year")),
                title=title,
                venue=_source_name(work),
                kind=kind,
                doi=doi,
                url="https://doi.org/" + quote(doi, safe="/;:()._-"),
            )
        )
    publications.sort(key=lambda p: (-(p.year or 0), p.title.lower()))
    return publications


def fetch_publications(orcid_id: str, settings: Settings = SETTINGS) -> list[Publication]:
    """Download and parse the works OpenAlex links to ``orcid_id``.

    Raises:
        ValueError: if ``orcid_id`` is not a valid ORCID iD.
        PublicationsUnavailable: on network errors, timeouts, HTTP errors, oversized or invalid responses.
    """
    if not ORCID_ID.match(orcid_id):
        raise ValueError(f"not an ORCID iD: {orcid_id!r}")
    query = urlencode({"filter": f"author.orcid:{orcid_id}", "per-page": 200, "select": FIELDS})
    try:
        response = requests.get(
            f"{settings.openalex_api_base}/works?{query}",
            headers={"Accept": "application/json", "User-Agent": settings.user_agent},
            timeout=settings.openalex_timeout_s,
        )
        response.raise_for_status()
        if len(response.content) > settings.openalex_max_bytes:
            raise PublicationsUnavailable("OpenAlex response too large")
        payload = response.json()
    except (requests.RequestException, ValueError) as error:
        raise PublicationsUnavailable(f"OpenAlex request failed: {type(error).__name__}") from error
    return parse_works(payload, settings.max_publications)


def merge(primary: list[Publication], secondary: list[Publication]) -> list[Publication]:
    """Combine two publication lists by DOI, newest first.

    Entries from ``primary`` win; ``secondary`` fills in a missing venue or year and adds DOIs ``primary`` lacks.
    """
    by_doi = {p.doi: p for p in primary}
    for extra in secondary:
        known = by_doi.get(extra.doi)
        if known is None:
            by_doi[extra.doi] = extra
        elif not known.venue or known.year is None:
            by_doi[extra.doi] = Publication(
                year=known.year if known.year is not None else extra.year,
                title=known.title,
                venue=known.venue or extra.venue,
                kind=known.kind,
                doi=known.doi,
                url=known.url,
            )
    return sorted(by_doi.values(), key=lambda p: (-(p.year or 0), p.title.lower()))
