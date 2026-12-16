"""Load and validate the portfolio content in ``profile.toml``."""

import re
import tomllib
from functools import lru_cache
from importlib import resources
from typing import Any

from portfolio.core.sanitize import is_allowed_url
from portfolio.data.models import (
    ACCENT_COLORS,
    Education,
    Experience,
    Highlight,
    Language,
    Link,
    Person,
    Profile,
    Project,
    ResearchProject,
    SkillGroup,
    Teaching,
    Training,
)
from portfolio.data.scholar import SCHOLAR_ID

PROFILE_FILE = "profile.toml"
MATERIAL_ICON = re.compile(r"^:material/[a-z0-9_]+:$")


class ProfileError(ValueError):
    """The profile file is missing a field, has an unknown field, or contains a link that is not allowed."""


def _build(cls: type, raw: Any, where: str) -> Any:
    if not isinstance(raw, dict):
        raise ProfileError(f"{where}: expected a table, got {type(raw).__name__}")
    values = {key: tuple(value) if isinstance(value, list) else value for key, value in raw.items()}
    try:
        return cls(**values)
    except TypeError as error:  # missing or unknown keys
        raise ProfileError(f"{where}: {error}") from error


def _build_list(cls: type, raw: dict[str, Any], key: str) -> tuple[Any, ...]:
    items = raw.get(key, [])
    if not isinstance(items, list):
        raise ProfileError(f"{key}: expected an array of tables")
    return tuple(_build(cls, item, f"{key}[{index}]") for index, item in enumerate(items))


def _string_list(table: dict[str, Any], key: str) -> tuple[str, ...]:
    items = table.get(key, [])
    if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
        raise ProfileError(f"credentials.{key}: expected an array of strings")
    return tuple(items)


def parse_profile(raw: dict[str, Any]) -> Profile:
    """Build a :class:`Profile` from parsed TOML and check every link against the allow-list.

    Raises:
        ProfileError: on a missing or unknown field, a bad category, colour or icon, or a link that is not allowed.
    """
    credentials = raw.get("credentials", {})
    if not isinstance(credentials, dict):
        raise ProfileError("credentials: expected a table")
    profile = Profile(
        person=_build(Person, raw.get("person"), "person"),
        links=_build_list(Link, raw, "links"),
        highlights=_build_list(Highlight, raw, "highlights"),
        projects=_build_list(Project, raw, "projects"),
        research_projects=_build_list(ResearchProject, raw, "research_projects"),
        experience=_build_list(Experience, raw, "experience"),
        teaching=_build_list(Teaching, raw, "teaching"),
        education=_build_list(Education, raw, "education"),
        training=_build_list(Training, raw, "training"),
        skills=_build_list(SkillGroup, raw, "skills"),
        certifications=_string_list(credentials, "certifications"),
        recognition=_string_list(credentials, "recognition"),
        languages=_build_list(Language, raw, "languages"),
    )
    if profile.person.scholar_id and not SCHOLAR_ID.match(profile.person.scholar_id):
        raise ProfileError("person.scholar_id: expected the 12-character user= value of the Scholar profile URL")
    urls = [link.url for link in profile.links]
    for project in profile.projects:
        if project.category not in ("ai", "research"):
            raise ProfileError(f"project {project.name!r}: category must be 'ai' or 'research'")
        urls += [project.repo_url, *([project.docs_url] if project.docs_url else [])]
    urls += [project.url for project in profile.research_projects if project.url]
    for item in (*profile.projects, *profile.research_projects, *profile.skills, *profile.highlights):
        name = getattr(item, "name", None) or getattr(item, "area", None) or getattr(item, "label", "")
        if hasattr(item, "color") and item.color not in ACCENT_COLORS:
            raise ProfileError(f"{name!r}: color must be one of {sorted(ACCENT_COLORS)}")
        if not MATERIAL_ICON.match(item.icon):
            raise ProfileError(f"{name!r}: icon must look like ':material/name:'")
    for url in urls:
        if not is_allowed_url(url):
            raise ProfileError(f"link not allowed (https and an allowed host required): {url}")
    return profile


@lru_cache(maxsize=1)
def load_profile() -> Profile:
    """Load the bundled ``profile.toml`` once per process."""
    text = resources.files("portfolio.data").joinpath(PROFILE_FILE).read_text(encoding="utf-8")
    return parse_profile(tomllib.loads(text))
