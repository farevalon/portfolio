"""Cached wrappers around the slow or external parts, shared by all visitors of one server process.

The cache keys are fixed (the ORCID iD and Scholar id come from profile.toml, never from a visitor), so visitors can't
make the server call a source for arbitrary ids or fill the cache. Each source is cached and fails on its own.
"""

import streamlit as st

from portfolio.core.config import SETTINGS
from portfolio.data import openalex, orcid, scholar
from portfolio.data.models import Publication, ScholarMetrics
from portfolio.data.orcid import PublicationsUnavailable
from portfolio.data.profile import load_profile
from portfolio.export.cv_pdf import build_cv_pdf

TTL = SETTINGS.publications_cache_ttl_s


@st.cache_data(ttl=TTL, max_entries=1, show_spinner="Loading publications from ORCID…")
def orcid_publications() -> list[Publication]:
    """Works of the profile's ORCID iD (raises PublicationsUnavailable; failures are not cached)."""
    return orcid.fetch_publications(load_profile().person.orcid_id)


@st.cache_data(ttl=TTL, max_entries=1, show_spinner="Loading publications from OpenAlex…")
def openalex_publications() -> list[Publication]:
    """Works OpenAlex links to the profile's ORCID iD (raises PublicationsUnavailable; failures are not cached)."""
    return openalex.fetch_publications(load_profile().person.orcid_id)


def publications() -> tuple[list[Publication], tuple[str, ...]]:
    """ORCID and OpenAlex merged by DOI, plus the names of the sources that failed.

    Raises:
        PublicationsUnavailable: only if every source failed.
    """
    lists: dict[str, list[Publication]] = {}
    for name, load in (("ORCID", orcid_publications), ("OpenAlex", openalex_publications)):
        try:
            lists[name] = load()
        except PublicationsUnavailable:
            continue
    if not lists:
        raise PublicationsUnavailable("no publication source could be reached")
    merged = openalex.merge(lists.get("ORCID", []), lists.get("OpenAlex", []))
    failed = tuple(name for name in ("ORCID", "OpenAlex") if name not in lists)
    return merged, failed


@st.cache_data(ttl=TTL, max_entries=1, show_spinner=False)
def scholar_metrics() -> ScholarMetrics | None:
    """Citation figures from Google Scholar, or None without a profile id or when Scholar can't be read.

    A failure is cached like a result, so a blocked Scholar is asked at most once a day, not on every visit.
    """
    scholar_id = load_profile().person.scholar_id
    if not scholar_id:
        return None
    try:
        return scholar.fetch_metrics(scholar_id)
    except scholar.ScholarUnavailable:
        return None


@st.cache_data(max_entries=1, show_spinner=False)
def cv_pdf() -> bytes:
    """The CV as PDF, built once per process."""
    return build_cv_pdf(load_profile())
