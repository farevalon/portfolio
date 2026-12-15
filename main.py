"""Entry point: ``uv run streamlit run main.py``. Sets up navigation; each page lives in ``app_pages/``."""

import streamlit as st

from portfolio.data.profile import load_profile

person = load_profile().person

st.set_page_config(page_icon=":material/person:", layout="wide")

page = st.navigation(
    [
        st.Page(
            "app_pages/home.py",
            title=person.short_name,
            icon=":material/home:",
            default=True,
            help="Who I am, what I work on and where to find me.",
        ),
        st.Page(
            "app_pages/projects.py",
            title="AI projects",
            icon=":material/smart_toy:",
            help="LLM applications I built: RAG, tool calling and agents, with code and documentation.",
        ),
        st.Page(
            "app_pages/research.py",
            title="Research",
            icon=":material/science:",
            help="Research projects, research software and my publications, loaded live from ORCID.",
        ),
        st.Page(
            "app_pages/cv.py",
            title="CV",
            icon=":material/description:",
            help="Experience, education, skills and certifications. Download the CV as a PDF.",
        ),
        st.Page(
            "app_pages/privacy.py",
            title="Privacy",
            icon=":material/shield:",
            help="What data this site processes and which services it uses.",
        ),
    ],
    position="top",
)

page.run()

st.space("medium")
st.caption(f"© 2026 {person.short_name} · Built with Streamlit · No tracking, no ads.")
