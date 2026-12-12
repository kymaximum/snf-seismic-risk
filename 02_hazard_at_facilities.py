"""Step 2. NSHM 2023.R2 mean PGA hazard curves (Vs30 = 760 m/s) interpolated to each facility."""
import _path  # noqa: F401
import numpy as np
import pandas as pd
from snfrisk import config as C
from snfrisk.core import bilinear_log_rate, pga_at_rate
from snfrisk.data import load_hazard_grid


def main():
    inv = pd.read_csv(C.DERIVED / "facilities.csv", dtype={"ccn": str})
    lons, lats, levels, rates = load_hazard_grid(C.NSHM_PGA_CURVES)
    r = bilinear_log_rate(lons, lats, rates, inv.lon.values, inv.lat.values)
    assert np.isfinite(r).all(), "a facility falls outside the hazard grid"
    curves = pd.DataFrame(r, columns=[f"{x:g}" for x in levels])
    curves.insert(0, "ccn", inv.ccn.values)
    curves.to_csv(C.DERIVED / "hazard_curves_at_facilities.csv", index=False, float_format="%.8e")
    haz = pd.DataFrame({"ccn": inv.ccn,
                        "pga_2in50": pga_at_rate(levels, r, C.RATE_2IN50),
                        "pga_10in50": pga_at_rate(levels, r, C.RATE_10IN50)})
    haz.to_csv(C.DERIVED / "hazard_summary.csv", index=False, float_format="%.5f")
    print(f"PGA 2% in 50 yr: median {haz.pga_2in50.median():.2f} g, max {haz.pga_2in50.max():.2f} g")
    print(f"PGA 10% in 50 yr: median {haz.pga_10in50.median():.2f} g")


if __name__ == "__main__":
    main()
