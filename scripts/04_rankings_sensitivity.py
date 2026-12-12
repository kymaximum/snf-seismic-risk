"""Step 4. Rankings (hazard, damage rate, beds x rate) and sensitivity to the assumed building."""
import _path  # noqa: F401
import numpy as np
import pandas as pd
from snfrisk import config as C
from snfrisk.pipeline import load_derived, all_damage_rates, rank_desc


def main():
    inv, levels, rates, haz = load_derived()
    lam = all_damage_rates(levels, rates)
    ref = lam[C.REFERENCE].to_numpy()
    k = int(len(inv) * C.TOP_FRACTION)
    r_haz = rank_desc(haz.pga_2in50, inv.ccn)
    r_lam = rank_desc(ref, inv.ccn)
    r_bed = rank_desc(inv.beds * ref, inv.ccn)
    ranks = pd.DataFrame({"ccn": inv.ccn, "rank_hazard": r_haz, "rank_damage_rate": r_lam, "rank_beds_x_rate": r_bed})
    ranks.to_csv(C.TABLES / "ranks.csv", index=False)

    rows = [{"comparison": "hazard vs damage rate", "top_k": k,
             "overlap": int(((r_haz <= k) & (r_lam <= k)).sum()), "spearman": np.corrcoef(r_haz, r_lam)[0, 1]},
            {"comparison": "hazard vs beds x damage rate", "top_k": k,
             "overlap": int(((r_haz <= k) & (r_bed <= k)).sum()), "spearman": np.corrcoef(r_haz, r_bed)[0, 1]}]
    pd.DataFrame(rows).to_csv(C.TABLES / "rank_comparison.csv", index=False, float_format="%.3f")
    print(pd.DataFrame(rows).round(3).to_string(index=False))

    # If every facility shared one alternative building (or the smaller dispersion), how much of the
    # reference top decile survives?
    lam40 = all_damage_rates(levels, rates, beta=C.BETA_SENSITIVITY)
    sens = []
    for name in C.FRAGILITY:
        for beta, table in ((C.BETA, lam), (C.BETA_SENSITIVITY, lam40)):
            if name == C.REFERENCE and beta == C.BETA:
                continue
            rk = rank_desc(table[name], inv.ccn)
            sens.append({"archetype": name, "beta": beta, "top_decile_overlap": ((rk <= k) & (r_lam <= k)).sum() / k})
    sens = pd.DataFrame(sens)
    sens.to_csv(C.TABLES / "archetype_rank_sensitivity.csv", index=False, float_format="%.3f")
    print(f"top-decile overlap with reference across alternatives: {sens.top_decile_overlap.min():.0%} to {sens.top_decile_overlap.max():.0%}")

    # Do beds follow hazard? Share of beds held by the highest-hazard 10%, 25%, 50% of facilities.
    order = np.argsort(r_haz)
    cum = inv.beds.to_numpy()[order].cumsum() / inv.beds.sum()
    for f in (0.10, 0.25, 0.50):
        print(f"highest-hazard {f:.0%} of facilities hold {cum[int(f * len(inv)) - 1]:.1%} of beds")


if __name__ == "__main__":
    main()
