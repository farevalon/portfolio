"""End-to-end tests of every page through Streamlit's AppTest (in-process, no browser, no network)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

MAIN = str(Path(__file__).resolve().parent.parent / "main.py")
PAGES = [
    "app_pages/home.py",
    "app_pages/projects.py",
    "app_pages/research.py",
    "app_pages/cv.py",
    "app_pages/privacy.py",
]


def run_page(page: str | None = None) -> AppTest:
    at = AppTest.from_file(MAIN, default_timeout=30).run()
    if page:
        at.switch_page(page).run()
    return at


def test_home_page_renders():
    at = run_page()

    assert not at.exception
    assert at.title[0].value == "Dr. Fernando Arévalo"
    assert {m.label for m in at.metric} >= {"International publications"}
    assert {b.value for b in at.link_button} >= {"Get in touch", "GitHub", "Google Scholar", "ORCID"}
    urls = {b.proto.url for b in at.link_button}
    assert any("linkedin.com" in url for url in urls)
    # Featured AI projects, including the interview app, with the CV one click away
    assert "https://github.com/farevalon/interview_practice_app_claude" in urls
    assert at.get("download_button")


@pytest.mark.parametrize("page", PAGES[1:])
def test_every_page_renders_without_network(page):
    at = run_page(page)

    assert not at.exception


def test_projects_page_lists_ai_repositories():
    at = run_page("app_pages/projects.py")

    urls = {b.proto.url for b in at.link_button}
    assert "https://github.com/farevalon/jura_bot_compact" in urls
    assert "https://github.com/farevalon/career_bot" in urls
    assert "https://github.com/farevalon/interview_practice_app_claude" in urls


def test_research_page_falls_back_when_orcid_is_down():
    at = run_page("app_pages/research.py")

    assert not at.exception
    assert at.warning and "ORCID" in at.warning[0].value
    urls = {b.proto.url for b in at.link_button}
    assert "https://github.com/multiRH/aq_forecasting" in urls
    assert "https://github.com/multiRH/mrh_services" in urls
    assert "https://multirh.github.io/MR-HUB/" in urls  # research group website on the project card


def test_research_page_lists_and_filters_publications(fake_sources):
    at = run_page("app_pages/research.py")

    assert not at.exception
    assert len(at.dataframe[0].value) == 4  # 3 from ORCID plus 1 that only OpenAlex has, merged by DOI
    assert any("166" in m.value and "h-index **8**" in m.value for m in at.markdown)  # Google Scholar figures

    at.text_input(key="pub_query").set_value("flood").run()
    assert len(at.dataframe[0].value) == 1

    at.text_input(key="pub_query").set_value("").run()
    at.pills(key="pub_kinds").set_value(["Book chapter"]).run()
    assert len(at.dataframe[0].value) == 1

    at.text_input(key="pub_query").set_value("no such title").run()
    assert not at.dataframe
    hosts = [url.split("/")[2] for url in fake_sources]
    assert sorted(hosts) == ["api.openalex.org", "pub.orcid.org", "scholar.google.com"]  # one call each, then cached


@pytest.mark.parametrize(("down", "still_there"), [("api.openalex.org", 3), ("pub.orcid.org", 3)])
def test_research_page_survives_one_source_failing(fake_sources, down, still_there):
    fake_sources.failing.add(down)
    at = run_page("app_pages/research.py")

    assert not at.exception
    assert len(at.dataframe[0].value) == still_there
    assert any("could not be reached" in c.value for c in at.caption)


def test_research_page_without_scholar_figures(fake_sources):
    fake_sources.failing.add("scholar.google.com")
    at = run_page("app_pages/research.py")

    assert not at.exception
    assert at.dataframe  # the list does not depend on Scholar
    assert not any("h-index" in m.value for m in at.markdown)


def test_publication_titles_render_as_data_not_links(fake_sources):
    at = run_page("app_pages/research.py")

    titles = list(at.dataframe[0].value["Title"])
    assert any("javascript:alert(1)" in t for t in titles)  # shown verbatim in a table cell, never as a link
    assert all(url.startswith("https://doi.org/") for url in at.dataframe[0].value["DOI"])


def test_cv_page_offers_pdf_download_and_tabs():
    at = run_page("app_pages/cv.py")

    assert not at.exception
    assert at.get("download_button")
    assert len(at.tabs) == 3
