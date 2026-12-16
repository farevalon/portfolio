# Portfolio — Dr. Fernando Arévalo

[![CI](https://github.com/farevalon/portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/farevalon/portfolio/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue?logo=python&logoColor=white)](pyproject.toml)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Docs](https://github.com/farevalon/portfolio/actions/workflows/pages.yml/badge.svg)](https://farevalon.github.io/portfolio/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

My personal portfolio website, built with Streamlit and deployed on Render. It shows:

| Page | What |
|---|---|
| Home | Intro at the top with name, headline and buttons (get in touch, download CV), key figures, featured AI projects, research and skills at a glance |
| AI projects | [jura_bot_compact](https://github.com/farevalon/jura_bot_compact), [career_bot](https://github.com/farevalon/career_bot) and [interview_practice_app_claude](https://github.com/farevalon/interview_practice_app_claude) |
| Research | Research projects, research software ([aq_forecasting](https://github.com/multiRH/aq_forecasting), [mrh_services](https://github.com/multiRH/mrh_services)) and publications merged live from ORCID and OpenAlex, with Google Scholar citation figures, a per-year chart, type filter and title search |
| CV | Tabs for experience, education and teaching, and skills; **PDF download** generated from the same data |
| Privacy | What the site processes and which services it uses |

**Documentation:** [farevalon.github.io/portfolio](https://farevalon.github.io/portfolio/) explains how to copy
this portfolio, restyle it and deploy it, including a step-by-step [user guide](https://farevalon.github.io/portfolio/user-guide/)
and the [design system](https://farevalon.github.io/portfolio/design/).

## For non-developers (short version)

1. All text on the site lives in one file: [`src/portfolio/data/profile.toml`](src/portfolio/data/profile.toml).
   Edit it on GitHub (pencil icon) and commit.
2. Each project and skill group has an accent `color` (red, orange, yellow, blue, green, violet, gray or primary)
   and a Material `icon` such as `:material/gavel:` ([icon list](https://fonts.google.com/icons)); `docs_url` is
   optional. Links must start with `https://` and point to an allowed site (GitHub, LinkedIn, Google Scholar, ORCID, ResearchGate, DOI, the
   project docs). Otherwise the checks fail and nothing is deployed.
3. Render redeploys the site automatically a few minutes after the change reaches `main`.
4. The publication list updates itself once a day from [ORCID](https://orcid.org/0000-0001-8664-2626) and
   [OpenAlex](https://openalex.org), merged by DOI; add new papers on ORCID. Citation figures come from Google
   Scholar (`scholar_id` in `profile.toml`).
5. The CV PDF is regenerated from the same file, so site and PDF always match.

**Privacy and cost:** no tracking, no cookies beyond Streamlit's technically necessary XSRF cookie, no external
fonts. The site deliberately shows no phone number or e-mail address. Hosting on Render's free plan costs nothing;
the site makes no paid API calls.

## Quick start (developers)

```bash
uv sync                                  # Python 3.12, dependencies and dev tools
uv run streamlit run main.py             # http://localhost:8501
uv run streamlit run main.py --client.showErrorDetails=full   # show tracebacks in the browser while debugging
uv run python -m pytest                  # tests: no network needed
uv run pre-commit install                # run the checks on every commit
uv run pre-commit run --all-files        # the same checks CI runs
uv run --with-requirements docs/requirements.txt mkdocs serve   # docs at http://127.0.0.1:8000
```

## Pull requests

CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs four jobs: `lint` (all
hooks except pytest), `test (ubuntu-latest)`, `test (windows-latest)` and `docs` (`mkdocs build --strict`). The ruleset in
[`.github/rulesets/main.json`](.github/rulesets/main.json) makes `main` accept changes only through pull requests
with all four checks green (and blocks force pushes and deletion). It is active on this repository as
`protect-main`. In a fork, create it once (needs a public repository or GitHub Pro); running the command again
would add a second ruleset, so change an existing one under **Settings → Rules → Rulesets** instead:

```bash
gh api -X POST repos/farevalon/portfolio/rulesets --input .github/rulesets/main.json
```

## Deployment (Render)

1. On [render.com](https://render.com): **New → Blueprint**, connect GitHub and select this repository. Render reads
   [`render.yaml`](render.yaml) (free web service, `uv sync --frozen --no-dev`, health check `/_stcore/health`).
2. No environment variables or secrets are needed.
3. Every push to `main` redeploys. The free plan sleeps when idle; the first visit afterwards takes about a minute.
4. Custom domain: add it in Render, then to `server.allowedHosts` in [`.streamlit/config.toml`](.streamlit/config.toml).

## Security

- **No secrets, no user input stored.** The only input is a title search box (≤ 100 characters, filtered in memory).
- **Allow-listed links.** Every link in `profile.toml` must be https on an allowed host (`core/config.py`); the
  loader rejects anything else, and the tests run that check on every commit.
- **External data is data.** ORCID and OpenAlex results are validated (ORCID iD format, DOI pattern, size cap,
  timeout), cleaned and shown only in table cells; DOI links are always rebuilt as `https://doi.org/…`. From Google
  Scholar only three integers are read. Every source is called by the server, cached for 24 h with a fixed key, so
  visitors can't trigger calls for other ids. ResearchGate is linked but never read: it blocks automated requests.
- **No raw HTML.** Pages use native Streamlit elements only; the PDF escapes all text before ReportLab parses it.
- **Hardened Streamlit config.** Tracebacks hidden from visitors, developer menu hidden, XSRF and CORS protection on,
  WebSocket host allow-list, uploads capped at 1 MB, usage statistics off, no file watcher in production.

## Structure

```text
main.py                     entry point: page navigation and footer
app_pages/                  one script per page (home, projects, research, cv, privacy)
src/portfolio/
  core/                     config.py (settings, link allow-list), sanitize.py (text cleaning, URL checks)
  data/                     profile.toml (all content), profile.py (loader + validation), models.py, orcid.py,
                            openalex.py (works + merge by DOI), scholar.py (citation figures)
  export/                   cv_pdf.py (CV as PDF with ReportLab)
  ui/                       components.py (cards, link rows), cached.py (cached sources + PDF)
tests/                      pytest + Streamlit AppTest, network blocked; fixtures/ holds ORCID, OpenAlex and Scholar samples
docs/ + mkdocs.yml          documentation site (MkDocs, readthedocs theme), published on GitHub Pages
.streamlit/config.toml      security settings and theme
render.yaml                 Render blueprint
setup_project.py            one-off script that bootstrapped the repository
```

## License

Code: [MIT](LICENSE). The personal content in `profile.toml` (CV, texts) is mine; please don't reuse it as your own.
To build your own portfolio from this code, follow the [user guide](https://farevalon.github.io/portfolio/user-guide/).
