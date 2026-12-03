"""Adsorption isotherms and the single-stage batch material balance.

An isotherm links the two phases at equilibrium: given a fluid concentration c,
it tells you the loading q held on the solid. Geankoplis notation is used here.

Symbols, with the laboratory units the docstrings quote:
    c, c_F   fluid concentration            mg/L
    q, q_F   loading on the adsorbent       mg adsorbate per g adsorbent (mg/g)
    S        volume of solution             L
    M        mass of adsorbent              g

Any consistent set of units works, because S*c and M*q are both a mass of
solute. The textbook set (kg/m³, kg/kg, m³, kg) gives the same numbers as
Geankoplis. This file contains no Streamlit code.
"""

from typing import Callable

import numpy as np
from scipy.optimize import brentq


def linear(c, K):
    """Linear isotherm (Henry's law): q = K * c.

    Holds for dilute solutions, where the adsorbent is still far from full.

    Args:
        c: Fluid concentration in mg/L. A single number or a NumPy array.
        K: Linear (Henry's law) constant in L/g. Must be above 0.

    Returns:
        Equilibrium loading q in mg/g, with the same shape as c.
    """
    return K * np.asarray(c, dtype=float)


def freundlich(c, K, n):
    """Freundlich isotherm: q = K * c^n.

    Args:
        c: Fluid concentration in mg/L. A single number or a NumPy array.
        K: Freundlich constant in (mg/g)(L/mg)^n.
        n: Freundlich exponent (dimensionless). Must be above 0.

    Returns:
        Equilibrium loading q in mg/g, with the same shape as c.
    """
    return K * np.power(np.asarray(c, dtype=float), n)


def langmuir(c, q0, K):
    """Langmuir isotherm in Geankoplis form: q = q0 * c / (K + c).

    Args:
        c: Fluid concentration in mg/L. A single number or a NumPy array.
        q0: Maximum (monolayer) loading in mg/g.
        K: Concentration at which q = q0 / 2, in mg/L. Must be above 0.

    Returns:
        Equilibrium loading q in mg/g, with the same shape as c.
    """
    c = np.asarray(c, dtype=float)
    return q0 * c / (K + c)


def redlich_peterson(c, K_R, A_R, beta):
    """Redlich-Peterson isotherm: q = K_R * c / (1 + A_R * c^beta).

    A three-parameter blend of Langmuir and Freundlich. With beta = 1 it becomes
    Langmuir; at high c it behaves like Freundlich.

    Args:
        c: Fluid concentration in mg/L. A single number or a NumPy array.
        K_R: Redlich-Peterson constant in L/g.
        A_R: Redlich-Peterson constant in (L/mg)^beta.
        beta: Exponent between 0 and 1 (dimensionless).

    Returns:
        Equilibrium loading q in mg/g, with the same shape as c.
    """
    c = np.asarray(c, dtype=float)
    return K_R * c / (1.0 + A_R * np.power(c, beta))


def batch_operating_line(c, c_F, S, M, q_F=0.0):
    """Operating line for one batch stage: q = q_F + (S/M)(c_F - c).

    This is the material balance q_F*M + c_F*S = q*M + c*S rearranged for q.
    Every point on the line conserves solute, and its slope is -S/M.

    Args:
        c: Fluid concentration in mg/L. A single number or a NumPy array.
        c_F: Feed concentration in mg/L.
        S: Volume of solution in L. Must be above 0.
        M: Mass of adsorbent in g. Must be above 0.
        q_F: Initial loading on the adsorbent in mg/g (usually 0).

    Returns:
        Loading q in mg/g, with the same shape as c.
    """
    return q_F + (S / M) * (c_F - np.asarray(c, dtype=float))


def solve_batch_equilibrium(
    c_F, S, M, isotherm: Callable[[float], float], q_F=0.0
) -> tuple[float, float]:
    """Find where the isotherm crosses the batch operating line.

    The crossing is the only point that satisfies both the material balance and
    equilibrium. The isotherm rises with c while the operating line falls, so
    their difference always increases and there is exactly one crossing. It lies
    between c = 0 and the point where the operating line reaches q = 0.

    Args:
        c_F: Feed concentration in mg/L.
        S: Volume of solution in L. Must be above 0.
        M: Mass of adsorbent in g. Must be above 0.
        isotherm: Function that takes c in mg/L and returns q in mg/g.
        q_F: Initial loading on the adsorbent in mg/g (usually 0).

    Returns:
        The equilibrium (c, q), with c in mg/L and q in mg/g.

    Raises:
        ValueError: If the inputs fail validate_batch_inputs.
    """
    problems = validate_batch_inputs(c_F, S, M, q_F)
    if problems:
        raise ValueError(" ".join(problems))

    def gap(c):
        return isotherm(c) - batch_operating_line(c, c_F, S, M, q_F)

    c_upper = c_F + q_F * M / S

    # With a lot of adsorbent the answer can be a tiny c, such as 1e-12 mg/L, where
    # a Freundlich curve is almost vertical. The default absolute tolerance would
    # stop far too early there, so the tolerance is set relative to c instead.
    c_eq = brentq(gap, 0.0, c_upper, xtol=1e-300, rtol=1e-14, maxiter=2000)
    return float(c_eq), float(isotherm(c_eq))


def percent_removal(c_F, c):
    """Percentage of the solute removed: (c_F - c) / c_F * 100.

    Args:
        c_F: Feed concentration in mg/L. Must be above 0.
        c: Final fluid concentration in mg/L.

    Returns:
        Removal in percent.
    """
    return (c_F - c) / c_F * 100.0


def validate_batch_inputs(c_F, S, M, q_F=0.0) -> list[str]:
    """Check the inputs for a batch calculation before any division happens.

    Args:
        c_F: Feed concentration in mg/L.
        S: Volume of solution in L.
        M: Mass of adsorbent in g.
        q_F: Initial loading on the adsorbent in mg/g.

    Returns:
        A list of friendly messages, one per problem. Empty if inputs are valid.
    """
    # The messages name no units, because the page lets students pick them.
    problems = []
    if c_F <= 0:
        problems.append(
            "Feed concentration c_F must be above 0, otherwise there is no solute "
            "to remove."
        )
    if S <= 0:
        problems.append("Solution volume S must be above 0.")
    if M <= 0:
        problems.append(
            "Adsorbent mass M must be above 0. With no adsorbent, the slope −S/M "
            "is undefined and nothing can be adsorbed."
        )
    if q_F < 0:
        problems.append("Initial loading q_F cannot be negative.")
    return problems


def adsorbent_for_target(
    c_F, c_target, S, isotherm: Callable[[float], float], q_F=0.0
) -> tuple[float, float]:
    """Mass of adsorbent that brings a batch down to a target concentration.

    At the end the solid is in equilibrium with the treated fluid, so its loading
    is the isotherm value at the target concentration. The material balance
    q_F*M + c_F*S = q*M + c*S, solved for M, then gives the mass needed:
    M = S(c_F - c) / (q - q_F).

    Args:
        c_F: Feed concentration in mg/L.
        c_target: Final fluid concentration wanted, above 0 and below c_F.
        S: Volume of solution in L. Must be above 0.
        isotherm: Function that takes c in mg/L and returns q in mg/g.
        q_F: Initial loading on the adsorbent in mg/g (usually 0).

    Returns:
        The adsorbent mass M in g, and the final loading q in mg/g.

    Raises:
        ValueError: If an input is invalid, or if the adsorbent already holds as
            much as the isotherm allows at the target, so no amount reaches it.
    """
    problems = []
    if c_F <= 0:
        problems.append(
            "Feed concentration c_F must be above 0, otherwise there is no solute "
            "to remove."
        )
    elif not 0 < c_target < c_F:
        problems.append(
            "The target concentration must be above 0 and below the feed "
            "concentration c_F, so that some solute is removed but not all of it."
        )
    if S <= 0:
        problems.append("Solution volume S must be above 0.")
    if q_F < 0:
        problems.append("Initial loading q_F cannot be negative.")
    if problems:
        raise ValueError(" ".join(problems))

    q_target = float(isotherm(c_target))
    if q_target <= q_F:
        raise ValueError(
            f"At the target concentration the isotherm gives q = {q_target:.4g}, "
            f"which is not above the initial loading q_F = {q_F:.4g}. The adsorbent "
            "cannot take up more solute there, so no amount of it reaches the target."
        )
    return S * (c_F - c_target) / (q_target - q_F), q_target


# ---------------------------------------------------------------------------
# Fitting isotherm constants to equilibrium data from batch tests
# ---------------------------------------------------------------------------


def validate_isotherm_data(c, q) -> list[str]:
    """Check equilibrium data before fitting.

    Args:
        c: Equilibrium fluid concentrations, one per test.
        q: Equilibrium loadings, one per test.

    Returns:
        A list of friendly messages, one per problem. Empty if the data are usable.
    """
    c = np.asarray(c, dtype=float)
    q = np.asarray(q, dtype=float)
    problems = []
    if len(c) < 3:
        problems.append("Enter at least 3 data points to fit an isotherm.")
    if np.any(c <= 0) or np.any(q <= 0):
        problems.append(
            "Every c and q must be above 0. The Freundlich fit takes logarithms, "
            "which need positive numbers."
        )
    if len(np.unique(c)) < 2:
        problems.append("The data need at least two different values of c.")
    return problems


def fit_linear(c, q) -> dict[str, float]:
    """Least squares fit of q = K*c, a straight line through the origin.

    Minimising the squared error in q gives K = sum(c*q) / sum(c^2).

    Returns:
        {"K": K}.
    """
    c = np.asarray(c, dtype=float)
    q = np.asarray(q, dtype=float)
    return {"K": float(np.sum(c * q) / np.sum(c * c))}


def fit_freundlich(c, q) -> dict[str, float]:
    """Fit q = K*c^n with a straight line through ln q = ln K + n ln c.

    This is the log-log plot used in lectures: the slope is n and the
    intercept is ln K.

    Returns:
        {"K": K, "n": n}.
    """
    n, ln_K = np.polyfit(np.log(c), np.log(q), 1)
    return {"K": float(np.exp(ln_K)), "n": float(n)}


def fit_langmuir(c, q) -> dict[str, float]:
    """Fit q = q0*c / (K + c) with a straight line through c/q = K/q0 + c/q0.

    The slope of c/q against c is 1/q0 and the intercept is K/q0.

    Returns:
        {"q0": q0, "K": K}.

    Raises:
        ValueError: If the slope or intercept is not positive, which means the
            data do not have a Langmuir shape.
    """
    c = np.asarray(c, dtype=float)
    q = np.asarray(q, dtype=float)
    slope, intercept = np.polyfit(c, c / q, 1)
    if slope <= 0 or intercept <= 0:
        raise ValueError(
            "These data do not have a Langmuir shape: the straight line of c/q "
            "against c needs a positive slope and a positive intercept."
        )
    q0 = 1.0 / slope
    return {"q0": float(q0), "K": float(intercept * q0)}


def r_squared(measured, predicted) -> float:
    """Coefficient of determination, 1 - SS_res / SS_tot. 1 means a perfect fit.

    Returns:
        R², or NaN when every measured value is the same.
    """
    measured = np.asarray(measured, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    ss_res = float(np.sum((measured - predicted) ** 2))
    ss_tot = float(np.sum((measured - measured.mean()) ** 2))
    if ss_tot == 0:
        return float("nan")
    return 1.0 - ss_res / ss_tot
