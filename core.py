"""Core calculations: hazard-curve interpolation, lognormal fragility, damage-rate integral."""
import math
import numpy as np

_erf = np.frompyfunc(math.erf, 1, 1)


def norm_cdf(z):
    """Standard normal CDF (no SciPy dependency)."""
    z = np.asarray(z, dtype=float)
    return 0.5 * (1.0 + np.asarray(_erf(z / math.sqrt(2.0)), dtype=float))


def fragility(x, theta, beta):
    """P(DS >= d | PGA = x) for a lognormal fragility with median theta (g) and dispersion beta."""
    x = np.asarray(x, dtype=float)
    return norm_cdf(np.log(np.maximum(x, 1e-300) / theta) / beta)


def bilinear_log_rate(grid_lon, grid_lat, grid_rates, lon, lat):
    """Bilinear interpolation of ln(rate) between regular grid nodes.

    grid_rates has shape (nlat, nlon, nlevels); grid_lon / grid_lat are ascending 1-D arrays.
    Returns an array of shape (npoints, nlevels) of annual exceedance rates.
    """
    lon = np.asarray(lon, float)
    lat = np.asarray(lat, float)
    ix = np.clip(np.searchsorted(grid_lon, lon) - 1, 0, len(grid_lon) - 2)
    iy = np.clip(np.searchsorted(grid_lat, lat) - 1, 0, len(grid_lat) - 2)
    tx = ((lon - grid_lon[ix]) / (grid_lon[ix + 1] - grid_lon[ix]))[:, None]
    ty = ((lat - grid_lat[iy]) / (grid_lat[iy + 1] - grid_lat[iy]))[:, None]
    lg = np.log(grid_rates)
    out = ((1 - tx) * (1 - ty) * lg[iy, ix] + tx * (1 - ty) * lg[iy, ix + 1]
           + (1 - tx) * ty * lg[iy + 1, ix] + tx * ty * lg[iy + 1, ix + 1])
    return np.exp(out)


def refine_curve(levels, rates, n=400):
    """Interpolate hazard curves (log rate vs log PGA) onto n log-spaced PGA levels."""
    levels = np.asarray(levels, float)
    fine = np.geomspace(levels[0], levels[-1], n)
    lx, lf = np.log(levels), np.log(fine)
    rates = np.atleast_2d(rates)
    out = np.exp(np.vstack([np.interp(lf, lx, np.log(r)) for r in rates]))
    return fine, out


def pga_at_rate(levels, rates, target):
    """PGA whose annual exceedance rate equals target (log-log interpolation along the curve)."""
    lx = np.log(np.asarray(levels, float))
    res = []
    for r in np.atleast_2d(rates):
        lr = np.log(r)
        res.append(np.exp(np.interp(np.log(target), lr[::-1], lx[::-1])))
    return np.array(res)


def damage_rate(levels, rates, theta, beta, where="mid"):
    """Annual rate of reaching a damage state: sum over PGA bins of P(DS | x_k) * [lam(x_k) - lam(x_k+1)].

    where = "mid" evaluates the fragility at the geometric midpoint of each bin,
    "left" / "right" at the bin edges, "trap" averages the two edges.
    """
    levels = np.asarray(levels, float)
    rates = np.atleast_2d(rates)
    dlam = rates[:, :-1] - rates[:, 1:]
    lo, hi = levels[:-1], levels[1:]
    if where == "mid":
        p = fragility(np.sqrt(lo * hi), theta, beta)
    elif where == "left":
        p = fragility(lo, theta, beta)
    elif where == "right":
        p = fragility(hi, theta, beta)
    else:
        p = 0.5 * (fragility(lo, theta, beta) + fragility(hi, theta, beta))
    return (dlam * p).sum(axis=1)
