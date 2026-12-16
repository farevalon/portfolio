# Changelog

All notable changes to this project are documented here, one section per pull request.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Publications from ORCID, OpenAlex and Google Scholar ([#4](https://github.com/farevalon/portfolio/pull/4), not merged yet)

#### Added

- OpenAlex as a second publication source (`data/openalex.py`), merged with ORCID by DOI: it adds works ORCID is
  missing and fills in missing venues (live: 41 publications instead of 38).
- Google Scholar citation figures (citations, h-index, i10-index) on the research page, read from one public profile
  page (`data/scholar.py`, new optional `person.scholar_id`). Scholar entries have no DOIs and are not merged.
- ResearchGate profile link (`www.researchgate.net` added to the link allow-list). ResearchGate is not read: it
  blocks automated requests with a CAPTCHA.

#### Changed

- Each source is cached and fails on its own; the research page names a source that could not be reached. The
  privacy page lists OpenAlex and Google Scholar.

**LLM usage:** 0 calls, 0 tokens, $0.00 (source: the app makes no LLM calls). Coding-assistant tokens (Claude Code)
are not included.

### Research group website on the research page ([#3](https://github.com/farevalon/portfolio/pull/3), merged 2026-12-15)

#### Added

- Research projects take an optional `url`, checked against the link allow-list like every other link, and their
  card shows a **Website** button. The El Salvador environmental-monitoring project links to the
  [Multi-Research-Hub (MR-HUB)](https://multirh.github.io/MR-HUB/) research group.

#### Changed

- The ruleset file is named `protect-main`, like the ruleset active on GitHub, and the README and docs say the
  `gh api` command is a one-time step for forks (running it again adds a second ruleset).

**LLM usage:** 0 calls, 0 tokens, $0.00 (source: the app makes no LLM calls). Coding-assistant tokens (Claude Code)
are not included.

### Documentation site on GitHub Pages ([#2](https://github.com/farevalon/portfolio/pull/2), merged 2026-12-15)

#### Added

- MkDocs site with the `readthedocs` theme (`docs/`, `mkdocs.yml`): overview, a user guide for non-coders on copying,
  restyling and deploying the portfolio, the design system (theme tokens, colours, layout, components), setup,
  architecture with a diagram, development and an API reference generated from docstrings.
- `.github/workflows/pages.yml` publishes it to <https://farevalon.github.io/portfolio/>; a `docs` CI job runs the
  same `mkdocs build --strict` and is a required check in `.github/rulesets/main.json`.

#### Changed

- Publication titles wrap onto up to three lines instead of being cut off, which makes the table readable on phones.
  The design page has a new "On phones" section.
- The navigation title, footer and CV file name come from a new `person.short_name` field in `profile.toml`, so a copy
  of the site needs no code changes for the name.

**LLM usage:** 0 calls, 0 tokens, $0.00 (source: the app makes no LLM calls). Coding-assistant tokens (Claude Code)
are not included.

### Portfolio website with Streamlit and Render deployment ([#1](https://github.com/farevalon/portfolio/pull/1), merged 2026-12-15)

#### Added

- Streamlit site with five pages: home (intro with name, headline and buttons, key figures, featured projects, research and
  skills at a glance), AI projects (jura_bot_compact, career_bot, interview_practice_app_claude), research (projects, research software, live ORCID
  publications with chart, type filter and title search), CV (with PDF download via ReportLab) and privacy.
- All content in `src/portfolio/data/profile.toml`, validated on load (strict fields, https links on allow-listed
  hosts only). No phone number or e-mail address on the site.
- Security: hardened `.streamlit/config.toml` (no tracebacks for visitors, viewer toolbar, XSRF/CORS, WebSocket host
  allow-list, 1 MB upload cap, no telemetry), validated and size-capped ORCID responses, no raw HTML.
- Light, colourful, compact and rounded design: wide layout, smaller type scale, soft teal-tinted surfaces, large
  corner radii, pill buttons; one accent colour and icon per project and skill group, coloured section dividers,
  CV in tabs. Contrast checked (WCAG AA).
- `render.yaml` blueprint for a free Render web service with health check.
- Tests (pytest + Streamlit AppTest, network blocked): 64 tests, 99% coverage of non-UI code.
- Ruff, pre-commit (hygiene, uv-lock, ruff, pytest) and GitHub Actions CI (lint; tests on Ubuntu and Windows).
- Branch ruleset for `main` (`.github/rulesets/main.json`): pull requests only, with `lint`,
  `test (ubuntu-latest)` and `test (windows-latest)` required; not yet applied (private repos need GitHub Pro).
- `README.md`, `CLAUDE.md`, `LICENSE` (MIT), PR template.

#### Changed

- Dependencies trimmed to what the site uses (streamlit, requests, reportlab); pandas, matplotlib, plotly, pypdf,
  python-docx and dotenv removed.

#### Fixed

- `setup_project.py` adds `.env` and other secret files to `.gitignore` before its first `git add .`.

#### Removed

- `.env` from version control. The first repository had it committed by the bootstrap script and was deleted; this
  repository was started again with fresh history and `.env` gitignored.

**LLM usage:** 0 calls, 0 tokens, $0.00 (source: the app makes no LLM calls). Coding-assistant tokens (Claude Code)
are not included.
