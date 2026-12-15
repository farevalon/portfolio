from collections import Counter

import streamlit as st

from portfolio.core.sanitize import clean_text
from portfolio.data.orcid import PublicationsUnavailable
from portfolio.data.profile import load_profile
from portfolio.ui import cached
from portfolio.ui.components import badges, project_grid, research_project_card

profile = load_profile()
links = {link.label: link for link in profile.links}

st.title("Research", anchor=False)

st.header("Research projects", divider="blue", anchor=False)
with st.grid(2, min_column_width=300, gap="small"):
    for project in profile.research_projects:
        research_project_card(project)

st.header("Research software", divider="green", anchor=False)
project_grid(profile.projects_in("research"), detailed=True, columns=2)

st.header("Publications", divider="violet", anchor=False)
with st.container(horizontal=True, gap="small", vertical_alignment="center"):
    for label in ("Google Scholar", "ORCID"):
        if label in links:
            st.link_button(label, links[label].url, icon=links[label].icon)
badges(profile.recognition, "violet")

try:
    publications = cached.publications()
except PublicationsUnavailable:
    st.warning(
        "The publication list could not be loaded from ORCID right now. "
        "Please see Google Scholar or ORCID (links above).",
        icon=":material/cloud_off:",
    )
    st.stop()

if not publications:
    st.info("No publications found on ORCID.", icon=":material/info:")
    st.stop()

per_year = Counter(p.year for p in publications if p.year)
per_kind = Counter(p.kind for p in publications)
years = sorted(per_year)

with st.grid(4, min_column_width=160, gap="small"):
    st.metric("Peer-reviewed with DOI", len(publications), icon=":material/menu_book:", border=True)
    st.metric("Journal articles", per_kind.get("Journal article", 0), icon=":material/article:", border=True)
    st.metric("Conference papers", per_kind.get("Conference paper", 0), icon=":material/groups:", border=True)
    st.metric("Book chapters", per_kind.get("Book chapter", 0), icon=":material/auto_stories:", border=True)

st.bar_chart(
    {"Year": [str(y) for y in years], "Publications": [per_year[y] for y in years]},
    x="Year",
    y="Publications",
    color="#13707f",
    alt=f"Publications per year, {years[0]} to {years[-1]}, most in {max(per_year, key=per_year.get)}",
    height=200,
)

kinds = sorted(per_kind)
with st.container(horizontal=True, vertical_alignment="bottom"):
    selected_kinds = st.pills("Type", kinds, selection_mode="multi", default=kinds, key="pub_kinds")
    query = st.text_input(
        "Search titles", max_chars=100, placeholder="e.g. IoT, forecasting, evidence theory", key="pub_query"
    )

needle = clean_text(query, 100).lower()
rows = [
    {"Year": p.year, "Title": p.title, "Venue": p.venue, "Type": p.kind, "DOI": p.url}
    for p in publications
    if p.kind in selected_kinds and needle in p.title.lower()
]
if rows:
    st.dataframe(
        rows,
        hide_index=True,
        height=380,
        row_height=60,  # room for three lines, so long titles wrap instead of being cut off on phones
        column_config={
            "Year": st.column_config.NumberColumn(format="%d", width="small"),
            "Title": st.column_config.TextColumn(width=280),
            "DOI": st.column_config.LinkColumn(display_text=r"https://doi\.org/(.*)"),
        },
        alt=f"{len(rows)} publications matching the filters, newest first, with links to each DOI",
        key="pub_table",
    )
else:
    st.caption("No publications match the filters.")
st.caption("Loaded from ORCID and refreshed daily. Google Scholar lists all works, including preprints.")
