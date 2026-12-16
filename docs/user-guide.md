# User guide: make this portfolio your own

This guide is for people who don't code. You need a web browser, about an hour, and two free accounts:
[GitHub](https://github.com/signup) (stores your copy) and [Render](https://render.com) (runs the website).
You never need an API key or a credit card.

## 1. Copy the project

1. Sign in to GitHub and open [github.com/farevalon/portfolio](https://github.com/farevalon/portfolio).
2. Click **Fork**, keep the name or choose your own (for example `portfolio`), and click **Create fork**.
   You now have your own copy at `github.com/<your-user>/<name>`.

## 2. Replace the content

All text lives in one file: `src/portfolio/data/profile.toml`. Open it in your fork and click the pencil icon
(**Edit this file**). The file is in [TOML](https://toml.io): `key = "value"` lines grouped under headings in square
brackets. Text in `"""triple quotes"""` may span several lines.

| Section | What to put there |
|---|---|
| `[person]` | `name` (shown on the home page and the CV), `short_name` (navigation, footer, CV file name), `headline`, `location`, `orcid_id`, `summary`, optional `scholar_id` (the `user=` value in your Google Scholar profile URL, for citation figures) |
| `[[links]]` | One block per profile link: `label`, `url`, `icon`. A link labelled `LinkedIn` becomes the **Get in touch** button |
| `[[highlights]]` | Key figures on the home page: `label`, `value` (e.g. `"10+"`), `icon` |
| `[[projects]]` | One block per repository: `name`, `category` (`"ai"` for the AI projects page, `"research"` for research software), `status`, `tagline` (one sentence), `summary`, `tags`, `repo_url`, optional `docs_url`, `icon`, `color` |
| `[[research_projects]]` | `name`, `role`, `period`, `summary`, `icon`, `color`, optional `url` (the project's or research group's website) |
| `[[experience]]` | `role`, `organization`, `period`, `bullets`, optional `context`. Newest first; the first five appear as cards |
| `[[teaching]]`, `[[education]]` | `role` or `degree`, `organization` or `institution`, `period` |
| `[[training]]` | `name`, `provider`, `period`, `bullets`. The first one appears as "Currently" on the home page |
| `[[skills]]` | `area`, `items`, `icon`, `color` |
| `[credentials]` | `certifications` and `recognition`: lists of short texts |
| `[[languages]]` | `name`, `level` |

Rules the site checks every time:

- **Copy a whole block** (`[[projects]]` and the lines under it) to add an item; delete a whole block to remove one.
  Every field shown above must be present, and no other field is allowed.
- **Icons** look like `:material/gavel:`. Pick names from [Google's Material Symbols](https://fonts.google.com/icons)
  and write them in lowercase with underscores (`rocket_launch`).
- **Colours** are one of `red`, `orange`, `yellow`, `blue`, `green`, `violet`, `gray` or `primary` (the theme colour).
- **Links** must start with `https://` and point to an allowed site: GitHub, LinkedIn, Google Scholar, ORCID, ResearchGate, DOI, and
  the GitHub Pages docs listed in `src/portfolio/core/config.py`. To link to another site, add its host name (e.g.
  `"yourname.github.io"`) to `ALLOWED_LINK_HOSTS` in that file.
- **Publications** come from your ORCID record (`orcid_id`) and from [OpenAlex](https://openalex.org), which finds
  papers linked to your ORCID iD, refreshed once a day. Add papers on [orcid.org](https://orcid.org) instead of in this
  file. With a `scholar_id`, the research page also shows your Google Scholar citations and h-index. ResearchGate can
  only be linked: it does not allow automated access. No ORCID? The research page then shows a short notice instead
  of the list.
- **Never add a phone number or e-mail address.** The site is public; contact goes through LinkedIn. The tests reject
  an `@` in the file.

When you are done, click **Commit changes**.

## 3. Adjust the checks to your content

Every change runs automatic checks on GitHub (the **Actions** tab). A few tests confirm that the original
portfolio's projects appear on the pages, so they fail once you replace the content. Edit these lines to match yours,
or ask a developer friend to:

| File | What to change |
|---|---|
| `tests/test_app.py` | The expected name on the home page and the repository links of your AI and research projects |
| `tests/test_profile.py` | The number of AI and research projects, and the check that names a specific project |
| `tests/test_cv_pdf.py` | The expected CV file name (`CV_<Your>_<Name>.pdf`, from `short_name`) |

A green tick next to your latest commit means everything passed.

## 4. Change the look (optional)

The colours, corner radii and font sizes are in `.streamlit/config.toml`, under `[theme]`. To use your own main
colour, change `primaryColor` and `linkColor` to the same value, and the `ACCENT` line in
`src/portfolio/export/cv_pdf.py` so the PDF matches. Keep text readable: check your colour against white on
[webaim.org/resources/contrastchecker](https://webaim.org/resources/contrastchecker/) and aim for at least 4.5:1.
[Design](design.md) explains every setting.

Also update the footer and texts that describe the original site: the privacy page (`app_pages/privacy.py`) and
the Render service name (`name:` in `render.yaml`).

## 5. Put it online with Render

1. Sign in to [render.com](https://render.com) with your GitHub account.
2. Click **New → Blueprint**, choose your fork, and confirm. Render reads `render.yaml` and creates a free web
   service. No environment variables are needed.
3. After a few minutes your site is live at `https://<service-name>.onrender.com`.
4. From now on, every change you commit to `main` redeploys the site automatically.

The free plan sleeps after about 15 minutes without visitors; the next visit then takes about a minute to load.

**Your own domain:** add it in Render (**Settings → Custom Domains**), then add the same domain to `allowedHosts` in
`.streamlit/config.toml`. Without that second step the page loads but stays blank.

## Privacy and cost

- **Cost:** nothing on Render's free plan. The site calls only free, public sources: ORCID, OpenAlex and your Google
  Scholar profile page.
- **Visitors:** no analytics, no advertising, no external fonts, and one technically necessary cookie. The privacy page
  says so; adapt it if you add anything.
- **You:** everything in `profile.toml` is public once you commit it, even in a private repository that you later make
  public. Leave out anything you would not put on a business card.

## FAQ

**The Actions tab shows a red cross.**
Open the failed run and read the last lines. `ProfileError` names the field or link that is wrong, for example
`link not allowed (https and an allowed host required)` or `projects[2]: ... unexpected keyword argument`. Fix that
line in `profile.toml` and commit again.

**The research page says "The publication list could not be loaded from ORCID or OpenAlex right now".**
Neither source could be reached, or the `orcid_id` is wrong. The rest of the site still works; the list comes back by
itself once a source answers. If only one source is down, the list still appears with a short note under it.

**The citation figures are missing.**
Google Scholar sometimes blocks servers it doesn't know (it answers with "too many requests"). The site then leaves
the figures out and tries again the next day. Check that `scholar_id` is the 12-character `user=` value of your
profile URL.

**My change is not on the site.**
Render needs a few minutes to rebuild. Check the service's **Events** tab on Render; a failed build there shows the
same error as GitHub.

**An icon shows as text.**
The icon name does not exist. Look it up on [fonts.google.com/icons](https://fonts.google.com/icons) and copy the name
exactly, in lowercase with underscores.
