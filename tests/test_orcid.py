import pytest
import requests

from portfolio.core.config import Settings
from portfolio.data import orcid
from portfolio.data.orcid import PublicationsUnavailable, fetch_publications, parse_works
from tests.conftest import FakeResponse


def test_parse_works_keeps_peer_reviewed_works_with_doi_newest_first(orcid_payload):
    pubs = parse_works(orcid_payload)

    assert [p.year for p in pubs] == [2026, 2025, 2024]
    assert [p.kind for p in pubs] == ["Journal article", "Conference paper", "Book chapter"]
    assert pubs[0].url == "https://doi.org/10.1016/j.ejrh.2026.103728"
    assert pubs[1].doi == "10.1109/concapan.2025.1"  # DOI from the work summary, type matched case-insensitively
    assert pubs[1].title == "Low-cost IoT air quality monitoring"  # whitespace normalized
    assert pubs[2].venue == ""


def test_parse_works_skips_preprints_missing_and_invalid_dois(orcid_payload):
    titles = {p.title for p in parse_works(orcid_payload)}

    assert "A preprint that duplicates a paper" not in titles
    assert "An old record without a DOI" not in titles
    assert "A record with a bad DOI" not in titles


def test_parse_works_urls_are_always_doi_org(orcid_payload):
    assert all(p.url.startswith("https://doi.org/10.") for p in parse_works(orcid_payload))


def test_parse_works_respects_max_items(orcid_payload):
    assert len(parse_works(orcid_payload, max_items=1)) == 1


@pytest.mark.parametrize("payload", [None, [], {"group": "x"}, {"no": "group"}])
def test_parse_works_rejects_unexpected_shapes(payload):
    with pytest.raises(PublicationsUnavailable):
        parse_works(payload)


def test_fetch_publications_calls_public_api(fake_sources):
    pubs = fetch_publications("0000-0001-8664-2626")

    assert len(pubs) == 3
    assert fake_sources == ["https://pub.orcid.org/v3.0/0000-0001-8664-2626/works"]


@pytest.mark.parametrize("bad_id", ["", "0000-0001-8664", "../../etc/passwd", "0000-0001-8664-262Y"])
def test_fetch_publications_rejects_invalid_ids(bad_id):
    with pytest.raises(ValueError):
        fetch_publications(bad_id)


def test_fetch_publications_wraps_network_errors():
    # conftest makes every request raise ConnectionError
    with pytest.raises(PublicationsUnavailable):
        fetch_publications("0000-0001-8664-2626")


@pytest.mark.parametrize(
    "response",
    [FakeResponse(status=503, payload={}), FakeResponse(content=b"<html>not json</html>")],
)
def test_fetch_publications_wraps_http_and_parse_errors(monkeypatch, response):
    monkeypatch.setattr(requests, "get", lambda *a, **k: response)
    with pytest.raises(PublicationsUnavailable):
        fetch_publications("0000-0001-8664-2626")


def test_fetch_publications_refuses_oversized_responses(monkeypatch, orcid_payload):
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(orcid_payload))
    with pytest.raises(PublicationsUnavailable, match="too large"):
        fetch_publications("0000-0001-8664-2626", Settings(orcid_max_bytes=10))


def test_fetch_publications_sets_timeout(monkeypatch, orcid_payload):
    seen: dict = {}

    def get(url, **kwargs):
        seen.update(kwargs)
        return FakeResponse(orcid_payload)

    monkeypatch.setattr(requests, "get", get)
    orcid.fetch_publications("0000-0001-8664-2626")
    assert seen["timeout"] > 0
