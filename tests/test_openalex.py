import pytest
import requests

from portfolio.core.config import Settings
from portfolio.data.models import Publication
from portfolio.data.openalex import fetch_publications, merge, parse_works
from portfolio.data.orcid import PublicationsUnavailable
from tests.conftest import FakeResponse


def test_parse_works_keeps_peer_reviewed_works_with_doi(openalex_payload):
    pubs = parse_works(openalex_payload)

    assert [p.title for p in pubs] == [
        "A deep U-Net framework for flood hazard mapping",
        "Remote sensing of mangrove cover",
        "Low-cost IoT air quality monitoring",
    ]
    assert pubs[0].venue == "Journal of Hydrology: Regional Studies"
    assert pubs[1].venue == ""  # no source
    assert pubs[2].doi == "10.1109/concapan.2025.1"  # lower-cased, like ORCID DOIs
    assert all(p.url.startswith("https://doi.org/10.") for p in pubs)


@pytest.mark.parametrize("payload", [None, [], {"results": "x"}, {"no": "results"}])
def test_parse_works_rejects_unexpected_shapes(payload):
    with pytest.raises(PublicationsUnavailable):
        parse_works(payload)


def test_fetch_publications_filters_by_orcid(fake_sources):
    pubs = fetch_publications("0000-0001-8664-2626")

    assert len(pubs) == 3
    assert "filter=author.orcid%3A0000-0001-8664-2626" in fake_sources[0]


def test_fetch_publications_rejects_bad_ids():
    with pytest.raises(ValueError):
        fetch_publications("../../works")


@pytest.mark.parametrize(
    "response", [FakeResponse(status=503, payload={}), FakeResponse(content=b"<html>not json</html>")]
)
def test_fetch_publications_turns_failures_into_unavailable(monkeypatch, response):
    monkeypatch.setattr(requests, "get", lambda *a, **k: response)
    with pytest.raises(PublicationsUnavailable):
        fetch_publications("0000-0001-8664-2626")


def test_fetch_publications_refuses_oversized_responses(monkeypatch, openalex_payload):
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(openalex_payload))
    with pytest.raises(PublicationsUnavailable, match="too large"):
        fetch_publications("0000-0001-8664-2626", Settings(openalex_max_bytes=10))


def _pub(doi: str, year: int | None = 2024, venue: str = "", title: str = "T") -> Publication:
    return Publication(
        year=year, title=title, venue=venue, kind="Journal article", doi=doi, url="https://doi.org/" + doi
    )


def test_merge_keeps_primary_fills_gaps_and_adds_new_dois():
    primary = [_pub("10.1/a", title="From ORCID"), _pub("10.1/b", year=None, venue="ORCID venue")]
    secondary = [
        _pub("10.1/a", venue="OpenAlex venue", title="From OpenAlex"),
        _pub("10.1/b", year=2020),
        _pub("10.1/c"),
    ]

    merged = {p.doi: p for p in merge(primary, secondary)}

    assert merged["10.1/a"].title == "From ORCID"  # the primary entry wins
    assert merged["10.1/a"].venue == "OpenAlex venue"  # but a missing venue is filled in
    assert merged["10.1/b"].year == 2020 and merged["10.1/b"].venue == "ORCID venue"
    assert "10.1/c" in merged  # a DOI only the secondary source has is added


def test_merge_sorts_newest_first():
    merged = merge([_pub("10.1/a", year=2019)], [_pub("10.1/b", year=2025), _pub("10.1/c", year=None)])
    assert [p.year for p in merged] == [2025, 2019, None]
