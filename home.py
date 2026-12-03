"""Home page: a short hero, then one card per section of the tool."""

import streamlit as st

from modules.ui import badge, heading, icon_tile

with st.container(key="hero", horizontal_alignment="center"):
    st.html(
        '<div class="ads-center">'
        '<span class="ads-eyebrow">Separation processes</span>'
        '<h1 class="ads-title ads-title-xl">Adsorption, from mechanism to column design</h1>'
        '<p class="ads-lead">An interactive guide for chemical engineering students. Start '
        "with how adsorption works, then move on to batch calculations and fixed bed "
        "design as those sections open.</p>"
        "</div>"
    )
    with st.container(key="hero-cta", horizontal_alignment="center"):
        st.page_link(
            "sections/1_Mechanism_for_Adsorption.py",
            label="Start with the mechanism",
            icon=":material/arrow_forward:",
            icon_position="right",
        )

st.space("large")
st.html(
    heading(
        "Course map",
        "Three sections, one separation process",
        "Each section builds on the one before it, from the physical picture to the "
        "numbers you need for design.",
        size="lg",
    )
)
st.space("medium")

SECTIONS = [
    {
        "key": "card-course-1",
        "icon": "science",
        "number": "Section 1",
        "title": "Mechanism for Adsorption",
        "text": "How stirred tanks, countercurrent stages and fixed beds bring fluid and "
        "adsorbent together, with diagrams, governing equations and a side-by-side "
        "comparison.",
        "page": "sections/1_Mechanism_for_Adsorption.py",
    },
    {
        "key": "card-course-2",
        "icon": "calculate",
        "number": "Section 2",
        "title": "Batch Adsorption Calculation",
        "text": "Solve batch problems with the full working shown: find the "
        "equilibrium, find the adsorbent needed for a target removal, or fit an "
        "isotherm to lab data.",
        "page": "sections/2_Batch_Adsorption_Calculation.py",
    },
    {
        "key": "card-course-3",
        "icon": "layers",
        "number": "Section 3",
        "title": "Design Fixed Bed Reactor",
        "text": "Size a fixed bed column from breakthrough data.",
        "page": None,
    },
]

for column, section in zip(st.columns(3, gap="medium"), SECTIONS):
    with column, st.container(key=section["key"]):
        ready = section["page"] is not None
        st.html(
            '<div class="ads-card-top">'
            f'{icon_tile(section["icon"])}'
            f'{badge("Available" if ready else "Coming soon", ready)}'
            "</div>"
            f'<div class="ads-card-kicker">{section["number"]}</div>'
            f'<h3 class="ads-card-title">{section["title"]}</h3>'
            f'<p class="ads-card-text">{section["text"]}</p>'
        )
        if ready:
            st.page_link(
                section["page"],
                label="Open section",
                icon=":material/arrow_forward:",
                icon_position="right",
            )
