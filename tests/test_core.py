"""Checks on the core calculation. Run with: python -m pytest tests (or python tests/test_core.py)."""
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from snfrisk.core import norm_cdf, fragility, refine_curve, damage_rate, pga_at_rate  # noqa: E402


def test_norm_cdf():
    assert abs(norm_cdf(0.0) - 0.5) < 1e-12
    assert abs(norm_cdf(1.959963985) - 0.975) < 1e-9


def test_fragility_median():
    assert abs(fragility(0.64, 0.64, 0.64) - 0.5) < 1e-12


def test_closed_form_power_law():
    """For a power-law hazard curve lam(x) = k0 * x**-k and a lognormal fragility, the damage rate is
    k0 * theta**-k * exp(k**2 * beta**2 / 2) (Cornell et al., 2002). The binned sum must converge to it."""
    k0, k, theta, beta = 1e-4, 2.5, 0.64, 0.64
    levels = np.geomspace(1e-4, 1e3, 40)
    rates = k0 * levels ** -k
    exact = k0 * theta ** -k * math.exp(k ** 2 * beta ** 2 / 2)
    fine, rf = refine_curve(levels, rates, 4000)
    approx = damage_rate(fine, rf, theta, beta)[0]
    assert abs(approx / exact - 1) < 1e-3
    coarse = damage_rate(*refine_curve(levels, rates, 400), theta, beta)[0]
    assert abs(coarse / exact - 1) < 5e-3


def test_pga_at_rate_inverts_curve():
    levels = np.geomspace(0.01, 5, 20)
    rates = 1e-3 * levels ** -2.0
    assert abs(pga_at_rate(levels, rates, 1e-3 * 0.8 ** -2.0)[0] - 0.8) < 1e-9


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
