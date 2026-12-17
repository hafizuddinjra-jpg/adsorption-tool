"""Batch Adsorption Calculation: single-stage batch problems, worked step by step.

Three tools share one isotherm, chosen at the top of the page:
    Find the equilibrium       a known batch, as in Geankoplis Example 12.2-1
    Find the adsorbent needed  works backwards from a target removal
    Fit an isotherm to data    constants from lab results, as in Example 12.1-1

The maths is in modules/isotherms.py, the charts in modules/batch_plots.py and
the shared styling in modules/ui.py.
"""

import math

import pandas as pd
import streamlit as st

from modules.batch_plots import equilibrium_plot, fit_plot
from modules.isotherms import (
    adsorbent_for_target,
    fit_freundlich,
    fit_langmuir,
    fit_linear,
    freundlich,
    langmuir,
    linear,
    percent_removal,
    r_squared,
    solve_batch_equilibrium,
    validate_batch_inputs,
    validate_isotherm_data,
)
from modules.ui import fmt_number, show_chart
from modules.ui import latex_number as tex

# ---------------------------------------------------------------------------
# Units and starting values
# ---------------------------------------------------------------------------

# Any consistent set of units works in the balance, because S*c and M*q are both
# a mass of solute. Students can work in the textbook's units or the lab's.
UNITS = {
    "textbook": {
        "label": "Textbook: kg/m³, kg/kg, m³, kg",
        "c": "kg/m³",
        "q": "kg/kg",
        "S": "m³",
        "M": "kg",
        "K_lin": "m³/kg",
        "tex": {
            "c": r"\mathrm{kg/m^3}",
            "q": r"\mathrm{kg/kg}",
            "S": r"\mathrm{m^3}",
            "M": r"\mathrm{kg}",
            "mass": r"\mathrm{kg}",
            "K_lin": r"\mathrm{m^3/kg}",
        },
    },
    "lab": {
        "label": "Laboratory: mg/L, mg/g, L, g",
        "c": "mg/L",
        "q": "mg/g",
        "S": "L",
        "M": "g",
        "K_lin": "L/g",
        "tex": {
            "c": r"\mathrm{mg/L}",
            "q": r"\mathrm{mg/g}",
            "S": r"\mathrm{L}",
            "M": r"\mathrm{g}",
            "mass": r"\mathrm{mg}",
            "K_lin": r"\mathrm{L/g}",
        },
    },
}

# Phenol on activated carbon, Geankoplis Example 12.1-1: q = 0.199 c^0.229 with c
# in kg/m³ and q in kg/kg. In mg/L and mg/g both c and q are 1000 times larger,
# so K becomes 0.199 * 1000^(1 - 0.229).
PHENOL_K = 0.199
PHENOL_N = 0.229
PHENOL_K_LAB = round(PHENOL_K * 1000 ** (1 - PHENOL_N), 2)

# The equilibrium data behind that isotherm (c in kg/m³, q in kg/kg).
PHENOL_DATA_C = [0.322, 0.117, 0.039, 0.0061, 0.0011]
PHENOL_DATA_Q = [0.150, 0.122, 0.094, 0.059, 0.045]
DATA_SCALE = {"textbook": 1.0, "lab": 1000.0}

# Starting value of every number box, per unit system. The batch values are
# Example 12.2-1: 1 m³ of wastewater at 0.21 kg/m³ with 1.40 kg of fresh carbon.
# The lab set is the same batch scaled to 1 L in a flask. The linear and Langmuir
# constants are illustrative values of a similar size.
DEFAULTS = {
    "textbook": {
        "K_lin": 0.5,
        "K_f": PHENOL_K,
        "n_f": PHENOL_N,
        "q0": 0.15,
        "K_L": 0.02,
        "eq_cF": 0.21,
        "eq_S": 1.0,
        "eq_M": 1.40,
        "eq_qF": 0.0,
        "tg_cF": 0.21,
        "tg_S": 1.0,
        "tg_qF": 0.0,
        "tg_R": 90.0,
        "tg_c": 0.021,
    },
    "lab": {
        "K_lin": 0.5,
        "K_f": PHENOL_K_LAB,
        "n_f": PHENOL_N,
        "q0": 150.0,
        "K_L": 20.0,
        "eq_cF": 210.0,
        "eq_S": 1.0,
        "eq_M": 1.4,
        "eq_qF": 0.0,
        "tg_cF": 210.0,
        "tg_S": 1.0,
        "tg_qF": 0.0,
        "tg_R": 90.0,
        "tg_c": 21.0,
    },
}

ISOTHERMS = ["Linear", "Freundlich", "Langmuir"]
TARGET_LABELS = {"removal": "Percent removal", "concentration": "Final concentration"}

# Which number box each fitted constant goes into when sent to the calculators.
FIT_PARAM_KEYS = {
    "Linear": {"K": "K_lin"},
    "Freundlich": {"K": "K_f", "n": "n_f"},
    "Langmuir": {"q0": "q0", "K": "K_L"},
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def number_input(label, name, units, help=None, max_value=None):
    """A number box that keeps its own value for each unit system.

    The value lives in st.session_state under "<units>_<name>", starting at
    DEFAULTS. The step is a tenth of the starting value's order of magnitude.
    """
    key = f"{units}_{name}"
    default = DEFAULTS[units][name]
    st.session_state.setdefault(key, default)
    step = 10.0 ** (math.floor(math.log10(default)) - 1) if default > 0 else 0.01
    return st.number_input(
        label,
        key=key,
        min_value=0.0,
        max_value=max_value,
        step=step,
        format="%g",
        help=help,
    )


def isotherm_function(model, params):
    """The isotherm as a function of c, for the given constants."""
    if model == "Linear":
        return lambda c: linear(c, params["K"])
    if model == "Freundlich":
        return lambda c: freundlich(c, params["K"], params["n"])
    return lambda c: langmuir(c, params["q0"], params["K"])


def isotherm_latex(model, params):
    """The isotherm with its numbers, for st.latex."""
    if model == "Linear":
        return rf"q = {tex(params['K'])}\,c"
    if model == "Freundlich":
        return rf"q = {tex(params['K'])}\,c^{{{tex(params['n'])}}}"
    return rf"q = \frac{{{tex(params['q0'])}\,c}}{{{tex(params['K'])} + c}}"


def isotherm_text(model, params):
    """The isotherm with its numbers, as plain text for a table."""
    if model == "Linear":
        return f"q = {fmt_number(params['K'])} c"
    if model == "Freundlich":
        return f"q = {fmt_number(params['K'])} c^{fmt_number(params['n'])}"
    return f"q = {fmt_number(params['q0'])} c / ({fmt_number(params['K'])} + c)"


def isotherm_inputs(model, units):
    """Number boxes for the chosen isotherm's constants.

    Returns:
        The isotherm function, its LaTeX, and a list of problems with the constants.
    """
    unit = UNITS[units]
    left, right = st.columns(2)
    problems = []
    if model == "Linear":
        with left:
            K = number_input(
                f"$K$ ({unit['K_lin']})", "K_lin", units, help="Slope of the straight line q = Kc."
            )
        params = {"K": K}
        if K <= 0:
            problems.append("The linear constant K must be above 0.")
    elif model == "Freundlich":
        with left:
            K = number_input(
                "$K$",
                "K_f",
                units,
                help=f"The loading q in {unit['q']} when c = 1 {unit['c']}.",
            )
        with right:
            n = number_input(
                "$n$ (dimensionless)",
                "n_f",
                units,
                help="Below 1 means a favourable isotherm, which is steep at low c.",
            )
        params = {"K": K, "n": n}
        if K <= 0:
            problems.append("The Freundlich constant K must be above 0.")
        if n <= 0:
            problems.append("The Freundlich exponent n must be above 0.")
    else:
        with left:
            q0 = number_input(
                f"$q_0$ ({unit['q']})", "q0", units, help="Maximum loading, when the surface is full."
            )
        with right:
            K = number_input(
                f"$K$ ({unit['c']})",
                "K_L",
                units,
                help="The concentration at which q is half of q₀.",
            )
        params = {"q0": q0, "K": K}
        if q0 <= 0:
            problems.append("The Langmuir maximum loading q₀ must be above 0.")
        if K <= 0:
            problems.append("The Langmuir constant K must be above 0.")
    return isotherm_function(model, params), isotherm_latex(model, params), problems


def show_problems(problems):
    """One red message per input problem."""
    for problem in problems:
        st.error(problem, icon=":material/error:")


def show_steps(key, steps):
    """Numbered worked steps, hidden behind a "?" header until the student opens it.

    Students try the question first, then click to check their working. Each
    step is (title, text, equations). The key names the tool, for reading code.
    """
    with st.expander(
        "How is this calculated? Show the step-by-step working", icon=":material/help:"
    ):
        for number, (title, text, equations) in enumerate(steps, start=1):
            st.markdown(f"**Step {number}. {title}.** {text}")
            for equation in equations:
                st.latex(equation)


def use_fitted_constants(units, model, params):
    """Button callback: copy fitted constants into the isotherm set-up.

    Callbacks run before the page reruns, so the number boxes show the new
    values straight away. Values are rounded to 4 significant figures.
    """
    st.session_state["iso_type"] = model
    for param, name in FIT_PARAM_KEYS[model].items():
        st.session_state[f"{units}_{name}"] = float(fmt_number(params[param]))
    st.session_state["fit_applied"] = model


# ---------------------------------------------------------------------------
# Tool 1: find the equilibrium
# ---------------------------------------------------------------------------


def equilibrium_tool(units, isotherm, iso_tex, iso_problems):
    """Final c, q and removal for a known batch, as in Geankoplis Example 12.2-1."""
    unit = UNITS[units]
    tu = unit["tex"]
    inputs, results = st.columns([1, 2], gap="large")
    with inputs, st.container(key="form-equilibrium"):
        st.markdown("#### The batch")
        c_F = number_input(f"Feed concentration $c_F$ ({unit['c']})", "eq_cF", units)
        S = number_input(f"Solution volume $S$ ({unit['S']})", "eq_S", units)
        M = number_input(f"Adsorbent mass $M$ ({unit['M']})", "eq_M", units)
        q_F = number_input(
            f"Initial loading $q_F$ ({unit['q']})", "eq_qF", units, help="0 for fresh adsorbent."
        )

    problems = iso_problems + validate_batch_inputs(c_F, S, M, q_F)
    if problems:
        with results:
            show_problems(problems)
        return

    c, q = solve_batch_equilibrium(c_F, S, M, isotherm, q_F)
    removal = percent_removal(c_F, c)
    with results:
        first, second, third = st.columns(3)
        first.metric("Final concentration, c", f"{fmt_number(c)} {unit['c']}", border=True)
        second.metric("Final loading, q", f"{fmt_number(q)} {unit['q']}", border=True)
        third.metric("Solute removed", f"{removal:.1f}%", border=True)
        if removal < 0:
            st.warning(
                "The removal is negative: solute moved from the solid into the fluid. "
                "The starting loading q_F is above equilibrium with the feed, so the "
                "adsorbent gives some solute back.",
                icon=":material/warning:",
            )
        show_chart(
            equilibrium_plot(c_F, S, M, isotherm, c, q, unit["c"], unit["q"], q_F),
            key="chart-equilibrium",
        )

    slope = S / M
    intercept = q_F + slope * c_F
    iso_rhs = iso_tex.split("=", 1)[1]
    st.space("small")
    show_steps(
        "equilibrium",
        [
            (
                "Material balance",
                "The solute in the fluid and on the solid is the same before and after mixing.",
                [r"q_F M + c_F S = q M + c S"],
            ),
            (
                "Operating line",
                "Rearrange the balance for $q$. Every point on this line conserves "
                "solute, and its slope is $-S/M$.",
                [
                    r"q = q_F + \frac{S}{M}\left(c_F - c\right)",
                    rf"q = {tex(q_F)} + \frac{{{tex(S)}}}{{{tex(M)}}}\left({tex(c_F)} - c\right)"
                    rf" = {tex(intercept)} - {tex(slope)}\,c",
                ],
            ),
            (
                "Isotherm",
                "At the end the fluid and solid are in equilibrium, so $c$ and $q$ "
                "also follow the isotherm.",
                [iso_tex],
            ),
            (
                "Solve the two together",
                "The answer is where the operating line crosses the isotherm, the "
                "white point on the chart. The textbook reads it from a graph; here "
                "it is solved numerically, so the last digit can differ.",
                [
                    rf"{iso_rhs} = {tex(intercept)} - {tex(slope)}\,c",
                    rf"c = {tex(c)}\ {tu['c']}, \qquad q = {tex(q)}\ {tu['q']}",
                ],
            ),
            (
                "Removal",
                "",
                [
                    rf"\text{{Removal}} = \frac{{c_F - c}}{{c_F}} \times 100"
                    rf" = \frac{{{tex(c_F)} - {tex(c)}}}{{{tex(c_F)}}} \times 100"
                    rf" = {removal:.1f}\,\%"
                ],
            ),
            (
                "Check the balance",
                "The solute lost by the fluid equals the solute gained by the solid.",
                [
                    rf"S\left(c_F - c\right) = {tex(S)}\left({tex(c_F)} - {tex(c)}\right)"
                    rf" = {tex(S * (c_F - c))}\ {tu['mass']}",
                    rf"M\left(q - q_F\right) = {tex(M)}\left({tex(q)} - {tex(q_F)}\right)"
                    rf" = {tex(M * (q - q_F))}\ {tu['mass']}",
                ],
            ),
        ],
    )


# ---------------------------------------------------------------------------
# Tool 2: find the adsorbent needed
# ---------------------------------------------------------------------------


def target_tool(units, isotherm, iso_tex, iso_problems):
    """Adsorbent mass that reaches a target removal or final concentration."""
    unit = UNITS[units]
    tu = unit["tex"]
    inputs, results = st.columns([1, 2], gap="large")
    with inputs, st.container(key="form-target"):
        st.markdown("#### The batch and the target")
        c_F = number_input(f"Feed concentration $c_F$ ({unit['c']})", "tg_cF", units)
        S = number_input(f"Solution volume $S$ ({unit['S']})", "tg_S", units)
        q_F = number_input(
            f"Initial loading $q_F$ ({unit['q']})", "tg_qF", units, help="0 for fresh adsorbent."
        )
        mode = st.radio(
            "Target",
            list(TARGET_LABELS),
            format_func=TARGET_LABELS.get,
            key="target_mode",
            horizontal=True,
        )
        if mode == "removal":
            removal = number_input("Removal wanted (%)", "tg_R", units, max_value=100.0)
            c_target = c_F * (1 - removal / 100)
        else:
            c_target = number_input(
                f"Final concentration wanted, $c$ ({unit['c']})", "tg_c", units
            )
            removal = percent_removal(c_F, c_target) if c_F > 0 else 0.0

    problems = list(iso_problems)
    if not problems:
        try:
            M, q_target = adsorbent_for_target(c_F, c_target, S, isotherm, q_F)
        except ValueError as error:
            problems.append(str(error))
    if problems:
        with results:
            show_problems(problems)
        return

    with results:
        first, second, third = st.columns(3)
        first.metric("Adsorbent needed, M", f"{fmt_number(M)} {unit['M']}", border=True)
        second.metric("Final loading, q", f"{fmt_number(q_target)} {unit['q']}", border=True)
        third.metric("Final concentration, c", f"{fmt_number(c_target)} {unit['c']}", border=True)
        show_chart(
            equilibrium_plot(
                c_F, S, M, isotherm, c_target, q_target, unit["c"], unit["q"], q_F,
                answer_label="Target",
            ),
            key="chart-target",
        )
        st.caption(
            "The operating line has to pass through the target point on the isotherm, "
            "and its slope, −S/M, fixes M. A higher removal moves that point down the "
            "isotherm, where the solid holds less solute per unit mass, so the "
            "adsorbent needed rises steeply."
        )

    if mode == "removal":
        first_step = (
            "Target concentration",
            "Turn the removal wanted into a final concentration.",
            [
                rf"c = c_F\left(1 - \frac{{\text{{Removal}}}}{{100}}\right)"
                rf" = {tex(c_F)}\left(1 - \frac{{{tex(removal)}}}{{100}}\right)"
                rf" = {tex(c_target)}\ {tu['c']}"
            ],
        )
    else:
        first_step = (
            "Target removal",
            "The final concentration is given, which sets the removal.",
            [
                rf"\text{{Removal}} = \frac{{c_F - c}}{{c_F}} \times 100"
                rf" = \frac{{{tex(c_F)} - {tex(c_target)}}}{{{tex(c_F)}}} \times 100"
                rf" = {removal:.1f}\,\%"
            ],
        )
    st.space("small")
    show_steps(
        "target",
        [
            first_step,
            (
                "Loading at the target",
                "At the end the solid is in equilibrium with the treated fluid, so its "
                "loading comes from the isotherm at the target $c$.",
                [
                    iso_tex,
                    rf"q = {tex(q_target)}\ {tu['q']} \quad \text{{at}}\ c = {tex(c_target)}\ {tu['c']}",
                ],
            ),
            (
                "Material balance, solved for M",
                "Rearrange the balance so that the unknown is the adsorbent mass.",
                [
                    r"q_F M + c_F S = q M + c S \;\;\Rightarrow\;\; M = \frac{S\left(c_F - c\right)}{q - q_F}",
                    rf"M = \frac{{{tex(S)}\left({tex(c_F)} - {tex(c_target)}\right)}}"
                    rf"{{{tex(q_target)} - {tex(q_F)}}} = {tex(M)}\ {tu['M']}",
                ],
            ),
        ],
    )


# ---------------------------------------------------------------------------
# Tool 3: fit an isotherm to data
# ---------------------------------------------------------------------------


def fit_tool(units):
    """Fit linear, Freundlich and Langmuir isotherms to equilibrium data."""
    unit = UNITS[units]
    tu = unit["tex"]
    c_col, q_col = f"c ({unit['c']})", f"q ({unit['q']})"
    scale = DATA_SCALE[units]
    start = pd.DataFrame(
        {
            c_col: [value * scale for value in PHENOL_DATA_C],
            q_col: [value * scale for value in PHENOL_DATA_Q],
        }
    )

    inputs, results = st.columns([1, 2], gap="large")
    with inputs, st.container(key="form-fit"):
        st.markdown("#### Equilibrium data")
        st.caption(
            "One row per flask at equilibrium. From a lab test, $q = V(c_0 - c)/m$. "
            "Add or delete rows as needed. Starting data: phenol on activated carbon "
            "(Geankoplis Example 12.1-1)."
        )
        data = st.data_editor(
            start,
            num_rows="dynamic",
            hide_index=True,
            width="stretch",
            key=f"{units}_fit_data",
        )

    clean = data.dropna()
    c = clean[c_col].to_numpy(dtype=float)
    q = clean[q_col].to_numpy(dtype=float)
    problems = validate_isotherm_data(c, q)
    if problems:
        with results:
            show_problems(problems)
        return

    fits = {"Linear": fit_linear(c, q), "Freundlich": fit_freundlich(c, q)}
    langmuir_note = None
    try:
        fits["Langmuir"] = fit_langmuir(c, q)
    except ValueError as error:
        langmuir_note = str(error)
    scores = {model: r_squared(q, isotherm_function(model, params)(c)) for model, params in fits.items()}
    ranked = [model for model in scores if math.isfinite(scores[model])]
    best = max(ranked, key=scores.get) if ranked else None

    with results:
        table = pd.DataFrame(
            {
                "Isotherm": list(fits),
                "Fitted equation": [isotherm_text(model, params) for model, params in fits.items()],
                "R²": [f"{scores[model]:.4f}" for model in fits],
            }
        ).set_index("Isotherm")
        st.table(table)
        if best:
            note = (
                f"Best fit: **{best}**, with the highest R². R² compares the measured "
                "q with the q each fitted isotherm predicts, so the three can be "
                "compared fairly."
            )
            if any(scores[model] < 0 for model in ranked):
                note += (
                    " A negative R² means that fit is worse than a flat line at the "
                    "average q, which happens when a straight line is forced through "
                    "curved data."
                )
            st.markdown(note)
        if langmuir_note:
            st.info(f"{langmuir_note} So the Langmuir fit is left out.", icon=":material/info:")
        show_chart(
            fit_plot(
                c,
                q,
                [(model, isotherm_function(model, params)) for model, params in fits.items()],
                unit["c"],
                unit["q"],
            ),
            key="chart-fit",
        )

        models = list(fits)
        choice_col, button_col = st.columns([2, 1], vertical_alignment="bottom")
        with choice_col:
            choice = st.selectbox(
                "Send constants to the other two tools",
                models,
                index=models.index(best) if best else 0,
                key="fit_choice",
            )
        with button_col:
            st.button(
                "Use these constants",
                icon=":material/arrow_upward:",
                on_click=use_fitted_constants,
                args=(units, choice, fits[choice]),
                width="stretch",
            )
        applied = st.session_state.pop("fit_applied", None)
        if applied:
            st.success(
                f"The {applied} constants are now in the isotherm set-up at the top "
                "of the page, and the other two tools use them.",
                icon=":material/check_circle:",
            )

    K_lin = fits["Linear"]["K"]
    K_f, n_f = fits["Freundlich"]["K"], fits["Freundlich"]["n"]
    steps = [
        (
            "Linear",
            "Fit a straight line through the origin by least squares.",
            [rf"K = \frac{{\sum c\,q}}{{\sum c^2}} = {tex(K_lin)}\ {tu['K_lin']}"],
        ),
        (
            "Freundlich",
            "Take logs: $\\ln q = \\ln K + n \\ln c$. The straight line of $\\ln q$ "
            "against $\\ln c$ has slope $n$ and intercept $\\ln K$. With the starting "
            "data in textbook units, Geankoplis drew this line by eye and got "
            "$K = 0.199$ and $n = 0.229$, so a least-squares line differs slightly.",
            [
                rf"\ln q = {tex(math.log(K_f))} + {tex(n_f)}\,\ln c",
                rf"K = e^{{{tex(math.log(K_f))}}} = {tex(K_f)}, \qquad n = {tex(n_f)}",
            ],
        ),
    ]
    if "Langmuir" in fits:
        q0, K_L = fits["Langmuir"]["q0"], fits["Langmuir"]["K"]
        steps.append(
            (
                "Langmuir",
                "Rearrange to $c/q = K/q_0 + c/q_0$. The straight line of $c/q$ "
                "against $c$ has slope $1/q_0$ and intercept $K/q_0$.",
                [
                    rf"\frac{{c}}{{q}} = {tex(K_L / q0)} + {tex(1 / q0)}\,c",
                    rf"q_0 = \frac{{1}}{{{tex(1 / q0)}}} = {tex(q0)}\ {tu['q']}, \qquad"
                    rf" K = {tex(K_L / q0)} \times {tex(q0)} = {tex(K_L)}\ {tu['c']}",
                ],
            )
        )
    steps.append(
        (
            "Compare the fits",
            "Use each fitted isotherm to predict $q$ at every measured $c$, then:",
            [r"R^2 = 1 - \frac{\sum \left(q - q_{\mathrm{fit}}\right)^2}{\sum \left(q - \bar{q}\right)^2}"],
        )
    )
    st.space("small")
    show_steps("fit", steps)


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------

st.html(
    '<span class="ads-eyebrow">Section 2</span>'
    '<h1 class="ads-title ads-title-lg">Batch Adsorption Calculation</h1>'
    '<p class="ads-lead">A batch is one stirred tank: a known volume of solution is '
    "mixed with a known mass of adsorbent until equilibrium. Every batch problem "
    "joins two equations, the material balance and the isotherm. Choose the units "
    "and isotherm once below, then use the three tools. Each answer shows its full "
    "working.</p>"
)
st.space("medium")

with st.container(key="form-setup"):
    st.markdown("#### Units and isotherm")
    setup_left, setup_right = st.columns([1, 1.5], gap="large")
    with setup_left:
        units = st.radio(
            "Units", list(UNITS), format_func=lambda u: UNITS[u]["label"], key="units"
        )
        st.session_state.setdefault("iso_type", "Freundlich")
        iso_type = st.selectbox("Isotherm", ISOTHERMS, key="iso_type")
    with setup_right:
        isotherm, iso_tex, iso_problems = isotherm_inputs(iso_type, units)
        st.latex(iso_tex)
    st.caption(
        "Starting values: phenol on activated carbon, $q = 0.199\\,c^{0.229}$ in "
        "textbook units (Geankoplis, Examples 12.1-1 and 12.2-1). Don't know the "
        "constants? Fit them to your data in the third tool."
    )

st.space("medium")
tab_equilibrium, tab_target, tab_fit = st.tabs(
    ["Find the equilibrium", "Find the adsorbent needed", "Fit an isotherm to data"]
)
with tab_equilibrium:
    equilibrium_tool(units, isotherm, iso_tex, iso_problems)
with tab_target:
    target_tool(units, isotherm, iso_tex, iso_problems)
with tab_fit:
    fit_tool(units)
