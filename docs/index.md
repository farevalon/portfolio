# Streamlit portfolio

A personal portfolio website built with [Streamlit](https://streamlit.io): AI projects, research, publications and a
CV with PDF download. Everything the site says comes from **one content file**, so you can make it your own without
touching the code, keep the design, and deploy it for free on [Render](https://render.com).

This documentation explains how to copy it, restyle it and run it. The source is on
[GitHub](https://github.com/farevalon/portfolio).

## What the site contains

| Page | What it shows | Data source |
|---|---|---|
| Home | Intro at the top with name, headline and buttons (get in touch, download CV), key figures, featured AI projects, research and skills at a glance | `profile.toml` |
| AI projects | One card per repository: tagline, details, tags, code and docs links, status | `profile.toml` |
| Research | Research projects, research software and a live publication list with a per-year chart, type filter and title search | `profile.toml` + ORCID, OpenAlex and Google Scholar |
| CV | Tabs for experience, education and teaching, and skills; a PDF download generated from the same data | `profile.toml` |
| Privacy | What the site processes and which services it uses | the page script |

## Why it is easy to copy

- **Content is data.** Name, links, projects, CV, skills and languages live in
  [`src/portfolio/data/profile.toml`](https://github.com/farevalon/portfolio/blob/main/src/portfolio/data/profile.toml).
  The loader checks it strictly, so a typo fails the tests instead of breaking the live site.
- **The design is settings, not CSS.** Colours, radii and font sizes are in
  [`.streamlit/config.toml`](https://github.com/farevalon/portfolio/blob/main/.streamlit/config.toml); each project
  and skill group picks one accent colour and icon in `profile.toml`. See [Design](design.md).
- **No secrets, no cost.** The site makes no paid API calls and needs no keys. Render's free plan hosts it.
- **Private by default.** No tracking, no external fonts, no raw HTML, and no phone number or e-mail address on the
  page.

## Where to start

- **You don't code:** follow the [user guide](user-guide.md). It walks you from a GitHub account to your own site.
- **You develop:** read [Setup and usage](setup.md), then [Architecture](architecture.md) and
  [Development](development.md).

!!! note "Personal content"
    The code is [MIT-licensed](https://github.com/farevalon/portfolio/blob/main/LICENSE). The content in
    `profile.toml` (CV, project texts) describes Fernando Arévalo: replace all of it with your own before you
    publish your copy.
