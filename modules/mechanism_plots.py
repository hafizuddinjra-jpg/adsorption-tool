"""Plotly figures for the Mechanism page.

Schematics are drawn with Plotly shapes on hidden axes, so their positions are
plain drawing coordinates, not engineering units. The charts use real units.
"""

import numpy as np
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

# One colour per material, used in all three tabs and by the batch charts in
# modules/batch_plots.py. Both pass the colour-blind and contrast checks on light
# and dark backgrounds.
FLUID_COLOR = "#2a78d6"
ADSORBENT_COLOR = "#d95926"
EQUIPMENT_COLOR = "#898781"

# Fixed bed colour scale: pale means fresh, full adsorbent colour means saturated.
COLUMN_COLORSCALE = [[0.0, "#fbe4d8"], [1.0, ADSORBENT_COLOR]]

# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------


def _schematic_canvas(x_range, y_range, height):
    """Create an empty figure with hidden axes for drawing a diagram on."""
    fig = go.Figure()
    fig.update_layout(
        height=height,
        margin=dict(l=0, r=0, t=10, b=0),
        showlegend=False,
        dragmode=False,
    )
    fig.update_xaxes(visible=False, range=x_range, fixedrange=True)
    fig.update_yaxes(visible=False, range=y_range, fixedrange=True)
    return fig


def _arrow(fig, start, end, color, width=3):
    """Draw a flow arrow from start (x, y) to end (x, y)."""
    fig.add_annotation(
        x=end[0],
        y=end[1],
        ax=start[0],
        ay=start[1],
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        text="",
        showarrow=True,
        arrowhead=3,
        arrowsize=1.1,
        arrowwidth=width,
        arrowcolor=color,
    )


def _bed_color(loading):
    """Colour on the fixed bed scale, for a loading from 0 (fresh) to 1 (saturated)."""
    return sample_colorscale(COLUMN_COLORSCALE, [loading])[0]


def _label(fig, x, y, text, size=13, **kwargs):
    """Place plain text on a diagram. Colour follows the page theme."""
    fig.add_annotation(
        x=x, y=y, text=text, showarrow=False, font=dict(size=size), **kwargs
    )


# ---------------------------------------------------------------------------
# Tab 1: stirred tank
# ---------------------------------------------------------------------------


def stirred_tank_schematic():
    """Diagram of a stirred tank followed by a filter."""
    fig = _schematic_canvas([0, 13], [-0.2, 6.4], 400)

    # Tank walls and the solution inside. The top is left open.
    fig.add_shape(
        type="rect",
        x0=3.2,
        x1=6.8,
        y0=0.8,
        y1=3.9,
        fillcolor=FLUID_COLOR,
        opacity=0.15,
        line_width=0,
    )
    fig.add_shape(
        type="path",
        path="M 3.2 4.6 L 3.2 0.8 L 6.8 0.8 L 6.8 4.6",
        line=dict(color=EQUIPMENT_COLOR, width=3),
    )

    # Stirrer: motor, shaft and two paddle blades.
    fig.add_shape(
        type="rect",
        x0=4.6,
        x1=5.4,
        y0=5.2,
        y1=5.8,
        fillcolor=EQUIPMENT_COLOR,
        line_width=0,
    )
    fig.add_shape(
        type="line",
        x0=5,
        x1=5,
        y0=1.7,
        y1=5.2,
        line=dict(color=EQUIPMENT_COLOR, width=3),
    )
    for x0, x1 in [(4.1, 4.95), (5.05, 5.9)]:
        fig.add_shape(
            type="circle",
            x0=x0,
            x1=x1,
            y0=1.55,
            y1=1.85,
            fillcolor=EQUIPMENT_COLOR,
            line_width=0,
        )

    # Adsorbent particles suspended in the solution. The fixed seed keeps them
    # in the same place every time the page redraws.
    rng = np.random.default_rng(7)
    fig.add_trace(
        go.Scatter(
            x=rng.uniform(3.5, 6.5, 26),
            y=rng.uniform(1.05, 3.65, 26),
            mode="markers",
            marker=dict(size=9, color=ADSORBENT_COLOR),
            hoverinfo="skip",
        )
    )

    # Streams in and out of the tank.
    _arrow(fig, (0.4, 3.3), (3.1, 3.3), FLUID_COLOR)
    _label(fig, 1.7, 4.0, "Solution in<br>S (L), c<sub>F</sub> (mg/L)")
    _arrow(fig, (6.2, 6.0), (6.2, 4.0), ADSORBENT_COLOR)
    _label(fig, 6.5, 5.5, "Adsorbent added<br>M (g), q<sub>F</sub> (mg/g)", xanchor="left")

    # After equilibrium the slurry goes to a filter, which splits the two phases.
    _arrow(fig, (6.8, 1.4), (8.9, 1.4), EQUIPMENT_COLOR)
    _label(fig, 7.85, 2.0, "Slurry at<br>equilibrium", size=12)
    fig.add_shape(
        type="rect",
        x0=8.9,
        x1=10.7,
        y0=0.7,
        y1=2.1,
        fillcolor="rgba(137, 135, 129, 0.15)",
        line=dict(color=EQUIPMENT_COLOR, width=2),
    )
    _label(fig, 9.8, 1.4, "Filter")
    _arrow(fig, (10.7, 1.8), (12.9, 1.8), FLUID_COLOR)
    _label(fig, 11.8, 2.5, "Treated solution<br>c (mg/L)")
    _arrow(fig, (10.7, 1.0), (12.9, 1.0), ADSORBENT_COLOR)
    _label(fig, 11.8, 0.3, "Spent adsorbent<br>q (mg/g)")
    return fig


# ---------------------------------------------------------------------------
# Tab 2: continuous countercurrent
# ---------------------------------------------------------------------------


def countercurrent_schematic(n_stages):
    """Row of stages with fluid flowing right and adsorbent flowing left.

    Args:
        n_stages: Number of stages to draw.
    """
    stage_width, stage_gap = 1.6, 0.9
    row_width = n_stages * stage_width + (n_stages - 1) * stage_gap
    lefts = 5.8 - row_width / 2 + np.arange(n_stages) * (stage_width + stage_gap)
    rights = lefts + stage_width
    centers = lefts + stage_width / 2

    x_in, x_out = -2.6, 14.2  # where the pipes start and end
    fluid_y, adsorbent_y = 0.45, -0.45
    fig = _schematic_canvas([-3.0, 14.6], [-2.1, 2.1], 300)

    for i in range(n_stages):
        fig.add_shape(
            type="rect",
            x0=lefts[i],
            x1=rights[i],
            y0=-1,
            y1=1,
            fillcolor="rgba(137, 135, 129, 0.15)",
            line=dict(color=EQUIPMENT_COLOR, width=2),
        )
        _label(fig, centers[i], 1.3, f"Stage {i + 1}")

    # Pipe sections: before the first stage, between stages, after the last.
    starts = np.concatenate(([x_in], rights))
    ends = np.concatenate((lefts, [x_out]))
    for start, end in zip(starts, ends):
        _arrow(fig, (start, fluid_y), (end, fluid_y), FLUID_COLOR)
        _arrow(fig, (end, adsorbent_y), (start, adsorbent_y), ADSORBENT_COLOR)

    _label(fig, -1.5, 1.15, "Feed<br>c<sub>F</sub> (mg/L)", size=12)
    _label(fig, 13.1, 1.15, "Treated fluid<br>c<sub>out</sub> (mg/L)", size=12)
    _label(fig, 13.1, -1.15, "Fresh adsorbent<br>q<sub>in</sub> (mg/g)", size=12)
    _label(fig, -1.5, -1.15, "Spent adsorbent<br>q<sub>out</sub> (mg/g)", size=12)
    return fig


# ---------------------------------------------------------------------------
# Tab 3: fixed bed
# ---------------------------------------------------------------------------


def fixed_bed_schematic():
    """Diagram of a packed column with its saturated, MTZ and fresh zones."""
    fig = _schematic_canvas([0, 12], [0, 8], 440)
    left, right, top, bottom = 3.4, 5.2, 6.9, 1.1
    mtz_top, mtz_bottom = 5.1, 3.1

    def fill_zone(lower, upper, loading):
        # The outline matches the fill so no gaps show between the bands.
        color = _bed_color(loading)
        fig.add_shape(
            type="rect",
            x0=left,
            x1=right,
            y0=lower,
            y1=upper,
            fillcolor=color,
            line=dict(color=color, width=1),
        )

    # The colours match the column in the demo, on either page theme.
    fill_zone(mtz_top, top, 1.0)
    fill_zone(bottom, mtz_bottom, 0.0)

    # Thin bands fade from saturated to fresh across the MTZ.
    n_bands = 30
    edges = np.linspace(mtz_top, mtz_bottom, n_bands + 1)
    for i, (upper, lower) in enumerate(zip(edges[:-1], edges[1:])):
        fill_zone(lower, upper, 1.0 - (i + 0.5) / n_bands)

    fig.add_shape(
        type="rect",
        x0=left,
        x1=right,
        y0=bottom,
        y1=top,
        line=dict(color=EQUIPMENT_COLOR, width=3),
    )

    # Flow through the column.
    middle = (left + right) / 2
    _arrow(fig, (middle, 7.9), (middle, 7.0), FLUID_COLOR)
    _label(fig, middle + 0.3, 7.5, "Feed in, c<sub>0</sub> (mg/L)", xanchor="left")
    _arrow(fig, (middle, 1.0), (middle, 0.1), FLUID_COLOR)
    _label(fig, middle + 0.3, 0.5, "Outlet, c (mg/L)", xanchor="left")

    # Zone names beside the column.
    _label(fig, 5.5, 6.0, "<b>Saturated zone</b><br>adsorbent is full", xanchor="left")
    _label(fig, 5.5, 4.1, "<b>Mass transfer zone (MTZ)</b><br>adsorption happens here", xanchor="left")
    _label(fig, 5.5, 2.1, "<b>Fresh zone</b><br>adsorbent is still empty", xanchor="left")

    # MTZ direction and total height, to the left of the column.
    _arrow(fig, (2.9, 5.0), (2.9, 3.2), EQUIPMENT_COLOR, width=2)
    _label(fig, 2.7, 4.1, "MTZ moves<br>down", xanchor="right", size=12)
    height_middle = (top + bottom) / 2
    _arrow(fig, (0.9, height_middle), (0.9, top), EQUIPMENT_COLOR, width=1)
    _arrow(fig, (0.9, height_middle), (0.9, bottom), EQUIPMENT_COLOR, width=1)
    _label(fig, 1.0, 2.0, "H<sub>T</sub> (cm)", xanchor="left", size=12)
    return fig
