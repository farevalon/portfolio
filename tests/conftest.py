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
def fake_orcid(monkeypatch: pytest.MonkeyPatch, orcid_payload: dict) -> list[str]:
    """Serve the fixture for ORCID calls; returns the list of requested URLs."""
    calls: list[str] = []

    def get(url: str, **kwargs: object) -> FakeResponse:
        calls.append(url)
        return FakeResponse(orcid_payload)

    monkeypatch.setattr(requests, "get", get)
    return calls
