"""Plotly charts for the Batch Adsorption Calculation page.

Both charts plot the loading q against the fluid concentration c. Units are
passed in as text, so the same chart works in textbook units (kg/m³, kg/kg) and
laboratory units (mg/L, mg/g).
"""

import numpy as np
import plotly.graph_objects as go

from modules.isotherms import batch_operating_line
from modules.mechanism_plots import ADSORBENT_COLOR, EQUIPMENT_COLOR, FLUID_COLOR

GRID_COLOR = "rgba(137, 135, 129, 0.25)"

# Marker for the answer. A white centre reads on either background.
ANSWER_POINT = dict(size=14, color="#ffffff", line=dict(color="#52514e", width=3))
# Marker for the start of the operating line: the feed and the fresh adsorbent.
START_POINT = dict(size=11, color=FLUID_COLOR, symbol="square")

# One colour and one dash style per isotherm, so the lines differ without colour.
MODEL_STYLE = {
    "Linear": (EQUIPMENT_COLOR, "dot"),
    "Freundlich": (ADSORBENT_COLOR, "solid"),
    "Langmuir": (FLUID_COLOR, "dash"),
}


def _style_chart(fig, x_title, y_title, height):
    """Apply the same axes, grid, legend and spacing to every chart."""
    fig.update_layout(
        height=height,
        margin=dict(l=60, r=24, t=40, b=56),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
        hovermode="closest",
    )
    fig.update_xaxes(title_text=x_title, gridcolor=GRID_COLOR, zeroline=False)
    fig.update_yaxes(title_text=y_title, gridcolor=GRID_COLOR, zeroline=False)


def _hover(name, c_unit, q_unit):
    """Hover text with 4 significant figures and the units."""
    return f"c = %{{x:.4g}} {c_unit}<br>q = %{{y:.4g}} {q_unit}<extra>{name}</extra>"


def equilibrium_plot(
    c_F, S, M, isotherm, c_eq, q_eq, c_unit, q_unit, q_F=0.0, answer_label="Equilibrium"
):
    """Isotherm and batch operating line on a q against c chart, with the answer marked.

    The operating line starts at the feed point (c_F, q_F) and falls with slope
    -S/M. Where it crosses the isotherm is the equilibrium point.

    Args:
        c_F: Feed concentration.
        S: Volume of solution.
        M: Mass of adsorbent.
        isotherm: Function that takes c and returns the equilibrium q.
        c_eq: Concentration at the answer point.
        q_eq: Loading at the answer point.
        c_unit: Concentration unit as text, such as "kg/m³".
        q_unit: Loading unit as text, such as "kg/kg".
        q_F: Initial loading on the adsorbent.
        answer_label: Name of the answer point, such as "Equilibrium" or "Target".
    """
    # If the adsorbent starts loaded, solute can move back into the fluid and
    # c_eq can end above c_F, so the axis covers both.
    c_max = 1.1 * max(c_F, c_eq)
    c = np.linspace(0.0, c_max, 300)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=c,
            y=isotherm(c),
            mode="lines",
            name="Isotherm (equilibrium)",
            line=dict(color=ADSORBENT_COLOR, width=2.5),
            hovertemplate=_hover("Isotherm", c_unit, q_unit),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=c,
            y=batch_operating_line(c, c_F, S, M, q_F),
            mode="lines",
            name="Operating line (slope −S/M)",
            line=dict(color=FLUID_COLOR, width=2.5, dash="dash"),
            hovertemplate=_hover("Operating line", c_unit, q_unit),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[c_F],
            y=[q_F],
            mode="markers",
            name="Start (c<sub>F</sub>, q<sub>F</sub>)",
            marker=START_POINT,
            # Fresh adsorbent puts this point on the axis; draw it whole, not half.
            cliponaxis=False,
            hovertemplate=_hover("Start", c_unit, q_unit),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[c_eq],
            y=[q_eq],
            mode="markers",
            name=answer_label,
            marker=ANSWER_POINT,
            hovertemplate=_hover(answer_label, c_unit, q_unit),
        )
    )
    # The label sits to the right, in the gap that opens between the two lines.
    fig.add_annotation(
        x=c_eq,
        y=q_eq,
        text=f"{answer_label}<br>c = {c_eq:.4g} {c_unit}<br>q = {q_eq:.4g} {q_unit}",
        align="left",
        ax=75,
        ay=0,
        xanchor="left",
        arrowcolor=EQUIPMENT_COLOR,
        arrowwidth=1,
        arrowhead=0,
    )

    # A very steep operating line would stretch the axis and flatten the
    # isotherm, so the q axis follows the isotherm and the marked points.
    q_top = 1.25 * max(float(isotherm(c_F)), q_eq, q_F)
    _style_chart(fig, f"Fluid concentration c ({c_unit})", f"Loading q ({q_unit})", 440)
    fig.update_xaxes(range=[0, c_max])
    fig.update_yaxes(range=[0, q_top])
    return fig


def fit_plot(c, q, curves, c_unit, q_unit):
    """Measured equilibrium points with one fitted isotherm curve per model.

    Args:
        c: Measured equilibrium concentrations.
        q: Measured equilibrium loadings.
        curves: List of (model name, function of c), one per fitted isotherm.
        c_unit: Concentration unit as text.
        q_unit: Loading unit as text.
    """
    c_line = np.linspace(0.0, 1.1 * float(np.max(c)), 300)
    fig = go.Figure()
    for name, func in curves:
        color, dash = MODEL_STYLE[name]
        fig.add_trace(
            go.Scatter(
                x=c_line,
                y=func(c_line),
                mode="lines",
                name=f"{name} fit",
                line=dict(color=color, width=2.5, dash=dash),
                hovertemplate=_hover(f"{name} fit", c_unit, q_unit),
            )
        )
    fig.add_trace(
        go.Scatter(
            x=c,
            y=q,
            mode="markers",
            name="Measured",
            marker=dict(size=10, color="#52514e"),
            # Points at very low c sit on the axis; draw them whole.
            cliponaxis=False,
            hovertemplate=_hover("Measured", c_unit, q_unit),
        )
    )
    _style_chart(fig, f"Fluid concentration c ({c_unit})", f"Loading q ({q_unit})", 420)
    fig.update_xaxes(range=[0, float(c_line[-1])])
    fig.update_yaxes(rangemode="tozero")
    return fig
