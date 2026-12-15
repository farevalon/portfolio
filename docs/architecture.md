# Architecture

A multipage Streamlit app. Pages contain layout only; content, validation, external data and the PDF live in the
`portfolio` package under `src/`.

```mermaid
flowchart LR
    toml["data/profile.toml<br/>all content"] --> loader["data/profile.py<br/>load + validate"]
    loader --> models["data/models.py<br/>frozen dataclasses"]
    orcidapi[("ORCID public API")] --> orcid["data/orcid.py<br/>fetch + clean"]
    orcid --> cached["ui/cached.py<br/>st.cache_data"]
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
  data/                     profile.toml (all content), profile.py (loader + validation), models.py, orcid.py
  export/                   cv_pdf.py (CV as PDF with ReportLab)
  ui/                       components.py (cards, link rows), cached.py (cached ORCID + PDF)
tests/                      pytest + Streamlit AppTest, network blocked; fixtures/ holds an ORCID sample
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

`data/orcid.py` calls the public ORCID API from the server, never from the visitor's browser. It validates the
ORCID iD, caps the response size and time, keeps journal articles, conference papers and book chapters with a valid
DOI, and cleans every field with `core/sanitize.py`. `ui/cached.py` caches the result for 24 hours under a fixed key
(the iD comes from `profile.toml`, never from a visitor), and failures are not cached. When ORCID fails, the research
page shows a warning and the rest of the site works.

## CV PDF

`export/cv_pdf.py` renders the same profile with ReportLab. All text passes through `xml.sax.saxutils.escape`,
because ReportLab parses a small markup language. The file name comes from `person.short_name`.

## Security settings

`.streamlit/config.toml` is shared by local runs and Render: no tracebacks or developer menu for visitors, XSRF and
CORS protection, a WebSocket host allow-list, a 1 MB upload cap and no usage statistics. Production-only flags (no
file watcher) are in `render.yaml`'s start command.
