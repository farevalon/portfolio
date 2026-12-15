# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Fernando Arévalo's personal portfolio website: a multipage Streamlit app deployed on Render (`render.yaml`). It makes
no LLM calls and needs no secrets.

## Commands

```bash
uv sync                                         # install (dev tools included)
uv run streamlit run main.py                    # run locally; add --client.showErrorDetails=full to see tracebacks
uv run python -m pytest                         # all tests (network is blocked by tests/conftest.py)
uv run python -m pytest tests/test_app.py::test_home_page_renders   # one test
uv run python -m pytest --cov --cov-report=term-missing
uv run ruff check --fix . && uv run ruff format .
uv run pre-commit run --all-files               # the same checks CI runs
uv run --with-requirements docs/requirements.txt mkdocs build --strict   # docs, as CI and Pages build them
```

## Architecture

- **Content is data.** Everything the site says lives in `src/portfolio/data/profile.toml`. `data/profile.py` turns
  it into frozen dataclasses (`data/models.py`) and is strict: unknown or missing keys raise `ProfileError`, and
  every URL must be https on a host in `ALLOWED_LINK_HOSTS` (`core/config.py`). Adding a link to a new site means
  adding its host there. Projects, research projects and skill groups carry an accent `color` (Streamlit's named
  colours, `ACCENT_COLORS` in `data/models.py`) and a `:material/…:` `icon`, both validated; `docs_url` is optional.
  TOML gotcha: bare keys after an `[[array]]` table belong to that table, so top-level lists
  live in `[credentials]`.
- **Navigation** is in `main.py` (`st.navigation`, top position); each page is a plain script in `app_pages/` and
  sets its own title. Pages contain layout only; logic is in `src/portfolio/`.
- **External data**: `data/orcid.py` and `data/openalex.py` fetch public works by ORCID iD, keep journal articles,
  conference papers and book chapters with a valid DOI, and clean every field (`core/sanitize.py`);
  `openalex.merge` combines them by DOI (ORCID wins, OpenAlex fills missing venue/year and adds DOIs). `data/scholar.py`
  reads only citations, h-index and i10-index from one Google Scholar profile page (robots.txt allows profile pages,
  not `cstart=` paging; never add paging or search). ResearchGate is never fetched (CAPTCHA). `ui/cached.py` caches
  each source separately (24 h, fixed key): ORCID/OpenAlex failures are not cached, and `publications()` raises
  `PublicationsUnavailable` only if both fail, otherwise returns the failed source names for a caption; Scholar
  failures are cached as `None` so a blocked Scholar is asked at most once a day.
- **CV PDF**: `export/cv_pdf.py` renders the same profile with ReportLab; all text goes through `xml.sax.saxutils
  .escape` because ReportLab parses markup.
- **Docs site**: MkDocs (`readthedocs` theme) in `docs/` + `mkdocs.yml`, published to GitHub Pages by
  `.github/workflows/pages.yml`; the API page is generated from docstrings by mkdocstrings (static, `paths: [src]`),
  the changelog page includes `CHANGELOG.md` via snippets. Doc dependencies are pinned only in
  `docs/requirements.txt` (not in `pyproject.toml`). Link to repo files with absolute GitHub URLs, since `--strict`
  fails on links outside `docs/`. The user guide and design page describe `profile.toml` fields and theme values:
  keep them in step with `data/models.py` and `.streamlit/config.toml`.
- **Security settings** are in `.streamlit/config.toml` (shared by local and Render); production-only flags
  (`--server.fileWatcherType none`) are in `render.yaml`'s start command. A custom domain must be added to
  `server.allowedHosts`.

## Conventions

- Design: light, colourful, compact and rounded (theme in `.streamlit/config.toml`, wide layout). Cards are built in
  `ui/components.py` and laid out with `st.grid` (equal heights via `height="stretch"`); colour comes from each
  item's accent, not CSS. Check new icon names against Streamlit's `material_icon_names.py`.
- Native Streamlit elements only: no `unsafe_allow_html`, no `st.html`, no external fonts (privacy: visitors'
  browsers should contact no third party).
- Never put a phone number or e-mail address on the site; `tests/test_profile.py` checks the profile for `@`.
- Third-party text (ORCID, OpenAlex) is shown only in dataframe cells, never interpolated into Markdown.
- Tests use `AppTest.from_file(<absolute path to main.py>)` and `at.switch_page("app_pages/<page>.py")`; use the
  `fake_sources` fixture, which serves the ORCID, OpenAlex and Scholar fixtures by URL (add a host to
  `fake_sources.failing` to make that source fail).
- `person.short_name` feeds the navigation title, footer and CV file name (`export/cv_pdf.cv_file_name`); no personal
  name is hard-coded outside `profile.toml` and tests.
- CI job names (`lint`, `test (ubuntu-latest)`, `test (windows-latest)`, `docs`) are the required checks in
  `.github/rulesets/main.json`; renaming a job or matrix entry blocks merging until the ruleset is updated.
- The pre-commit hook is installed (`uv run pre-commit install`); never bypass it with `--no-verify`.
- `setup_project.py` is the one-off bootstrap script (excluded from ruff); not part of the app.
- `.temp/` (gitignored) is a local copy of the first repository, deleted because its history contained `.env`. It is
  reference only: never edit it, import from it or push its history.
- `.claude/skills/developing-with-streamlit` is a symlink into `.venv`; run `uv sync` if it is missing. Use that
  skill for Streamlit work.
