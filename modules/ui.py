"""Shared look for every page: design tokens, global CSS and small HTML blocks.

The style is minimal Swiss: a clean grid, hairline borders, high contrast and the
Inter typeface, chosen with the UI UX Pro Max design-system search. The hero and
the card grid are adapted from two 21st.dev components, "Feature Hero" and
"Feature Grid Spotlight Cards", whose corner crosshair marks echo engineering
drawings.

Streamlit gives every keyed container a CSS class ``st-key-<key>``, which is how
the styles below reach the cards, panels and figures built in the pages.
"""

import html
import math

import streamlit as st

CSS = """
<style>
:root {
  --ads-ink: #0F172A;          /* headings and body text */
  --ads-muted: #475569;        /* secondary text, 7:1 on white */
  --ads-subtle: #64748B;       /* captions, 4.8:1 on white */
  --ads-line: #E2E8F0;         /* hairline borders */
  --ads-line-strong: #CBD5E1;  /* crosshair marks and hover borders */
  --ads-surface: #F8FAFC;      /* panels behind figures and equations */
  --ads-primary: #1A73E8;
  --ads-primary-ink: #1557B0;  /* primary text on the pale tint, 6:1 */
  --ads-primary-tint: #EAF3FF;
  --ads-radius: 12px;
}

/* Page width and rhythm */
/* Extra top space so the first line clears the top navigation bar */
[data-testid="stMainBlockContainer"] { max-width: 1180px; padding-top: 5.5rem !important; padding-bottom: 3rem; }
[data-testid="stMarkdownContainer"] h4 { font-size: 1.05rem; font-weight: 600; letter-spacing: -0.01em; color: var(--ads-ink); }

/* Eyebrow label: small uppercase pill above a heading */
.ads-eyebrow {
  display: inline-block; padding: 0.3rem 0.75rem; border-radius: 999px;
  background: var(--ads-primary-tint); color: var(--ads-primary-ink);
  font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;
}
/* text-wrap: balance evens out line lengths, so no word is left alone on a line */
.ads-title { margin: 0.9rem 0 0.6rem; color: var(--ads-ink); font-weight: 700; letter-spacing: -0.025em; line-height: 1.1; text-wrap: balance; }
.ads-title-xl { font-size: clamp(2.1rem, 4.6vw, 3.4rem); }
.ads-title-lg { font-size: clamp(1.7rem, 3vw, 2.3rem); }
.ads-title-md { font-size: clamp(1.4rem, 2.2vw, 1.75rem); }
.ads-lead { margin: 0; max-width: 46rem; color: var(--ads-muted); font-size: 1.075rem; line-height: 1.65; }
.ads-center { text-align: center; }
.ads-center .ads-lead { margin-left: auto; margin-right: auto; }

/* Icons from the Material Symbols font that Streamlit already ships */
.ads-icon {
  font-family: "Material Symbols Rounded"; font-weight: normal; font-style: normal;
  font-size: 22px; line-height: 1; letter-spacing: normal; text-transform: none;
  white-space: nowrap; direction: ltr; font-feature-settings: "liga"; -webkit-font-smoothing: antialiased;
}
.ads-icon-tile {
  display: inline-flex; align-items: center; justify-content: center;
  width: 44px; height: 44px; border-radius: 10px;
  background: var(--ads-primary-tint); color: var(--ads-primary);
}

/* Status badges with a dot, so status never depends on colour alone */
.ads-badge {
  display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.2rem 0.65rem;
  border-radius: 999px; font-size: 0.78rem; font-weight: 600;
}
.ads-badge::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.ads-badge-ready { background: #DCFCE7; color: #166534; }
.ads-badge-soon { background: #F1F5F9; color: #475569; }

/* Hero: diagonal hairlines fading into a pale blue wash */
.st-key-hero {
  padding: 4.5rem 1.5rem 3.5rem; border: 1px solid var(--ads-line); border-radius: 20px;
  background:
    repeating-linear-gradient(135deg, rgba(15, 23, 42, 0.035) 0 1px, transparent 1px 14px),
    linear-gradient(180deg, #FFFFFF 0%, #FFFFFF 35%, #EAF3FF 100%);
}

/* Primary call to action (a page link styled as a button) */
.st-key-hero-cta [data-testid="stPageLink"] a {
  min-height: 46px; padding: 0.7rem 1.35rem; border-radius: 10px;
  background: var(--ads-primary); box-shadow: 0 8px 20px -10px rgba(26, 115, 232, 0.7);
  transition: background-color 200ms ease, transform 200ms ease;
}
.st-key-hero-cta [data-testid="stPageLink"] a,
.st-key-hero-cta [data-testid="stPageLink"] a * { color: #FFFFFF !important; font-weight: 600; }
.st-key-hero-cta [data-testid="stPageLink"] a:hover { background: var(--ads-primary-ink); transform: translateY(-1px); }

/* Cards with hairline borders and crosshair marks on two corners */
[class*="st-key-card-"] {
  position: relative; overflow: visible; padding: 1.6rem 1.5rem 1.35rem;
  border: 1px solid var(--ads-line); border-radius: 4px; background: #FFFFFF;
  transition: border-color 200ms ease, box-shadow 200ms ease;
}
[class*="st-key-card-"]:hover { border-color: var(--ads-line-strong); box-shadow: 0 12px 30px -20px rgba(15, 23, 42, 0.35); }
[class*="st-key-card-"]::before,
[class*="st-key-card-"]::after {
  content: ""; position: absolute; width: 13px; height: 13px; pointer-events: none;
  background:
    linear-gradient(var(--ads-line-strong), var(--ads-line-strong)) center / 1px 100% no-repeat,
    linear-gradient(var(--ads-line-strong), var(--ads-line-strong)) center / 100% 1px no-repeat;
}
[class*="st-key-card-"]::before { top: -7px; left: -7px; }
[class*="st-key-card-"]::after { bottom: -7px; right: -7px; }
/* Cards in a row of columns grow to the height of the tallest one. Each card's
   wrapper stops at its content height by default, so let it fill the column. */
[data-testid="stColumn"] [data-testid="stLayoutWrapper"]:has(> [class*="st-key-card-"]) { flex: 1 1 auto; }
.ads-card-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.1rem; }
.ads-card-kicker { color: var(--ads-subtle); font-size: 0.8rem; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; }
.ads-card-title { margin: 0.25rem 0 0.5rem; color: var(--ads-ink); font-size: 1.2rem; font-weight: 650; letter-spacing: -0.015em; }
.ads-card-text { margin: 0; color: var(--ads-muted); font-size: 0.97rem; line-height: 1.6; }

/* Text link inside a card */
[class*="st-key-card-"] [data-testid="stPageLink"] a { padding-left: 0; }
[class*="st-key-card-"] [data-testid="stPageLink"] a,
[class*="st-key-card-"] [data-testid="stPageLink"] a * { color: var(--ads-primary-ink) !important; font-weight: 600; }

/* Key terms grid on the Mechanism page */
.ads-terms { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 0; margin-top: 1.75rem;
  border-top: 1px solid var(--ads-line); border-left: 1px solid var(--ads-line); }
.ads-term { padding: 1.15rem 1.25rem 1.25rem; border-right: 1px solid var(--ads-line); border-bottom: 1px solid var(--ads-line); }
.ads-term-symbol { display: inline-block; min-width: 1.6rem; margin-bottom: 0.55rem; padding: 0.1rem 0.45rem; border-radius: 6px;
  background: var(--ads-primary-tint); color: var(--ads-primary-ink); font-size: 0.8rem; font-weight: 700; text-align: center; }
.ads-term-name { margin: 0 0 0.3rem; color: var(--ads-ink); font-weight: 650; }
.ads-term-text { margin: 0; color: var(--ads-muted); font-size: 0.93rem; line-height: 1.55; }

/* Tabs as a clean underlined bar with 44px targets. ARIA roles are used as
   selectors because Streamlit has changed the tab component between versions. */
[data-testid="stTabs"] [role="tablist"] { gap: 0.25rem; border-bottom: 1px solid var(--ads-line); }
[data-testid="stTabs"] [role="tab"] { min-height: 46px; padding: 0 1.1rem; }
[data-testid="stTabs"] [role="tab"] p { font-size: 0.98rem; font-weight: 600; color: var(--ads-muted); }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: var(--ads-primary-ink); }
[data-testid="stTabs"] [role="tabpanel"] { padding-top: 1.75rem; }

/* Figure panels and equation panels */
[class*="st-key-figure-"] { padding: 0.5rem; border: 1px solid var(--ads-line); border-radius: var(--ads-radius); background: var(--ads-surface); }
[class*="st-key-panel-"] { padding: 1.5rem 1.75rem 1rem; border: 1px solid var(--ads-line); border-radius: var(--ads-radius); background: var(--ads-surface); }

/* Input forms: white boxes, so the pale input fields keep their contrast */
[class*="st-key-form-"] { padding: 1.4rem 1.5rem 1.1rem; border: 1px solid var(--ads-line); border-radius: var(--ads-radius); background: #FFFFFF; }

/* "?" headers that open the step-by-step working when clicked */
[data-testid="stExpander"] details { border: 1px solid var(--ads-line); border-radius: var(--ads-radius); background: var(--ads-surface); }
[data-testid="stExpander"] summary { min-height: 52px; padding: 0.75rem 1.25rem; }
[data-testid="stExpander"] summary p { font-size: 1rem; font-weight: 600; color: var(--ads-ink); }
[data-testid="stExpander"] summary:hover p { color: var(--ads-primary-ink); }
[data-testid="stExpander"] summary [data-testid="stExpanderIcon"] { color: var(--ads-primary); font-size: 1.5rem; }

/* Result numbers */
[data-testid="stMetric"] { background: #FFFFFF; }
[data-testid="stMetricLabel"] p { color: var(--ads-muted); font-weight: 600; }
[data-testid="stMetricValue"] { color: var(--ads-ink); font-size: 1.35rem; font-weight: 700; letter-spacing: -0.02em; }

/* Comparison table */
[data-testid="stTable"] table { border-collapse: collapse; }
[data-testid="stTable"] th { background: var(--ads-surface); color: var(--ads-ink); font-weight: 600; }
[data-testid="stTable"] td, [data-testid="stTable"] th { padding: 0.8rem 0.9rem; line-height: 1.5; vertical-align: top; }

/* Footer */
.ads-footer { margin-top: 3.5rem; padding-top: 1.25rem; border-top: 1px solid var(--ads-line);
  color: var(--ads-subtle); font-size: 0.85rem; display: flex; flex-wrap: wrap; gap: 0.5rem 1.5rem; justify-content: space-between; }

/* Visible keyboard focus everywhere we restyled a link */
[data-testid="stPageLink"] a:focus-visible { outline: 3px solid var(--ads-primary); outline-offset: 3px; }

@media (prefers-reduced-motion: reduce) {
  [class*="st-key-card-"], .st-key-hero-cta [data-testid="stPageLink"] a { transition: none; }
  .st-key-hero-cta [data-testid="stPageLink"] a:hover { transform: none; }
}
</style>
"""


def inject_css():
    """Add the shared stylesheet. Called once per run from app.py."""
    st.html(CSS)


def icon_tile(name):
    """HTML for a Material Symbols icon in a pale tile. Decorative, so hidden from screen readers."""
    return (
        '<span class="ads-icon-tile" aria-hidden="true">'
        f'<span class="ads-icon">{html.escape(name)}</span></span>'
    )


def badge(text, ready):
    """HTML for a status badge, green for available and grey for coming soon."""
    tone = "ads-badge-ready" if ready else "ads-badge-soon"
    return f'<span class="ads-badge {tone}">{html.escape(text)}</span>'


def heading(eyebrow, title, lead=None, size="lg", center=False):
    """Eyebrow label, title and optional lead paragraph, as one HTML block."""
    lead_html = f'<p class="ads-lead">{html.escape(lead)}</p>' if lead else ""
    return (
        f'<div class="{"ads-center" if center else ""}">'
        f'<span class="ads-eyebrow">{html.escape(eyebrow)}</span>'
        f'<h2 class="ads-title ads-title-{size}">{html.escape(title)}</h2>'
        f"{lead_html}</div>"
    )


def show_chart(fig, key):
    """Draw a Plotly figure at full width inside a pale panel.

    Keys keep charts separate across tabs. The Plotly toolbar is hidden, since
    the charts are for reading, and hover still shows the values.
    """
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
        st.plotly_chart(fig, width="stretch", key=key, config={"displayModeBar": False})


def _significant(x, sig):
    """Mantissa text and power of ten for x, rounded to sig significant figures.

    The power is None when the number reads well without one (0.0001 to 999999).
    Trailing zeros are dropped, so 1.400 shows as 1.4.
    """
    if x == 0 or not math.isfinite(x):
        return f"{x:g}", None
    exponent = math.floor(math.log10(abs(x)))
    if -4 <= exponent < 6:
        text = f"{x:.{max(sig - 1 - exponent, 0)}f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text, None
    mantissa, power = f"{x:.{sig - 1}e}".split("e")
    if "." in mantissa:
        mantissa = mantissa.rstrip("0").rstrip(".")
    return mantissa, int(power)


def fmt_number(x, sig=4):
    """A number as plain text with sig significant figures, such as 0.06243 or 2.5e-07."""
    mantissa, power = _significant(x, sig)
    return mantissa if power is None else f"{mantissa}e{power}"


def latex_number(x, sig=4):
    """A number for st.latex with sig significant figures, such as 2.5 \\times 10^{-7}."""
    mantissa, power = _significant(x, sig)
    return mantissa if power is None else rf"{mantissa} \times 10^{{{power}}}"


def footer():
    """A quiet footer line shared by every page."""
    st.html(
        '<footer class="ads-footer">'
        "<span>Adsorption Learning Tool</span>"
        "<span>Chemical engineering · Separation processes</span>"
        "</footer>"
    )
