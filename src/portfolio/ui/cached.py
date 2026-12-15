"""Cached wrappers around the slow or external parts, shared by all visitors of one server process.

The cache keys are fixed (the ORCID iD comes from profile.toml, never from a visitor), so visitors can't make the
server call ORCID for arbitrary iDs or fill the cache.
"""

import streamlit as st

from portfolio.core.config import SETTINGS
from portfolio.data import orcid
from portfolio.data.models import Publication
from portfolio.data.profile import load_profile
from portfolio.export.cv_pdf import build_cv_pdf


@st.cache_data(ttl=SETTINGS.publications_cache_ttl_s, max_entries=1, show_spinner="Loading publications from ORCID…")
def publications() -> list[Publication]:
    """Publications of the profile's ORCID iD (raises orcid.PublicationsUnavailable; failures are not cached)."""
    return orcid.fetch_publications(load_profile().person.orcid_id)


@st.cache_data(max_entries=1, show_spinner=False)
def cv_pdf() -> bytes:
    """The CV as PDF, built once per process."""
    return build_cv_pdf(load_profile())
