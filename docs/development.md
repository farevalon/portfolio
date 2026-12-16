# Development

## Commands

```bash
uv run python -m pytest                                              # all tests, no network needed
uv run python -m pytest tests/test_app.py::test_home_page_renders    # one test
uv run python -m pytest --cov --cov-report=term-missing              # coverage of non-UI code
uv run ruff check --fix . && uv run ruff format .                    # lint and format
uv run pre-commit install                                            # run the checks on every commit
uv run pre-commit run --all-files                                    # the same checks CI runs
```

## Tests

- `tests/conftest.py` blocks the network for every test (`requests.get` raises) and clears Streamlit's caches.
  The `fake_sources` fixture serves the ORCID, OpenAlex and Google Scholar fixtures by URL; add a host to
  `fake_sources.failing` to test that source being down.
- `tests/test_app.py` runs every page end to end with `AppTest.from_file(<absolute path to main.py>)` and
  `at.switch_page("app_pages/<page>.py")`.
- `tests/test_profile.py` loads the real `profile.toml` through the validator and checks the failure paths (unknown
  fields, bad links, colours, icons), and that the file contains no `@`.
- Coverage is measured on `src/` without `ui/` (configured in `pyproject.toml`).

## Checks and CI

`.pre-commit-config.yaml` runs file hygiene (whitespace, end of file, YAML/TOML/JSON, merge conflicts, large files,
private keys), `uv-lock`, ruff check and format, and pytest. GitHub Actions
([`ci.yml`](https://github.com/farevalon/portfolio/blob/main/.github/workflows/ci.yml)) runs the same hooks in these
jobs:

| Job | What it runs |
|---|---|
| `lint` | All hooks except pytest |
| `test (ubuntu-latest)`, `test (windows-latest)` | pytest with coverage |
| `docs` | `mkdocs build --strict` |

`.github/rulesets/main.json` makes all four jobs required for merging into `main`. Renaming a job
blocks merging until the ruleset is updated. In a fork, create the `protect-main` ruleset once with the command
below; running it again adds a second ruleset, so change an existing one under **Settings → Rules → Rulesets**:

```bash
gh api -X POST repos/<owner>/<repo>/rulesets --input .github/rulesets/main.json
```

## Pull requests

Work on a branch (`feature/…`, `fix/…`, `docs/…`), and in the same PR update `CHANGELOG.md`, `README.md`,
`CLAUDE.md` and these docs when behaviour, layout or commands change. The checklist is in
`.github/pull_request_template.md`.
