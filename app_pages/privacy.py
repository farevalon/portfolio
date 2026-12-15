import streamlit as st

st.title("Privacy", anchor=False)
with st.container(width=820):
    st.markdown(
        """
This is a personal portfolio. It has no forms, accounts or uploads, and it collects nothing about you on purpose.

- **No tracking.** No analytics, advertising or social-media plug-ins. Streamlit's usage statistics are switched
  off.
- **Cookies.** Streamlit sets one technically necessary cookie (`_streamlit_xsrf`) that protects the connection
  against cross-site request forgery.
- **Hosting.** The site runs on [Render](https://render.com). Like any web host, Render processes technical
  connection data such as your IP address to deliver the page and keep it secure.
- **Third parties.** The publication list is loaded by the server from the public ORCID and OpenAlex APIs, and
  the citation figures from my public Google Scholar profile, once a day; your browser contacts none of them.
  Links to GitHub, LinkedIn, Google Scholar, ORCID, ResearchGate and DOI pages take you to those sites, whose own
  privacy policies apply.
- **Contact.** Please reach me through LinkedIn (link on the home page).
"""
    )
