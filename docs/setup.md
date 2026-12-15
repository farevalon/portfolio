# Setup and usage

## Requirements

- Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/)
- No API keys or environment variables

## Install and run

```bash
git clone https://github.com/<your-user>/portfolio.git
cd portfolio
uv sync                                  # Python 3.12, dependencies and dev tools
uv run streamlit run main.py             # http://localhost:8501
uv run streamlit run main.py --client.showErrorDetails=full   # show tracebacks while debugging
```

Visitors never see tracebacks: `.streamlit/config.toml` sets `showErrorDetails = "none"`, and the full error goes to
the server log.

## Change the content

Edit `src/portfolio/data/profile.toml` and reload the page. The [user guide](user-guide.md#2-replace-the-content)
lists every section and the rules the loader enforces. Then run the tests, which load the profile through the same
checks:

```bash
uv run python -m pytest
```

## Deploy on Render

`render.yaml` is a [Render blueprint](https://render.com/docs/infrastructure-as-code): a free Python web service
that installs with `uv sync --frozen --no-dev`, starts Streamlit on Render's `$PORT` without a file watcher, and uses
`/_stcore/health` as health check. In Render choose **New → Blueprint** and select the repository; every push to
`main` redeploys.

For a custom domain, add it in Render and to `server.allowedHosts` in `.streamlit/config.toml`. Streamlit accepts
WebSocket connections only from the hosts listed there.

## Build these docs

```bash
uv run --with-requirements docs/requirements.txt mkdocs serve           # http://127.0.0.1:8000
uv run --with-requirements docs/requirements.txt mkdocs build --strict  # what CI and GitHub Pages run
```

GitHub Pages publishes the site from `.github/workflows/pages.yml` on every push to `main` that touches `docs/`,
`mkdocs.yml`, `src/` or `CHANGELOG.md`. In a fork, enable it once under **Settings → Pages → Source: GitHub Actions**
and change `site_url` and `repo_url` in `mkdocs.yml`.
