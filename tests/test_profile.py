import copy
import tomllib
from importlib import resources

import pytest

from portfolio.data.profile import ProfileError, load_profile, parse_profile


@pytest.fixture
def raw_profile() -> dict:
    text = resources.files("portfolio.data").joinpath("profile.toml").read_text(encoding="utf-8")
    return tomllib.loads(text)


def test_bundled_profile_loads_and_is_complete():
    profile = load_profile()

    assert profile.person.name
    assert len(profile.projects_in("ai")) == 3
    assert len(profile.projects_in("research")) == 2
    assert profile.experience and profile.education and profile.skills
    assert profile.certifications and profile.recognition and profile.languages


def test_bundled_profile_contains_no_phone_or_email():
    text = resources.files("portfolio.data").joinpath("profile.toml").read_text(encoding="utf-8")

    assert "@" not in text
    assert "015253804899" not in text.replace(" ", "")


def test_unknown_field_is_rejected(raw_profile):
    raw = copy.deepcopy(raw_profile)
    raw["skills"][0]["typo"] = "x"
    with pytest.raises(ProfileError, match=r"skills\[0\]"):
        parse_profile(raw)


def test_missing_field_is_rejected(raw_profile):
    raw = copy.deepcopy(raw_profile)
    del raw["person"]["name"]
    with pytest.raises(ProfileError, match="person"):
        parse_profile(raw)


@pytest.mark.parametrize(
    "url",
    [
        "http://github.com/farevalon",  # not https
        "https://evil.example.com/",  # host not allowed
        "javascript:alert(1)",
        "https://user:pass@github.com/",  # credentials
    ],
)
def test_disallowed_links_are_rejected(raw_profile, url):
    raw = copy.deepcopy(raw_profile)
    raw["projects"][0]["repo_url"] = url
    with pytest.raises(ProfileError, match="link not allowed"):
        parse_profile(raw)


@pytest.mark.parametrize("scholar_id", ["abc", "s_1IWIMAAAAJ&cstart=100", "https://scholar.google.com/x"])
def test_bad_scholar_id_is_rejected(raw_profile, scholar_id):
    raw = copy.deepcopy(raw_profile)
    raw["person"]["scholar_id"] = scholar_id
    with pytest.raises(ProfileError, match="scholar_id"):
        parse_profile(raw)


def test_scholar_id_is_optional(raw_profile):
    raw = copy.deepcopy(raw_profile)
    del raw["person"]["scholar_id"]
    assert parse_profile(raw).person.scholar_id == ""


def test_research_project_website_is_checked(raw_profile):
    raw = copy.deepcopy(raw_profile)
    raw["research_projects"][0]["url"] = "https://evil.example.com/"
    with pytest.raises(ProfileError, match="link not allowed"):
        parse_profile(raw)


def test_research_project_url_is_optional():
    urls = [p.url for p in load_profile().research_projects]
    assert "" in urls  # a project without a website
    assert "https://multirh.github.io/MR-HUB/" in urls


def test_bad_category_is_rejected(raw_profile):
    raw = copy.deepcopy(raw_profile)
    raw["projects"][0]["category"] = "hobby"
    with pytest.raises(ProfileError, match="category"):
        parse_profile(raw)


@pytest.mark.parametrize("bad", [{"person": "x"}, {"links": "x"}, {"credentials": []}])
def test_wrong_shapes_are_rejected(raw_profile, bad):
    raw = copy.deepcopy(raw_profile) | bad
    with pytest.raises(ProfileError):
        parse_profile(raw)


def test_credentials_must_be_strings(raw_profile):
    raw = copy.deepcopy(raw_profile)
    raw["credentials"]["certifications"] = [1, 2]
    with pytest.raises(ProfileError, match="certifications"):
        parse_profile(raw)


def test_docs_url_is_optional(raw_profile):
    profile = load_profile()
    interview = next(p for p in profile.projects if p.name == "Interview Practice App")
    assert interview.docs_url == ""


@pytest.mark.parametrize(
    ("section", "field", "value", "message"),
    [
        ("projects", "color", "pink", "color"),
        ("skills", "color", "", "color"),
        ("projects", "icon", "gavel", "icon"),
        ("highlights", "icon", ":material/../x:", "icon"),
        ("research_projects", "color", "neon", "color"),
    ],
)
def test_bad_colors_and_icons_are_rejected(raw_profile, section, field, value, message):
    raw = copy.deepcopy(raw_profile)
    raw[section][0][field] = value
    with pytest.raises(ProfileError, match=message):
        parse_profile(raw)


def test_optional_docs_url_is_still_checked_when_set(raw_profile):
    raw = copy.deepcopy(raw_profile)
    raw["projects"][0]["docs_url"] = "https://evil.example.com/"
    with pytest.raises(ProfileError, match="link not allowed"):
        parse_profile(raw)
