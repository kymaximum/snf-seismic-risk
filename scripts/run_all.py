"""Run the whole pipeline in order: inventory -> hazard -> damage rates -> rankings -> scenario -> figures -> SVI context.

Steps that read a raw input are skipped when that input is not in data/raw/, and the tables already
committed in data/derived/ and outputs/tables/ are used in their place. A fresh clone therefore runs
steps 3, 4 and 6 with no downloads. See data/README.md for where each raw file comes from.
"""
import runpy
from pathlib import Path

import _path  # noqa: F401
from snfrisk import config as C

HERE = Path(__file__).resolve().parent
NEEDS = {
    "01_build_inventory": [C.CMS_CSV, C.GEOCODE_CSV],
    "02_hazard_at_facilities": [C.NSHM_PGA_CURVES],
    "05_scenario": list(C.SCENARIOS[C.SCENARIO_DOMAIN]),
    "07_svi_context": [C.GEOCODE_GEOGRAPHIES_CSV, C.SVI_CSV],
}

for step in ("01_build_inventory", "02_hazard_at_facilities", "03_damage_rates",
             "04_rankings_sensitivity", "05_scenario", "06_figures", "07_svi_context"):
    print(f"\n===== {step} =====")
    missing = [p.name for p in NEEDS.get(step, []) if not p.exists()]
    if missing:
        print(f"skipped: {', '.join(missing)} not in data/raw/ (using the committed tables)")
        continue
    runpy.run_path(str(HERE / f"{step}.py"), run_name="__main__")
