"""Shared fixtures: no test may reach the network, and Streamlit caches start empty."""

import json
from pathlib import Path

import pytest
import requests
import streamlit as st

FIXTURES = Path(__file__).parent / "fixtures"


class FakeResponse:
    def __init__(self, payload: object = None, status: int = 200, content: bytes | None = None) -> None:
        self._payload = payload
        self.status_code = status
        self.content = content if content is not None else json.dumps(payload).encode()

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self) -> object:
        return json.loads(self.content)

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")


@pytest.fixture(autouse=True)
def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise requests.ConnectionError("network disabled in tests")

    monkeypatch.setattr(requests, "get", refuse)
    st.cache_data.clear()


@pytest.fixture
def orcid_payload() -> dict:
    return json.loads((FIXTURES / "orcid_works.json").read_text(encoding="utf-8"))


@pytest.fixture
def openalex_payload() -> dict:
    return json.loads((FIXTURES / "openalex_works.json").read_text(encoding="utf-8"))


@pytest.fixture
def scholar_page() -> str:
    return (FIXTURES / "scholar_profile.html").read_text(encoding="utf-8")


@pytest.fixture
def fake_sources(monkeypatch: pytest.MonkeyPatch, orcid_payload: dict, openalex_payload: dict, scholar_page: str):
    """Serve the fixtures for ORCID, OpenAlex and Google Scholar by URL; returns the list of requested URLs.

    Put a source's host in ``fake_sources.failing`` to make its calls fail.
    """

    class Calls(list):
        failing: set[str]

    calls = Calls()
    calls.failing = set()

    def get(url: str, **kwargs: object) -> FakeResponse:
        calls.append(url)
        host = url.split("/")[2]
        if host in calls.failing:
            raise requests.ConnectionError(f"{host} is down in this test")
        if host == "pub.orcid.org":
            return FakeResponse(orcid_payload)
        if host == "api.openalex.org":
            return FakeResponse(openalex_payload)
        if host == "scholar.google.com":
            return FakeResponse(content=scholar_page.encode())
        raise AssertionError(f"unexpected request: {url}")

    monkeypatch.setattr(requests, "get", get)
    return calls
