"""Entry point of the adsorption learning tool.

Run with: streamlit run app.py

This file sets up the page, the shared styling and the top navigation bar, then
runs whichever page the visitor opened. To add a section later, create its page
file and add one st.Page line to PAGES below (and swap its "Coming soon" card on
the home page for a link).
"""

import streamlit as st

from modules.ui import footer, inject_css

st.set_page_config(
    page_title="Adsorption Learning Tool",
    page_icon=":material/science:",
    layout="wide",
)
inject_css()

PAGES = [
    st.Page("home.py", title="Home", icon=":material/home:", default=True),
    st.Page(
        # Page files live in sections/, not pages/: a pages/ folder makes Streamlit
        # open the page file on its own and skip this script's styles and navigation.
        "sections/1_Mechanism_for_Adsorption.py",
        title="Mechanism for Adsorption",
        icon=":material/science:",
        # Keeps the same web address the page had before the navigation bar.
        url_path="Mechanism_for_Adsorption",
    ),
    st.Page(
        "sections/2_Batch_Adsorption_Calculation.py",
        title="Batch Adsorption Calculation",
        icon=":material/calculate:",
        url_path="Batch_Adsorption_Calculation",
    ),
]

st.navigation(PAGES, position="top").run()
footer()
