# Earthquake risk at California nursing homes

[Read the final report](report/final_report.pdf) · [LaTeX source](report/final_report.tex)

This repository contains the code and public data sources for my EPS 55 final project.

California has 1,165 certified nursing homes with about 115,000 beds! 
In this project, I wanted to know which ones are most likely to be badly damaged in an
earthquake, and whether that list changes once I calculated beyond local ground shaking
and began asking what the shaking does to a building and how many beds are inside it as a measure of exposed capacity.

![Annual rate of Extensive-or-worse damage at each facility](outputs/figures/fig_damage_rate_maps.png)

## Functionality
For each facility I take the USGS hazard curve at its address, which gives how often each level of
shaking is exceeded there, and combine it with a FEMA Hazus fragility function, which gives the
chance a building of a given type is badly damaged at each level of shaking. Multiplying the rate in each shaking interval by its conditional damage probability and summing over intervals gives one number per facility: the yearly rate of Extensive-or-worse structural
damage, and I then weighted that rate by certified beds.

A second, separate track takes one specific earthquake, the USGS HayWired magnitude 7.05 scenario
on the Hayward Fault, and counts how many Bay Area facilities and beds it would shake and damage.

## My findings
| Measure | Result |
|---|---:|
| Median shaking level with a 2% chance of exceedance in 50 years | **0.80 g** |
| Median return period for Extensive-or-worse damage under the moderate-code wood-frame assumption | **503 years** (9.5% chance in 50 years) |
| Median return period for the same damage under the best and worst building assumptions | **1,814 years** (best), **86 years** (worst) |
| Facilities in the hazard top 116 that also rank in the top 116 by damage rate | **82 of 116** |
| Facilities in the hazard top 116 that also rank in the top 116 when bed counts are included | **39 of 116** |
| Facilities and beds exposed to shaking at intensity VIII or higher in the HayWired scenario | **150 facilities** with **13,673 beds** |
| Facilities expected to sustain Extensive-or-worse damage in the HayWired scenario under the moderate-code wood-frame assumption | **55 facilities** 

Not knowing how a building was built moves its damage rate about 21-fold, which is more than the 17-fold gap between the 10th and 90th percentile
facilities across the state. The hazard is well mapped but the buildings do not seem to be.

## Assumptions I Made
I inevitably assumed building type as no public dataset says how these nursing homes were constructed, unfortunately.
So I reported every result for a reference type (Hazus W2, moderate code) and for eight alternatives.
The rankings are as if the buildings were all alike (not as a verdict on any one facility!). W2 represents larger wood-frame buildings, and moderate-code sits between the high- and pre-code cases tested. Holding that choice fixed lets me compare sites before testing alternative building assumptions.

The hazard is for reference rock (Vs30 of 760 m/s). I did not apply local soil amplification, so site-specific surface shaking and its effect on facility rankings remain uncertain.
Further, liquefaction and landslides are not in here yet -- something I might be interested in developing in the future.

Beds times damage rate is capacity sitting in buildings with modeled structural damage.
If I want to move towards a robust calculation of how residents might have actually been hurt / displaced / lost care, 
I would need to model non-structural damage. In the future under less time pressure, I hope to better model 
occupancy and evacuation outcomes as well which will all aid in that measurement.

## Running it
```bash
git clone https://github.com/kymaximum/snf-seismic-risk.git
cd snf-seismic-risk
pip install -r requirements.txt
python tests/test_core.py      # checks the integral against a closed-form answer
python scripts/run_all.py
```
On a fresh clone this recomputes the damage rates, rankings and figures (steps 3, 4 and 6) from the
small tables in `data/derived/`. The other four steps read large raw files that are not committed,
and `run_all.py` skips them with a message until those files are in `data/raw/`.
[`data/README.md`](data/README.md) lists each file and where to download it. :-D

| Step | Script | Download | Product |
| 1 | `01_build_inventory.py` | CMS provider file, Census geocoder output | facility list with coordinates |
| 2 | `02_hazard_at_facilities.py` | USGS hazard curves (112 MB) | hazard curve at each facility |
| 3 | `03_damage_rates.py` | no | damage rate for nine building types |
| 4 | `04_rankings_sensitivity.py` | no | the three rankings and how much they overlap |
| 5 | `05_scenario.py` | HayWired ShakeMap | scenario exposure and damage counts |
| 6 | `06_figures.py` | no | the figures in `outputs/figures/` |
| 7 | `07_svi_context.py` | CDC Social Vulnerability Index (61 MB) | community context for the appendix |

## File breakdown/hierarchy
```
snfrisk/          the model: core.py holds the math, config.py holds every modeling choice
scripts/          one numbered script per step, plus run_all.py
tests/            unit tests for the core functions
data/derived/     small tables the pipeline builds from the raw inputs (committed)
data/raw/         large public inputs (not committed; see data/README.md)
outputs/tables/   every number quoted in the report
outputs/figures/  every figure in the report
```

## Method
Hazard comes from the USGS National Seismic Hazard Model 2023 (mean peak ground acceleration curves
on a 0.05 degree grid), interpolated to each facility. Each curve is published at 20 shaking levels
and I refine it to 400 before integrating, because at 20 the answer is still 3.6% off and refining from 400 levels (399 intervals) to 1,000 changes the statewide median W2-MC rate by only 0.006%. Fragility is the Hazus 6.1 equivalent-PGA lognormal form with a dispersion of
0.64, for wood frame (W2), concrete shear wall (C2L) and reinforced masonry (RM1L) at high-code,
moderate-code and pre-code design levels. 

For the scenario, exposure counts use the mapped median intensity as is. Damage probabilities treat
shaking at each facility as lognormal around the mapped median, using the ShakeMap's own
uncertainty grids, and sum damage probabilities across all 373 facilities, including those below MMI VIII.

The appendix step compares tract-level social vulnerability with hazard. The two are close to
unrelated (rank correlation of -0.12). I didn't multiply vulnerability into a rate at any point here

## Data sources
CMS Nursing Home Provider Information (October 2026), the U.S. Census Bureau geocoder, the USGS
National Seismic Hazard Model 2023, the USGS HayWired scenario ShakeMap, the FEMA Hazus 6.1
Earthquake Model Technical Manual and the CDC/ATSDR Social Vulnerability Index 2022.

## Citing and contact
Kyra Jun, Harvard College. Citation details are in [`CITATION.cff`](CITATION.cff).

Thanks for reading!
