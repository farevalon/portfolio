# Design

The look is **light, colourful, compact and rounded**. It is built from Streamlit's own theme settings and native
elements only: no custom CSS, no raw HTML, no external fonts. That keeps it safe (nothing can inject markup),
private (visitors' browsers contact no font or CDN server) and easy to reproduce: copy two files and you have the
same design.

| Where | What it controls |
|---|---|
| [`.streamlit/config.toml`](https://github.com/farevalon/portfolio/blob/main/.streamlit/config.toml) `[theme]` | Colours, corner radii, font sizes, paddings, chart colours |
| [`src/portfolio/ui/components.py`](https://github.com/farevalon/portfolio/blob/main/src/portfolio/ui/components.py) | Cards, badge rows, button rows and grids that every page reuses |
| `profile.toml`: `color` and `icon` fields | The accent colour and icon of each project, research project and skill group |
| `main.py` | Wide layout, top navigation, footer |
| [`src/portfolio/export/cv_pdf.py`](https://github.com/farevalon/portfolio/blob/main/src/portfolio/export/cv_pdf.py) `ACCENT` | The PDF's heading colour, kept equal to `primaryColor` |

## Theme tokens

| Setting | Value | Purpose |
|---|---|---|
| `base` | `light` | One locked light theme |
| `primaryColor`, `linkColor` | `#13707f` (teal) | Buttons, links, the `primary` accent |
| `backgroundColor` | `#fbfdfd` | Page background, almost white |
| `secondaryBackgroundColor` | `#eef6f7` | Soft teal-tinted surfaces (inputs, code, tabs) |
| `textColor` | `#1f2d33` | Body text, dark blue-grey |
| `borderColor` | `#d6e6e9` | Card and divider borders |
| `baseRadius` / `buttonRadius` | `large` / `full` | Rounded cards and pill-shaped buttons |
| `baseFontSize` | `14` | A compact type scale |
| `headingFontSizes` | `2.1rem` … `0.85rem` | Smaller headings than Streamlit's default, so more fits above the fold |
| `metricValueFontSize` | `1.6rem` | Key figures that stand out without dominating |
| `paddingTop` / `paddingBottom` | `1.25rem` / `1.5rem` | Less empty space at the top and bottom |
| `chartCategoricalColors` | teal, violet, orange, blue, green, rose | Chart series colours in the same family as the accents |

**Contrast** (WCAG AA asks for 4.5:1): text on the background 13.9:1, on cards 12.9:1, white button text on teal
5.8:1, links 5.6:1. If you change a colour, check it again, for example with
[WebAIM's contrast checker](https://webaim.org/resources/contrastchecker/).

## Colour and icons

- Every project, research project and skill group carries **one accent colour** from Streamlit's named colours
  (`red`, `orange`, `yellow`, `blue`, `green`, `violet`, `gray`, `primary`) and **one Material Symbols icon**. The
  accent colours its title and its tag badges. An item keeps the same accent on every page,
  so visitors recognise it.
- **Section dividers** have fixed colours per section: AI projects violet, research blue, skills orange, research
  software green.
- Colour comes from Streamlit Markdown (`:violet[text]`, `:blue-badge[tag]`) and `divider=` arguments, never from
  CSS.
- Check new icon names against Streamlit's `material_icon_names.py`, or on
  [fonts.google.com/icons](https://fonts.google.com/icons); the loader rejects anything not shaped like
  `:material/name:`.

## Layout and components

- **Wide layout** with **top navigation** (`st.navigation(position="top")`); each page sets its own title.
- **Intro section** at the top of the home page: two columns (3 : 2). Left: name, headline in the primary colour, location, summary and
  the call-to-action row; right: the key figures as a 2 × 2 grid of bordered metrics.
- **Cards** are bordered containers in an `st.grid` with `height="stretch"`, so cards in a row have equal height.
  Grids set a `min_column_width` (260–340 px) and drop to fewer columns on narrow screens.
- **Project cards**: coloured title with icon, the tagline in bold, details in a collapsed expander (or shown in full
  with `detailed=True`), tag badges, then a bottom row with **Code** and **Docs** buttons and a grey status badge.
- **Buttons**: one primary action per area (**Get in touch**, **Download CV**); other links are tertiary pill
  buttons.
- **CV** is split into tabs, so the page stays short.

## On phones

Checked at 390 px wide (a typical phone); no page scrolls sideways.

- The top navigation collapses into a menu button, and columns stack (Streamlit does both below 640 px).
- Grids drop to one card per row below their `min_column_width`. The key figures stack too: two per row would
  cut their labels off. Keep `[[highlights]]` labels short if you want them side by side.
- The publication table uses three-line rows (`row_height=60`) and a 280 px title column, so long titles wrap
  instead of being cut off. Swipe sideways in the table for venue, type and DOI.
- Button rows wrap onto a second line instead of shrinking.

## Rules that keep the design reproducible

- Native Streamlit elements only: no `unsafe_allow_html`, no `st.html`, no custom CSS.
- No external fonts or scripts; Streamlit's bundled fonts are used.
- Third-party text (ORCID, OpenAlex) appears only in table cells, never inside Markdown, so it cannot change the formatting.

## Restyling in five minutes

1. Pick a main colour with at least 4.5:1 contrast against white.
2. Set it as `primaryColor` and `linkColor`, and as `ACCENT` in `export/cv_pdf.py`.
3. Tint `secondaryBackgroundColor` and `borderColor` towards it (a very light and a light shade).
4. Put it first in `chartCategoricalColors`.
5. Restart `uv run streamlit run main.py` and look at every page.
