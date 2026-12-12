"""Step 3. Annual rate of Extensive-or-worse structural damage: hazard curve x Hazus fragility."""
import _path  # noqa: F401
import json
import numpy as np
import pandas as pd
from snfrisk import config as C
from snfrisk.core import refine_curve, damage_rate
from snfrisk.pipeline import load_derived, all_damage_rates


def main():
    inv, levels, rates, haz = load_derived()
    lam = all_damage_rates(levels, rates)
    C.TABLES.mkdir(parents=True, exist_ok=True)
    out = pd.concat([inv[["ccn", "name", "city", "beds"]], haz[["pga_2in50", "pga_10in50"]], lam], axis=1)
    out["beds_x_rate_ref"] = out.beds * out[C.REFERENCE]
    out.to_csv(C.TABLES / "damage_rates_by_facility.csv", index=False, float_format="%.6e")

    summ = pd.DataFrame({
        "median_rate_per_yr": lam.median(),
        "median_return_period_yr": 1 / lam.median(),
        "median_prob_50yr": 1 - np.exp(-50 * lam.median()),
        "statewide_facilities_per_yr": lam.sum(),
    })
    summ.index.name = "archetype"
    summ.to_csv(C.TABLES / "damage_rate_summary.csv", float_format="%.6g")
    print(summ.round(4).to_string())

    ref = lam[C.REFERENCE]
    span = lam.max(axis=1) / lam.min(axis=1)
    # Discretization check: native 20 levels versus refined levels (reference archetype).
    th = C.FRAGILITY[C.REFERENCE][C.EXTENSIVE]
    conv = {n: float(np.median(damage_rate(*refine_curve(levels, rates, n), th, C.BETA))) for n in (20, 60, 120, 400, 1000)}
    native_edges = float(np.median(damage_rate(levels, rates, th, C.BETA, where="left")))
    # Worked example: a facility at the population-median hazard (see config.WORKED_EXAMPLE_CCN).
    i_med = int(inv.index[inv.ccn == C.WORKED_EXAMPLE_CCN][0])
    headline = {
        "n_facilities": int(len(inv)), "beds": int(inv.beds.sum()),
        "pga_2in50_median_g": float(haz.pga_2in50.median()), "pga_2in50_max_g": float(haz.pga_2in50.max()),
        "pga_10in50_median_g": float(haz.pga_10in50.median()),
        "within_facility_span_median": float(span.median()),
        "between_facility_p90_over_p10": float(np.percentile(ref, 90) / np.percentile(ref, 10)),
        "median_rate_by_levels": conv, "median_rate_native20_left_edge": native_edges,
        "worked_example": {"ccn": inv.ccn[i_med], "name": inv.name[i_med], "city": inv.city[i_med],
                           "pga_2in50_g": float(haz.pga_2in50[i_med]),
                           "rate_per_yr": float(ref[i_med]), "return_period_yr": float(1 / ref[i_med]),
                           "prob_50yr": float(1 - np.exp(-50 * ref[i_med]))},
    }
    json.dump(headline, open(C.TABLES / "headline.json", "w"), indent=2)
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
