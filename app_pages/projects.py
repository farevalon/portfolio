import streamlit as st

from portfolio.data.profile import load_profile
from portfolio.ui.components import project_grid

profile = load_profile()

st.title("AI projects", anchor=False)
st.caption(
    "LLM applications I built during my AI engineering training: retrieval-augmented generation, tool calling and "
    "agents, each with a Streamlit interface and every model call routed through OpenRouter."
)

project_grid(profile.projects_in("ai"), detailed=True)
