"""Run the whole pipeline in order: inventory -> hazard -> damage rates -> rankings -> scenario -> figures -> SVI context."""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
for step in ("01_build_inventory", "02_hazard_at_facilities", "03_damage_rates",
             "04_rankings_sensitivity", "05_scenario", "06_figures", "07_svi_context"):
    print(f"\n===== {step} =====")
    runpy.run_path(str(HERE / f"{step}.py"), run_name="__main__")
