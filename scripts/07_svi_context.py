"""Step 7 (context only). Is tract social vulnerability related to shaking hazard at the facilities?

The CDC/ATSDR Social Vulnerability Index describes the census tract around a facility, not its
residents or its building. It is reported next to the hazard and is never multiplied into a rate.
"""
import _path  # noqa: F401
import csv
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from snfrisk import config as C


def facility_tracts(path):
    """Census 'Find Geographies' batch output -> 11-digit tract FIPS per CCN (matched addresses only)."""
    rows = []
    for r in csv.reader(open(path, newline="")):
        if len(r) >= 11 and r[2] == "Match":
            rows.append({"ccn": r[0], "tract_fips": r[8] + r[9] + r[10]})
    return pd.DataFrame(rows)


def main():
    inv = pd.read_csv(C.DERIVED / "facilities.csv", dtype={"ccn": str})
    haz = pd.read_csv(C.DERIVED / "hazard_summary.csv", dtype={"ccn": str})
    tracts = facility_tracts(C.GEOCODE_GEOGRAPHIES_CSV)
    svi = pd.read_csv(C.SVI_CSV, dtype={"FIPS": str}, usecols=["FIPS", "ST_ABBR", "RPL_THEMES"])
    svi = svi[svi.ST_ABBR == "CA"].rename(columns={"FIPS": "tract_fips", "RPL_THEMES": "svi_percentile"})
    svi.loc[svi.svi_percentile < 0, "svi_percentile"] = np.nan  # -999 marks tracts with no index
    svi[["tract_fips", "svi_percentile"]].to_csv(C.DERIVED / "svi_2022_california_tracts.csv", index=False)

    m = (inv[["ccn", "beds"]].merge(haz[["ccn", "pga_2in50"]], on="ccn")
         .merge(tracts, on="ccn", how="left").merge(svi[["tract_fips", "svi_percentile"]], on="tract_fips", how="left"))
    m.to_csv(C.TABLES / "svi_by_facility.csv", index=False, float_format="%.5f")
    ok = m.dropna(subset=["svi_percentile"])
    rho = ok.pga_2in50.rank().corr(ok.svi_percentile.rank())
    # Bootstrap interval for the rank correlation.
    rng = np.random.default_rng(55)
    boot = []
    for _ in range(2000):
        b = ok.iloc[rng.integers(0, len(ok), len(ok))]
        boot.append(b.pga_2in50.rank().corr(b.svi_percentile.rank()))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    summary = pd.DataFrame([{
        "facilities": len(m), "with_tract": int(m.tract_fips.notna().sum()), "with_svi": len(ok),
        "spearman_rho": rho, "rho_ci95_low": lo, "rho_ci95_high": hi,
        "median_svi_percentile": ok.svi_percentile.median(),
        "share_in_top_quartile_svi": (ok.svi_percentile >= 0.75).mean()}])
    summary.to_csv(C.TABLES / "svi_summary.csv", index=False, float_format="%.4f")
    print(summary.round(3).T.to_string(header=False))

    plt.rcParams.update({"font.size": 8, "savefig.dpi": 300, "savefig.bbox": "tight",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(3.4, 2.7))
    ax.scatter(ok.pga_2in50, ok.svi_percentile, s=4, color="#24135f", alpha=0.5, lw=0)
    ax.set(xlabel="PGA at 2% in 50 yr (g)", ylabel="Tract SVI percentile (U.S., 2022)", ylim=(-0.02, 1.02))
    ax.text(0.97, 0.04, f"Spearman ρ = {rho:.2f}\nn = {len(ok):,}", transform=ax.transAxes, ha="right", va="bottom",
            fontsize=7, bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIGURES / "fig_svi_context.png")
    print("wrote fig_svi_context.png")


if __name__ == "__main__":
    main()
