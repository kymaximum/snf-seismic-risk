"""Step 5. Deterministic scenarios: published USGS Hayward Fault ShakeMaps applied to the facilities."""
import _path  # noqa: F401
import numpy as np
import pandas as pd
from snfrisk import config as C
from snfrisk.core import norm_cdf, fragility
from snfrisk.data import read_shakemap, in_footprint, sample_shakemap


def main():
    inv = pd.read_csv(C.DERIVED / "facilities.csv", dtype={"ccn": str})
    _, domain_spec = read_shakemap(C.SCENARIOS[C.SCENARIO_DOMAIN][0])
    f0 = inv[in_footprint(domain_spec, inv.lon, inv.lat)].copy()
    print(f"scenario domain: {len(f0)} facilities, {f0.beds.sum():,} beds")
    exposure, damage, per_fac = [], [], []
    for label, (grid_path, unc_path) in C.SCENARIOS.items():
        if not (grid_path.exists() and unc_path.exists()):
            print(f"skipping {label}: ShakeMap files not found")
            continue
        grid, spec = read_shakemap(grid_path)
        unc, _ = read_shakemap(unc_path)
        f = f0[in_footprint(spec, f0.lon, f0.lat)].copy()
        # Exposure: threshold on the MEDIAN mapped intensity (no shaking variability).
        f["mmi"] = sample_shakemap(grid, spec, "MMI", f.lon, f.lat)
        # Damage: PGA is lognormal, ShakeMap value = median, sigma from the uncertainty grid.
        f["pga_g"] = sample_shakemap(grid, spec, "PGA", f.lon, f.lat) / 100.0
        f["sigma_ln_pga"] = np.hypot(sample_shakemap(unc, spec, "GMPE_INTER_STDPGA", f.lon, f.lat),
                                     sample_shakemap(unc, spec, "GMPE_INTRA_STDPGA", f.lon, f.lat))
        for thr, name in ((7, "MMI >= VII"), (8, "MMI >= VIII"), (9, "MMI >= IX")):
            s = f.mmi >= thr
            exposure.append({"scenario": label, "threshold": name, "facilities": int(s.sum()), "beds": int(f.beds[s].sum())})
        for name in C.SCENARIO_ARCHETYPES:
            th = C.FRAGILITY[name][C.EXTENSIVE]
            tot = np.sqrt(C.BETA ** 2 + f.sigma_ln_pga ** 2)
            p = norm_cdf(np.log(f.pga_g / th) / tot)
            f[f"p_ext_{name}"] = p
            damage.append({"scenario": label, "archetype": name, "expected_facilities": p.sum(),
                           "expected_beds": (p * f.beds).sum(),
                           "median_shaking_only": fragility(f.pga_g, th, C.BETA).sum()})
        f.insert(0, "scenario", label)
        per_fac.append(f.drop(columns=["address", "cms_lat", "cms_lon", "geo_match"]))
    exposure, damage = pd.DataFrame(exposure), pd.DataFrame(damage)
    exposure.to_csv(C.TABLES / "scenario_exposure.csv", index=False)
    damage.to_csv(C.TABLES / "scenario_damage.csv", index=False, float_format="%.2f")
    pd.concat(per_fac).to_csv(C.TABLES / "scenario_by_facility.csv", index=False, float_format="%.5f")
    print(exposure.to_string(index=False)); print(damage.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
