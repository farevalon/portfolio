import pytest
import requests

from portfolio.core.config import Settings
from portfolio.data.scholar import ScholarUnavailable, fetch_metrics, parse_metrics
from tests.conftest import FakeResponse


def test_parse_metrics_reads_the_all_years_column(scholar_page):
    metrics = parse_metrics(scholar_page)

    assert (metrics.citations, metrics.h_index, metrics.i10_index) == (166, 8, 5)


@pytest.mark.parametrize("page", [None, "", "<html>Please show you're not a robot</html>"])
def test_parse_metrics_rejects_pages_without_the_citation_box(page):
    with pytest.raises(ScholarUnavailable):
        parse_metrics(page)


def test_fetch_metrics_reads_one_profile_page(fake_sources):
    metrics = fetch_metrics("s_1IWIMAAAAJ")

    assert metrics.citations == 166
    assert fake_sources == ["https://scholar.google.com/citations?user=s_1IWIMAAAAJ&hl=en"]  # no paging


@pytest.mark.parametrize("bad_id", ["", "short", "s_1IWIMAAAAJ&cstart=100", "../../../etc"])
def test_fetch_metrics_rejects_bad_ids(bad_id):
    with pytest.raises(ValueError):
        fetch_metrics(bad_id)


@pytest.mark.parametrize(
    "response", [FakeResponse(status=429, payload={}), FakeResponse(content=b"<html>captcha</html>")]
)
def test_fetch_metrics_turns_blocks_into_unavailable(monkeypatch, response):
    monkeypatch.setattr(requests, "get", lambda *a, **k: response)
    with pytest.raises(ScholarUnavailable):
        fetch_metrics("s_1IWIMAAAAJ")


def test_fetch_metrics_refuses_oversized_pages(monkeypatch, scholar_page):
    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(content=scholar_page.encode()))
    with pytest.raises(ScholarUnavailable, match="too large"):
        fetch_metrics("s_1IWIMAAAAJ", Settings(scholar_max_bytes=10))
