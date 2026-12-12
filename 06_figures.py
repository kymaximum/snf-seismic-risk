"""Step 6. Regenerate every figure in the report from the derived tables."""
import _path  # noqa: F401
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from snfrisk import config as C
from snfrisk.core import refine_curve, fragility
from snfrisk.pipeline import load_derived, all_damage_rates, rank_desc

INK, MID, LIGHT, ACCENT, GREEN = "#24135f", "#9d99c9", "#e3e2f5", "#d95f02", "#33b679"
plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8, "legend.fontsize": 7,
                     "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight",
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def outline(ax, counties=False):
    if counties:
        c = pd.read_csv(C.DERIVED / "california_counties.csv")
        for _, r in c.groupby("ring"):
            ax.plot(r.lon, r.lat, color="#d5d5e0", lw=0.3, zorder=1)
    o = pd.read_csv(C.DERIVED / "california_outline.csv")
    for _, r in o.groupby("ring"):
        ax.plot(r.lon, r.lat, color="#555555", lw=0.6, zorder=2)
    ax.set_aspect(1 / np.cos(np.radians(37.2)))
    ax.set(xlim=(-124.8, -113.8), ylim=(32.2, 42.3), xlabel="Longitude (°)", ylabel="Latitude (°)")
    ax.set_xticks(range(-124, -113, 2))


def save(fig, name):
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIGURES / name)
    plt.close(fig)
    print("wrote", name)


def fig_inventory(inv):
    fig, ax = plt.subplots(figsize=(3.4, 3.9))
    outline(ax, counties=True)
    size = 2 + inv.beds / 12
    fs, hb = ~inv.hospital_based, inv.hospital_based
    ax.scatter(inv.lon[fs], inv.lat[fs], s=size[fs], color=INK, alpha=0.55, lw=0, zorder=3,
               label=f"Freestanding (n = {fs.sum():,})")
    ax.scatter(inv.lon[hb], inv.lat[hb], s=size[hb] + 4, facecolors="none", edgecolors=ACCENT, lw=0.7, zorder=4,
               label=f"Hospital-based (n = {hb.sum()})")
    ax.legend(loc="upper right")
    save(fig, "fig_inventory.png")


def fig_worked_example(inv, levels, rates):
    i = int(inv.index[inv.ccn == C.WORKED_EXAMPLE_CCN][0])
    th = C.FRAGILITY[C.REFERENCE][C.EXTENSIVE]
    fine, rf = refine_curve(levels, rates[i:i + 1], 60)  # 60 bins for display only
    lo, hi = fine[:-1], fine[1:]
    mid = np.sqrt(lo * hi)
    dlam = rf[0, :-1] - rf[0, 1:]
    contrib = dlam * fragility(mid, th, C.BETA)
    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    ax.bar(lo, dlam, width=hi - lo, align="edge", color=LIGHT, edgecolor=INK, lw=0.25, label="Rate of PGA in bin")
    ax.bar(lo, contrib, width=hi - lo, align="edge", color=INK, lw=0, label="× P(≥ Extensive) = contribution")
    ax.set(xscale="log", yscale="log", ylim=(1e-7, 1), xlabel="PGA (g)", ylabel="Annual rate (1/yr)")
    ax.legend(loc="upper left")
    ax2 = ax.twinx()
    ax2.spines["right"].set_visible(True)
    x = np.geomspace(fine[0], fine[-1], 300)
    ax2.plot(x, fragility(x, th, C.BETA), color=ACCENT, lw=1.4)
    ax2.set_ylabel("P(≥ Extensive | PGA)", color=ACCENT)
    ax2.set_ylim(-0.02, 1.02)
    save(fig, "fig_worked_example.png")


def fig_hazard_curves(inv, levels, rates, haz):
    order = np.argsort(haz.pga_2in50.to_numpy(), kind="stable")
    n = len(order)
    picks = [(order[int(np.ceil(0.05 * n)) - 1], "5th pct", INK),
             (int(inv.index[inv.ccn == C.WORKED_EXAMPLE_CCN][0]), "Median", "#2f6b9a"),
             (order[int(np.ceil(0.95 * n)) - 1], "95th pct", GREEN),
             (int(inv.beds.idxmax()), "Largest", ACCENT)]
    fig, ax = plt.subplots(figsize=(3.4, 2.8))
    for i, label, color in picks:
        ax.plot(levels, rates[i], "o-", ms=2.5, lw=1.2, color=color, label=f"{label}: {inv.city[i].title()}")
    for rate, text in ((C.RATE_10IN50, "10% in 50 yr"), (C.RATE_2IN50, "2% in 50 yr")):
        ax.axhline(rate, color="#666666", lw=0.6, ls="--")
        ax.text(levels[0], rate * 1.15, text, fontsize=6.5, color="#444444")
    ax.set(xscale="log", yscale="log", ylim=(1e-6, 2), xlim=(levels[0] * 0.8, 4),
           xlabel="PGA, x (g)", ylabel="Annual rate of exceeding x (1/yr)")
    ax.legend(loc="lower left", fontsize=6.5, handlelength=1.5, title="Facility (by PGA at 2% in 50 yr)", title_fontsize=6.5)
    save(fig, "fig_hazard_curves.png")


def fig_damage_rate_maps(inv, ref):
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.6))
    panels = [(np.log10(ref), "Modeled damage rate", r"log$_{10}$ $\lambda$(≥ Extensive), 1/yr"),
              (np.log10(np.maximum(inv.beds * ref, 1e-4)), "Capacity in damaged facilities",
               r"log$_{10}$ beds × $\lambda$(≥ Extensive), beds/yr")]
    for ax, (v, title, label) in zip(axes, panels):
        outline(ax)
        o = np.argsort(v)
        sc = ax.scatter(inv.lon.to_numpy()[o], inv.lat.to_numpy()[o], c=np.asarray(v)[o], s=5, cmap="viridis", lw=0, zorder=3)
        ax.set_title(title)
        fig.colorbar(sc, ax=ax, orientation="horizontal", pad=0.14, shrink=0.7, label=label)
    save(fig, "fig_damage_rate_maps.png")


def fig_rank_change(inv, haz, ref):
    k = int(len(inv) * C.TOP_FRACTION)
    r_h = rank_desc(haz.pga_2in50, inv.ccn)
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.1), sharex=True)
    for ax, (v, ylabel, title) in zip(axes, [
            (ref, "Rank by modeled damage rate", "Adding fragility (uniform building)"),
            (inv.beds * ref, "Rank by beds × damage rate", "Adding facility capacity")]):
        r = rank_desc(v, inv.ccn)
        both = (r_h <= k) & (r <= k)
        ax.scatter(r_h[~both], r[~both], s=3, color=MID, lw=0)
        ax.scatter(r_h[both], r[both], s=4, color=INK, lw=0)
        ax.axvline(k, color="#666666", lw=0.6, ls="--"); ax.axhline(k, color="#666666", lw=0.6, ls="--")
        ax.invert_yaxis()
        ax.set(xlabel="Rank by hazard alone, PGA (2% in 50 yr)", ylabel=ylabel, title=title)
        ax.text(0.97, 0.05, f"top-decile overlap {both.sum()}/{k}\nSpearman ρ = {np.corrcoef(r_h, r)[0, 1]:.2f}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    axes[0].invert_xaxis()  # the x-axis is shared, so invert it once: rank 1 sits at the top right
    fig.tight_layout()
    save(fig, "fig_rank_change.png")


def fig_archetype_sensitivity(inv, lam):
    ref = lam[C.REFERENCE].to_numpy()
    o = np.argsort(ref)
    sens = pd.read_csv(C.TABLES / "archetype_rank_sensitivity.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axes[0]
    x = np.arange(len(ref))
    ax.fill_between(x, lam.min(axis=1).to_numpy()[o], lam.max(axis=1).to_numpy()[o], color=LIGHT, lw=0,
                    label="Range over nine building alternatives")
    ax.plot(x, ref[o], color=INK, lw=1.2, label="Reference (W2 moderate-code)")
    ax.set(yscale="log", xlabel="Facilities sorted by reference rate", ylabel=r"$\lambda$(≥ Extensive) (1/yr)")
    ax.legend(loc="lower right")
    ax = axes[1]
    sens["label"] = sens.archetype + np.where(sens.beta == C.BETA, "", "  (β = 0.40)")
    sens = sens.sort_values(["archetype", "beta"], ascending=[True, False]).reset_index(drop=True)
    colors = [INK if b == C.BETA else MID for b in sens.beta]
    ax.barh(sens.label, sens.top_decile_overlap, color=colors, height=0.75)
    ax.set(xlim=(0, 1), xlabel="Top-decile overlap with reference ranking")
    ax.tick_params(axis="y", labelsize=6)
    ax.invert_yaxis()
    fig.tight_layout()
    save(fig, "fig_archetype_sensitivity.png")


def fig_scenarios():
    ex = pd.read_csv(C.TABLES / "scenario_exposure.csv")
    dm = pd.read_csv(C.TABLES / "scenario_damage.csv")
    scen = list(dict.fromkeys(ex.scenario))
    x = np.arange(len(scen))
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    ax = axes[0]
    for j, (thr, color) in enumerate((("MMI >= VII", MID), ("MMI >= VIII", INK))):
        v = [ex[(ex.scenario == s) & (ex.threshold == thr)].beds.iloc[0] for s in scen]
        ax.bar(x + (j - 0.5) * 0.38, v, 0.36, color=color, label=thr.replace(">=", "≥"))
    ax.set(xticks=x, ylabel="Certified beds", title="Exposed capacity (median intensity)")
    ax.set_xticklabels([s.replace(" M", "\nM") for s in scen]); ax.legend()
    ax = axes[1]
    for j, (name, color) in enumerate(zip(C.SCENARIO_ARCHETYPES, (GREEN, INK, ACCENT))):
        v = [dm[(dm.scenario == s) & (dm.archetype == name)].expected_facilities.iloc[0] for s in scen]
        ax.bar(x + (j - 1) * 0.27, v, 0.25, color=color, label=name)
    ax.set(xticks=x, ylabel="Expected facilities ≥ Extensive", title="Conditional damage (lognormal shaking)")
    ax.set_xticklabels([s.replace(" M", "\nM") for s in scen]); ax.legend()
    fig.tight_layout()
    save(fig, "fig_scenarios.png")


def main():
    inv, levels, rates, haz = load_derived()
    lam = all_damage_rates(levels, rates)
    ref = lam[C.REFERENCE].to_numpy()
    fig_inventory(inv)
    fig_worked_example(inv, levels, rates)
    fig_hazard_curves(inv, levels, rates, haz)
    fig_damage_rate_maps(inv, ref)
    fig_rank_change(inv, haz, ref)
    fig_archetype_sensitivity(inv, lam)
    fig_scenarios()


if __name__ == "__main__":
    main()
