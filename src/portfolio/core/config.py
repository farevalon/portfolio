"""Settings in one place. The site needs no secrets: every value here is safe to commit."""

from dataclasses import dataclass

# Hosts the site may link to. load_profile() rejects any other link, so a typo or a pasted tracking URL fails the
# tests instead of going live.
ALLOWED_LINK_HOSTS = frozenset(
    {
        "github.com",
        "farevalon.github.io",
        "multirh.github.io",
        "www.linkedin.com",
        "linkedin.com",
        "scholar.google.com",
        "orcid.org",
        "doi.org",
        "www.researchgate.net",
    }
)


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the external calls the app makes."""

    orcid_api_base: str = "https://pub.orcid.org/v3.0"
    orcid_timeout_s: float = 8.0
    orcid_max_bytes: int = 5_000_000  # refuse oversized responses instead of parsing them
    openalex_api_base: str = "https://api.openalex.org"
    openalex_timeout_s: float = 8.0
    openalex_max_bytes: int = 5_000_000
    scholar_base: str = "https://scholar.google.com"
    scholar_timeout_s: float = 8.0
    scholar_max_bytes: int = 2_000_000
    # Sent to every source, so their operators can see who is calling.
    user_agent: str = "portfolio-site (+https://github.com/farevalon/portfolio)"
    max_publications: int = 300
    publications_cache_ttl_s: int = 24 * 60 * 60  # every source is refreshed once a day per server process


SETTINGS = Settings()
