"""Reusable page pieces. Only native Streamlit elements: no raw HTML, so nothing here can inject markup.

Colours come from the ``color`` fields in profile.toml (Streamlit's named accent colours), so every project and
skill group keeps one recognisable accent across pages.
"""

import streamlit as st

from portfolio.data.models import Highlight, Link, Project, ResearchProject, SkillGroup
from portfolio.data.profile import load_profile
from portfolio.export.cv_pdf import cv_file_name
from portfolio.ui import cached


def badges(items: tuple[str, ...], color: str) -> None:
    """Show short labels as a row of coloured badges."""
    st.markdown(" ".join(f":{color}-badge[{item}]" for item in items))


def link_row(links: tuple[Link, ...], key_prefix: str) -> None:
    """Show external profile links as a compact row of pill buttons."""
    with st.container(horizontal=True, gap="small", key=f"{key_prefix}_links"):
        for link in links:
            st.link_button(link.label, link.url, icon=link.icon, type="tertiary")


def cta_row(links: tuple[Link, ...], key_prefix: str) -> None:
    """Primary calls to action: contact (LinkedIn) and the CV download, then the other profiles."""
    by_label = {link.label: link for link in links}
    with st.container(horizontal=True, gap="small", vertical_alignment="center"):
        if "LinkedIn" in by_label:
            st.link_button("Get in touch", by_label["LinkedIn"].url, icon=":material/handshake:", type="primary")
        st.download_button(
            "Download CV",
            data=cached.cv_pdf(),
            file_name=cv_file_name(load_profile().person),
            mime="application/pdf",
            icon=":material/download:",
            on_click="ignore",
            key=f"{key_prefix}_cv_download",
        )
        for link in links:
            if link.label != "LinkedIn":
                st.link_button(link.label, link.url, icon=link.icon, type="tertiary")


def highlight_grid(highlights: tuple[Highlight, ...]) -> None:
    """Key figures as small bordered metrics, two per row."""
    with st.grid(2, gap="small"):
        for highlight in highlights:
            st.metric(highlight.label, highlight.value, icon=highlight.icon, border=True, height="stretch")


def project_card(project: Project, detailed: bool = False) -> None:
    """One repository as a compact card: coloured title, tagline, tags, links.

    ``detailed`` shows the full summary on the card; otherwise it sits in a collapsed "Details" expander.
    """
    with st.container(border=True, height="stretch", gap="small"):
        st.subheader(f":{project.color}[{project.name}]", icon=project.icon, anchor=False)
        st.markdown(f"**{project.tagline}**")
        if detailed:
            st.markdown(project.summary)
        else:
            with st.expander("Details", icon=":material/info:"):
                st.markdown(project.summary)
        badges(project.tags, project.color)
        st.space("stretch")
        with st.container(horizontal=True, gap="small", vertical_alignment="center"):
            st.link_button("Code", project.repo_url, icon=":material/code:")
            if project.docs_url:
                st.link_button("Docs", project.docs_url, icon=":material/menu_book:")
            st.badge(project.status, color="gray")


def project_grid(projects: tuple[Project, ...], detailed: bool = False, columns: int = 3) -> None:
    """Projects as a responsive grid of equal-height cards (fewer columns on narrow screens)."""
    with st.grid(columns, min_column_width=300, gap="small"):
        for project in projects:
            project_card(project, detailed=detailed)


def research_project_card(project: ResearchProject) -> None:
    """A research project as a compact card with a coloured title and, if set, a link to its website."""
    with st.container(border=True, height="stretch", gap="small"):
        st.subheader(f":{project.color}[{project.name}]", icon=project.icon, anchor=False)
        st.caption(f"{project.role} · {project.period}")
        st.markdown(project.summary)
        if project.url:
            st.space("stretch")
            st.link_button("Website", project.url, icon=":material/language:")


def skill_grid(skills: tuple[SkillGroup, ...]) -> None:
    """Skill groups as coloured badge clusters in a responsive grid."""
    with st.grid(3, min_column_width=260, gap="small"):
        for group in skills:
            with st.container(border=True, height="stretch", gap="small"):
                st.markdown(f"**:{group.color}[{group.icon} {group.area}]**")
                badges(group.items, group.color)
