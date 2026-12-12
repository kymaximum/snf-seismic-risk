"""Shared loading of derived tables used by the analysis and figure scripts."""
import numpy as np
import pandas as pd
from . import config as C
from .core import refine_curve, damage_rate


def load_derived():
    inv = pd.read_csv(C.DERIVED / "facilities.csv", dtype={"ccn": str})
    curves = pd.read_csv(C.DERIVED / "hazard_curves_at_facilities.csv", dtype={"ccn": str})
    haz = pd.read_csv(C.DERIVED / "hazard_summary.csv", dtype={"ccn": str})
    assert (inv.ccn == curves.ccn).all() and (inv.ccn == haz.ccn).all()
    levels = np.array([float(c) for c in curves.columns[1:]])
    rates = curves.iloc[:, 1:].to_numpy()
    return inv, levels, rates, haz


def all_damage_rates(levels, rates, beta=C.BETA, state=C.EXTENSIVE, n=C.N_LEVELS):
    """Annual rate of reaching `state` or worse for every archetype (columns) and facility (rows)."""
    fine, rf = refine_curve(levels, rates, n)
    return pd.DataFrame({k: damage_rate(fine, rf, th[state], beta) for k, th in C.FRAGILITY.items()})


def rank_desc(values, tiebreak):
    """Rank 1 = highest value; ties broken by `tiebreak` (the CCN) ascending."""
    order = np.lexsort((np.asarray(tiebreak), -np.asarray(values, float)))
    rk = np.empty(len(order), int)
    rk[order] = np.arange(1, len(order) + 1)
    return rk
