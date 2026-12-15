import streamlit as st

from portfolio.data.models import Experience
from portfolio.data.profile import load_profile
from portfolio.export.cv_pdf import cv_file_name
from portfolio.ui import cached
from portfolio.ui.components import badges, skill_grid

RECENT_ROLES = 5  # shown as cards; earlier roles are listed compactly

profile = load_profile()


def role_card(job: Experience) -> None:
    with st.container(border=True, gap="small"):
        st.markdown(f"**:primary[{job.role}]** · {job.organization}")
        st.caption(job.period + (f" · {job.context}" if job.context else ""))
        if job.bullets:
            st.markdown("\n".join(f"- {bullet}" for bullet in job.bullets))


with st.container(horizontal=True, vertical_alignment="center"):
    st.title("Curriculum vitae", anchor=False)
    st.space("stretch")
    st.download_button(
        "Download CV (PDF)",
        data=cached.cv_pdf(),
        file_name=cv_file_name(profile.person),
        mime="application/pdf",
        icon=":material/download:",
        on_click="ignore",
        type="primary",
        key="cv_download",
    )

experience_tab, education_tab, skills_tab = st.tabs(
    [":material/work: Experience", ":material/school: Education and teaching", ":material/insights: Skills"]
)

with experience_tab:
    with st.grid(2, min_column_width=340, gap="small"):
        for job in profile.experience[:RECENT_ROLES]:
            role_card(job)
    earlier = profile.experience[RECENT_ROLES:]
    if earlier:
        st.subheader("Earlier career: engineering and project management", anchor=False, divider="gray")
        st.markdown("\n".join(f"- **{job.role}**, {job.organization} ({job.period})" for job in earlier))

with education_tab:
    left, right = st.columns(2, gap="medium")
    with left:
        st.subheader("Education", icon=":material/school:", anchor=False, divider="blue")
        st.markdown("\n".join(f"- **{e.degree}**, {e.institution} ({e.period})" for e in profile.education))
        st.subheader("Teaching", icon=":material/co_present:", anchor=False, divider="green")
        st.markdown("\n".join(f"- **{t.role}**, {t.organization} ({t.period})" for t in profile.teaching))
    with right:
        st.subheader("Further training", icon=":material/rocket_launch:", anchor=False, divider="violet")
        for course in profile.training:
            st.markdown(f"**{course.name}**, {course.provider} ({course.period})")
            st.markdown("\n".join(f"- {bullet}" for bullet in course.bullets))

with skills_tab:
    skill_grid(profile.skills)
    left, right = st.columns(2, gap="medium")
    with left:
        st.subheader("Certifications", icon=":material/verified:", anchor=False, divider="orange")
        badges(profile.certifications, "orange")
        st.subheader("Recognition", icon=":material/workspace_premium:", anchor=False, divider="violet")
        badges(profile.recognition, "violet")
    with right:
        st.subheader("Languages", icon=":material/translate:", anchor=False, divider="green")
        with st.grid(3, gap="small"):
            for language in profile.languages:
                st.metric(language.name, language.level, border=True)
