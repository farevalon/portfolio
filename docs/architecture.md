# Architecture

A multipage Streamlit app. Pages contain layout only; content, validation, external data and the PDF live in the
`portfolio` package under `src/`.

```mermaid
flowchart LR
    toml["data/profile.toml<br/>all content"] --> loader["data/profile.py<br/>load + validate"]
    loader --> models["data/models.py<br/>frozen dataclasses"]
    orcidapi[("ORCID public API")] --> orcid["data/orcid.py<br/>fetch + clean"]
    oaapi[("OpenAlex API")] --> openalex["data/openalex.py<br/>fetch + clean + merge"]
    gs[("Google Scholar profile")] --> scholar["data/scholar.py<br/>citation figures"]
    orcid --> cached["ui/cached.py<br/>st.cache_data"]
    openalex --> cached
    scholar --> cached
    models --> pdf["export/cv_pdf.py<br/>ReportLab"]
    pdf --> cached
    models --> pages
    cached --> pages["app_pages/*.py<br/>home, projects, research, cv, privacy"]
    components["ui/components.py<br/>cards, grids, buttons"] --> pages
    main["main.py<br/>navigation, footer"] --> pages
    config[".streamlit/config.toml<br/>theme, security"] -.-> main
```

## Layout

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
docs/ + mkdocs.yml          this documentation (GitHub Pages)
.streamlit/config.toml      security settings and theme
render.yaml                 Render blueprint
```

## Content is data

`data/profile.py` parses `profile.toml` into frozen dataclasses and is strict: a missing or unknown key raises
`ProfileError`, and so does a bad category, colour or icon. Every URL must be https, without credentials, on a host
in `ALLOWED_LINK_HOSTS` (`core/config.py`). `load_profile()` caches the result once per process.

TOML detail: bare keys after an `[[array]]` table belong to that table, which is why the top-level lists
(certifications, recognition) live in a `[credentials]` table.

## External data

Every source is called by the server, never from the visitor's browser, and cached for 24 hours under a fixed key
(the ids come from `profile.toml`, never from a visitor).

| Source | Module | What it contributes |
|---|---|---|
| ORCID public API | `data/orcid.py` | The publication list: journal articles, conference papers and book chapters with a valid DOI |
| OpenAlex | `data/openalex.py` | Works ORCID is missing and venues ORCID lacks; `merge()` combines both by DOI, ORCID entries win |
| Google Scholar | `data/scholar.py` | Citations, h-index and i10-index, read from one profile page |
| ResearchGate | none | Only a link: it answers automated requests with a CAPTCHA |

Both publication sources validate the ORCID iD, cap the response size and time, and clean every field with
`core/sanitize.py`. Each source fails on its own: when ORCID or OpenAlex is down, the page shows the other one's
works and a note; when both are down, it shows a warning and the rest of the site works. Failures of these two are
not cached, so the next visit tries again.

Google Scholar has no API. Its robots.txt allows profile pages (`/citations?user=…`) but not paging (`cstart=`), so
the server reads only the first page, once a day, and takes only the three numbers in the citation box. Scholar entries
carry no DOIs, so they are not merged into the list. A Scholar failure (it answers bots with HTTP 429) is cached like a
result, so a blocked Scholar is asked at most once a day.

## CV PDF

`export/cv_pdf.py` renders the same profile with ReportLab. All text passes through `xml.sax.saxutils.escape`,
because ReportLab parses a small markup language. The file name comes from `person.short_name`.

## Security settings

`.streamlit/config.toml` is shared by local runs and Render: no tracebacks or developer menu for visitors, XSRF and
CORS protection, a WebSocket host allow-list, a 1 MB upload cap and no usage statistics. Production-only flags (no
file watcher) are in `render.yaml`'s start command.
