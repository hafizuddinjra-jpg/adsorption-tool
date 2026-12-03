"""Mechanism for Adsorption: three contacting modes and a comparison table.

This page holds the text and layout. The figures are in modules/mechanism_plots.py
and the shared styling is in modules/ui.py.
"""

import pandas as pd
import streamlit as st

from modules.mechanism_plots import (
    countercurrent_schematic,
    fixed_bed_schematic,
    stirred_tank_schematic,
)
from modules.ui import heading

# Hide the Plotly toolbar. The diagrams are for reading, not zooming.
CHART_CONFIG = {"displayModeBar": False}


def show_chart(fig, key):
    """Draw a figure at full width inside a pale panel. Keys keep charts separate across tabs."""
    # Streamlit's default chart text is a pale grey, which is hard to read on the
    # small diagram labels, so the text colour follows the page theme instead.
    # The theme in .streamlit/config.toml wins; without one, follow the viewer's.
    base = st.get_option("theme.base") or st.context.theme.type
    if base == "dark":
        ink = "#fafafa"
    else:
        ink = st.get_option("theme.textColor") or "#31333f"
    fig.update_layout(font_color=ink, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title_font_color=ink)
    fig.update_yaxes(title_font_color=ink)
    with st.container(key=f"figure-{key}"):
        st.plotly_chart(fig, width="stretch", key=key, config=CHART_CONFIG)


def show_pros_and_cons(tab, advantages, disadvantages, applications):
    """Show the three lists every tab shares, as three cards side by side."""
    sections = [
        (":green[:material/check_circle:] Advantages", advantages),
        (":orange[:material/warning:] Disadvantages", disadvantages),
        (":blue[:material/factory:] Typical applications", applications),
    ]
    st.space("medium")
    for i, (column, (title, items)) in enumerate(zip(st.columns(3, gap="medium"), sections)):
        with column, st.container(key=f"card-{tab}-{i}"):
            st.markdown(f"#### {title}")
            st.markdown("\n".join(f"- {item}" for item in items))


# ---------------------------------------------------------------------------
# Tab 1: stirred tank
# ---------------------------------------------------------------------------


def stirred_tank_tab():
    """Single-stage batch contacting."""
    schematic, explanation = st.columns([3, 2], gap="large")
    with schematic:
        show_chart(stirred_tank_schematic(), "st_schematic")
    with explanation:
        st.markdown("#### How it works")
        st.markdown(
            "1. Fill a tank with a known volume $S$ of solution at concentration "
            "$c_F$.\n"
            "2. Add a mass $M$ of adsorbent and stir, so every particle touches "
            "the solution.\n"
            "3. Solute moves onto the solid. The fluid concentration $c$ falls "
            "and the loading $q$ rises until they reach equilibrium.\n"
            "4. Stop stirring and separate the solid by filtering or settling."
        )

    st.space("medium")
    with st.container(key="panel-eq-tank"):
        st.markdown("#### Governing equations")
        st.markdown("Solute balance: what enters the tank equals what is there at the end.")
        st.latex(r"q_F M + c_F S = q M + c S")
        st.markdown("Rearranged, this is the operating line, with a slope of $-S/M$:")
        st.latex(r"q = q_F + \frac{S}{M}\,(c_F - c)")
        st.markdown("The isotherm gives the equilibrium relationship. Three common forms:")
        st.latex(r"q = K c \quad \text{(Linear, Henry's law, for dilute solutions)}")
        st.latex(r"q = K c^{\,n} \quad \text{(Freundlich)}")
        st.latex(r"q = \frac{q_0\, c}{K + c} \quad \text{(Langmuir)}")
        st.caption(
            "In each form, K (and n or $q_0$) are constants found by experiment at a "
            "fixed temperature."
        )
        st.markdown(
            "The answer lies where the operating line crosses the isotherm, because "
            "only that point satisfies both. The removal is then:"
        )
        st.latex(r"\%\ \text{removal} = \frac{c_F - c}{c_F} \times 100")

    show_pros_and_cons(
        "tank",
        advantages=[
            "Simple, low-cost equipment",
            "Works well with fine powdered adsorbents",
            "Easy to run in the lab, so it suits isotherm tests",
        ],
        disadvantages=[
            "One equilibrium stage limits the removal",
            "All the adsorbent ends in contact with the final, dilute fluid, so "
            "its capacity is under-used",
            "Solid must be separated from the fluid afterwards",
        ],
        applications=[
            "Decolourising sugar solutions and vegetable oils",
            "Small-volume water and wastewater treatment",
            "Laboratory screening of adsorbents",
        ],
    )


# ---------------------------------------------------------------------------
# Tab 2: continuous countercurrent
# ---------------------------------------------------------------------------


def countercurrent_tab():
    """Multi-stage contacting with fluid and adsorbent flowing in opposite ways."""
    schematic, explanation = st.columns([3, 2], gap="large")
    with schematic:
        show_chart(countercurrent_schematic(3), "cc_schematic")
    with explanation:
        st.markdown("#### How it works")
        st.markdown(
            "Fluid and adsorbent flow in opposite directions through a series of "
            "stages. Fresh adsorbent meets the most dilute fluid, so it can still "
            "pull out the last of the solute. Nearly full adsorbent meets the "
            "strongest fluid, so it can still pick up more.\n\n"
            "This keeps a driving force in every stage. For the same removal, it "
            "needs less adsorbent than a single stage."
        )

    st.space("medium")
    with st.container(key="panel-eq-counter"):
        st.markdown("#### Governing equations")
        st.markdown(
            "Here $S$ and $M$ are flow rates, in L/min and g/min. The overall solute "
            "balance says that solute in equals solute out:"
        )
        st.latex(r"S c_F + M q_{in} = S c_{out} + M q_{out}")
        st.markdown("The operating line links the two streams passing each other:")
        st.latex(r"q = q_{in} + \frac{S}{M}\,(c - c_{out})")
        st.markdown(
            "Its slope is $+S/M$, whereas the single-stage line has a slope of $-S/M$. "
            "It runs from ($c_{out}$, $q_{in}$) at the dilute end to ($c_F$, $q_{out}$) "
            "at the strong end."
        )

    show_pros_and_cons(
        "counter",
        advantages=[
            "Highest driving force across the process",
            "Uses less adsorbent for the same removal",
            "Runs continuously at a steady outlet quality",
        ],
        disadvantages=[
            "Moving solids is mechanically difficult",
            "Particles wear down as they move",
            "More complex equipment and control",
        ],
        applications=[
            "Carbon-in-pulp gold recovery",
            "Moving-bed and pulsed-bed carbon columns for water treatment",
            "Simulated moving beds for xylene and sugar separation",
        ],
    )


# ---------------------------------------------------------------------------
# Tab 3: fixed bed
# ---------------------------------------------------------------------------


def fixed_bed_tab():
    """Packed column with fluid flowing through a stationary adsorbent."""
    schematic, explanation = st.columns([3, 2], gap="large")
    with schematic:
        show_chart(fixed_bed_schematic(), "fb_schematic")
    with explanation:
        st.markdown("#### How it works")
        st.markdown(
            "Fluid flows through a column packed with adsorbent while the solid "
            "stays still. The bed near the inlet fills up first and becomes the "
            "**saturated zone**. Just ahead of it is the **mass transfer zone "
            "(MTZ)**, where the concentration falls from $c_0$ to almost zero. "
            "Further on, the **fresh zone** has not yet taken up any solute.\n\n"
            "The MTZ moves down the bed with time. While it stays inside the bed, "
            "the outlet is almost free of solute."
        )

    st.space("medium")
    with st.container(key="panel-eq-bed"):
        st.markdown("#### The breakthrough curve")
        st.markdown(
            "A breakthrough curve plots the outlet ratio $c/c_0$ against time. It stays "
            "near zero, then rises in an S shape when the MTZ reaches the outlet. The "
            "**breakthrough time** $t_b$ is when the outlet reaches its allowed limit, "
            "often $c/c_0$ between 0.01 and 0.05. The bed is stopped near $t_b$, then "
            "regenerated or replaced."
        )
        st.markdown("#### Key ideas")
        st.markdown(
            "- $t_t$ is the **time equivalent to total capacity**: how long the feed "
            "would take to fill the whole bed if all solute were captured.\n"
            "- $t_u$ is the **time equivalent to usable capacity**: the same idea, but "
            "only up to $t_b$.\n"
            "- $H_B$ is the **used bed length**: the part of the bed filled by $t_b$.\n"
            "- $H_{UNB}$ is the **unused bed length**: the part wasted when the bed is "
            "stopped, which is about half the MTZ."
        )
        st.latex(
            r"t_t = \int_0^\infty \left(1 - \frac{c}{c_0}\right) dt"
            r"\qquad t_u = \int_0^{t_b} \left(1 - \frac{c}{c_0}\right) dt"
        )
        st.latex(
            r"H_B = \frac{t_u}{t_t}\, H_T"
            r"\qquad H_{UNB} = \left(1 - \frac{t_u}{t_t}\right) H_T"
        )
    st.info("Full design calculation is in the Design Fixed Bed section.", icon=":material/info:")

    show_pros_and_cons(
        "bed",
        advantages=[
            "No moving solids, so the equipment is simple",
            "Can reach very low outlet concentrations",
            "Adsorbent can often be regenerated in place",
        ],
        disadvantages=[
            "Runs in cycles, so continuous service needs two or more beds",
            "The unused part of the MTZ is lost capacity in every cycle",
            "Pressure drop, and fouling by suspended solids",
        ],
        applications=[
            "Drinking water treatment with activated carbon",
            "Solvent vapour recovery from air",
            "Drying gases with molecular sieves or alumina",
        ],
    )


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------

# The chip shows the symbol used in the equations, or a plain label when there is none.
TERMS = [
    ("Solid", "Adsorbent", "The porous solid that takes up the solute, such as activated carbon."),
    ("Solute", "Adsorbate", "The solute removed from the fluid, such as phenol."),
    ("<em>q</em>", "Equilibrium loading", "Solute held per mass of adsorbent at equilibrium, in mg/g."),
    ("<em>c</em>", "Fluid concentration", "Solute per volume of fluid, in mg/L."),
]

st.html(
    '<span class="ads-eyebrow">Section 1</span>'
    '<h1 class="ads-title ads-title-lg">Mechanism for Adsorption</h1>'
    '<p class="ads-lead">Adsorption is a separation process in which a solute moves '
    "from a fluid and attaches to the surface of a porous solid. The solute keeps "
    "transferring until equilibrium is reached, when the amount on the solid stops "
    "changing. At that point the fluid concentration and the solid loading are linked "
    "by an isotherm. How the fluid and solid are brought together decides how well the "
    "solid is used, and the tabs below compare three ways of doing this.</p>"
    '<div class="ads-terms">'
    + "".join(
        f'<div class="ads-term"><span class="ads-term-symbol">{symbol}</span>'
        f'<p class="ads-term-name">{name}</p><p class="ads-term-text">{text}</p></div>'
        for symbol, name, text in TERMS
    )
    + "</div>"
)
st.space("medium")

tab_stirred, tab_countercurrent, tab_fixed = st.tabs(
    ["Stirred Tank", "Continuous Countercurrent", "Fixed Bed"]
)
with tab_stirred:
    stirred_tank_tab()
with tab_countercurrent:
    countercurrent_tab()
with tab_fixed:
    fixed_bed_tab()

st.space("large")
st.html(
    heading(
        "Summary",
        "Comparing the three modes",
        "How each contacting mode runs, how well it uses the adsorbent, and where it fits.",
        size="md",
    )
)
st.space("small")
comparison = pd.DataFrame(
    {
        "Contacting mode": ["Stirred tank", "Continuous countercurrent", "Fixed bed"],
        "Operation type": [
            "Batch",
            "Continuous",
            "Batch/cyclic (fluid flows continuously, adsorbent stays in place)",
        ],
        "Adsorbent use efficiency": [
            "Low: all solid ends in equilibrium with the final, dilute fluid",
            "High: fresh solid meets the most dilute fluid",
            "Medium to high: only the MTZ is left partly unused",
        ],
        "Equipment": [
            "Stirred tank plus filter or settler",
            "Staged contactors or a moving bed, with solids handling",
            "Packed column, usually two or more in rotation",
        ],
        "Typical use": [
            "Small volumes, powdered adsorbent, lab tests",
            "Large, steady flows that use a lot of adsorbent",
            "Water treatment, gas drying, solvent recovery",
        ],
        "Main limitation": [
            "One equilibrium stage limits the removal",
            "Moving solids is complex and wears the particles",
            "Must stop to regenerate, and runs in cycles",
        ],
    }
).set_index("Contacting mode")
st.table(comparison)
