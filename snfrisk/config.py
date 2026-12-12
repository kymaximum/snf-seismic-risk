"""Modeling choices and file locations. Every number here is cited in the report."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

# Raw inputs (see data/README.md for where each comes from).
CMS_CSV = RAW / "4pq5-n9py_2026-10-01_NH_ProviderInfo_Oct2026.csv"
GEOCODE_CSV = RAW / "GeocodeResults.csv"
GEOCODE_GEOGRAPHIES_CSV = RAW / "GeocodeResults_geographies.csv"  # same addresses, with census tract
SVI_CSV = RAW / "SVI_2022_US.csv"  # CDC/ATSDR Social Vulnerability Index 2022, U.S. tracts
NSHM_PGA_CURVES = RAW / "nshm_conus_2023R2_vs760_PGA_curves.csv"
# Scenario ShakeMaps: label -> (grid.xml, uncertainty.xml). A scenario is skipped if its files are absent.
SCENARIOS = {
    "HayWired M7.05": (RAW / "haywired_grid.xml", RAW / "haywired_uncertainty.xml"),
    "BSSC2014 HN+HS M7.32": (RAW / "bssc2014_hnhs_grid.xml", RAW / "bssc2014_hnhs_uncertainty.xml"),
    "Legacy HN+HS M7.0": (RAW / "legacy_hnhs_grid.xml", RAW / "legacy_hnhs_uncertainty.xml"),
}
SCENARIO_DOMAIN = "HayWired M7.05"  # facilities inside this map's extent form the scenario domain
SCENARIO_ARCHETYPES = ("W2-HC", "W2-MC", "C2L-PC")

# Hazard-curve refinement: 20 published PGA levels -> 400 log-spaced levels.
N_LEVELS = 400

# Hazus 6.1 equivalent-PGA structural fragility (Technical Manual Tables 5-37, 5-38, 5-40).
# Median PGA (g) for Slight, Moderate, Extensive, Complete; lognormal dispersion beta = 0.64.
BETA = 0.64
BETA_SENSITIVITY = 0.40
DAMAGE_STATES = ("slight", "moderate", "extensive", "complete")
FRAGILITY = {
    "W2-HC": (0.26, 0.56, 1.15, 2.08),
    "W2-MC": (0.20, 0.35, 0.64, 1.13),
    "W2-PC": (0.12, 0.19, 0.37, 0.60),
    "C2L-HC": (0.24, 0.45, 0.90, 1.55),
    "C2L-MC": (0.18, 0.30, 0.49, 0.87),
    "C2L-PC": (0.11, 0.15, 0.24, 0.42),
    "RM1L-HC": (0.30, 0.46, 0.93, 1.57),
    "RM1L-MC": (0.22, 0.30, 0.50, 0.85),
    "RM1L-PC": (0.13, 0.16, 0.24, 0.43),
}
REFERENCE = "W2-MC"
# Worked example in the report: Claremont Manor Care Center, whose 2%-in-50-yr PGA (0.799 g)
# sits at the population median (0.798 g; rank 584 of 1,165).
WORKED_EXAMPLE_CCN = "555085"
EXTENSIVE = DAMAGE_STATES.index("extensive")

# Annual rates for the two standard exceedance probabilities (Poisson, 50 years).
import math
RATE_2IN50 = -math.log(1 - 0.02) / 50
RATE_10IN50 = -math.log(1 - 0.10) / 50

TOP_FRACTION = 0.10  # "top decile" used in the ranking comparisons
