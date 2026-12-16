"""Data models for the profile and publications. Frozen, so cached values can't be changed by a page."""

from dataclasses import dataclass
from typing import Literal

# Accent colours Streamlit can render in badges, colored text and header dividers.
AccentColor = Literal["red", "orange", "yellow", "blue", "green", "violet", "gray", "primary"]
ACCENT_COLORS: frozenset[str] = frozenset({"red", "orange", "yellow", "blue", "green", "violet", "gray", "primary"})


@dataclass(frozen=True)
class Person:
    name: str  # full name with titles, e.g. on the home page and the CV
    short_name: str  # used for the navigation, the footer and the CV file name
    headline: str
    location: str
    orcid_id: str
    summary: str
    scholar_id: str = ""  # optional: the user= value of the Google Scholar profile URL, for citation figures


@dataclass(frozen=True)
class Link:
    label: str
    url: str
    icon: str


@dataclass(frozen=True)
class Highlight:
    label: str
    value: str
    icon: str


@dataclass(frozen=True)
class Project:
    name: str
    category: Literal["ai", "research"]
    status: str
    tagline: str  # one sentence for compact cards
    summary: str
    tags: tuple[str, ...]
    repo_url: str
    icon: str  # Material Symbols icon, e.g. ":material/gavel:"
    color: AccentColor
    docs_url: str = ""  # optional: not every project has a docs site


@dataclass(frozen=True)
class ResearchProject:
    name: str
    role: str
    period: str
    summary: str
    icon: str
    color: AccentColor
    url: str = ""  # optional: the project's or research group's website


@dataclass(frozen=True)
class Experience:
    role: str
    organization: str
    period: str
    bullets: tuple[str, ...]
    context: str = ""


@dataclass(frozen=True)
class Teaching:
    role: str
    organization: str
    period: str


@dataclass(frozen=True)
class Education:
    degree: str
    institution: str
    period: str


@dataclass(frozen=True)
class Training:
    name: str
    provider: str
    period: str
    bullets: tuple[str, ...]


@dataclass(frozen=True)
class SkillGroup:
    area: str
    items: tuple[str, ...]
    icon: str
    color: AccentColor


@dataclass(frozen=True)
class Language:
    name: str
    level: str


@dataclass(frozen=True)
class Profile:
    person: Person
    links: tuple[Link, ...]
    highlights: tuple[Highlight, ...]
    projects: tuple[Project, ...]
    research_projects: tuple[ResearchProject, ...]
    experience: tuple[Experience, ...]
    teaching: tuple[Teaching, ...]
    education: tuple[Education, ...]
    training: tuple[Training, ...]
    skills: tuple[SkillGroup, ...]
    certifications: tuple[str, ...]
    recognition: tuple[str, ...]
    languages: tuple[Language, ...]

    def projects_in(self, category: Literal["ai", "research"]) -> tuple[Project, ...]:
        """Return the projects of one category, in file order."""
        return tuple(p for p in self.projects if p.category == category)


@dataclass(frozen=True)
class Publication:
    year: int | None
    title: str
    venue: str
    kind: str
    doi: str
    url: str


@dataclass(frozen=True)
class ScholarMetrics:
    """Citation figures from a public Google Scholar profile (all years)."""

    citations: int
    h_index: int
    i10_index: int
