import streamlit as st

from portfolio.data.profile import load_profile
from portfolio.ui.components import cta_row, highlight_grid, project_grid, skill_grid

profile = load_profile()
person = profile.person

# Intro section: who, what, proof and the main buttons, visible without scrolling.
intro, figures = st.columns([3, 2], gap="large", vertical_alignment="center")
with intro:
    st.title(person.name, anchor=False)
    st.markdown(f"#### :primary[{person.headline}]")
    st.caption(f":material/location_on: {person.location}")
    st.markdown(person.summary)
    cta_row(profile.links, key_prefix="home")
with figures:
    highlight_grid(profile.highlights)

st.header("Featured AI projects", divider="violet", anchor=False)
project_grid(profile.projects_in("ai"))
st.page_link("app_pages/projects.py", label="All AI projects in detail", icon=":material/arrow_forward:")

st.header("Research", divider="blue", anchor=False)
with st.grid(2, min_column_width=300, gap="small"):
    for project in profile.research_projects:
        with st.container(border=True, height="stretch", gap="small"):
            st.markdown(f"**:{project.color}[{project.icon} {project.name}]**")
            st.caption(f"{project.role} · {project.period}")
st.page_link("app_pages/research.py", label="Research software and publications", icon=":material/arrow_forward:")

st.header("Skills at a glance", divider="orange", anchor=False)
skill_grid(profile.skills)

course = profile.training[0]
st.info(
    f"**{course.name}** at {course.provider} ({course.period}): " + " ".join(course.bullets),
    title="Currently",
    icon=":material/rocket_launch:",
)
