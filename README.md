# Earthquake risk at California nursing homes

California has 1,165 certified nursing homes with about 115,000 beds. I wanted to know which ones are most likely to be badly damaged in an
earthquake, and whether that list changes once you go past "how hard does the ground shake here"
and ask what the shaking does to a building and how many beds are inside it.

This is the code behind my EPS 55 final project at Harvard (fall 2026). Everything runs on public
data, and every number in the report comes out of the scripts here.

![Annual rate of Extensive-or-worse damage at each facility](outputs/figures/fig_damage_rate_maps.png)

## What it does

For each facility I take the USGS hazard curve at its address, which gives how often each level of
shaking is exceeded there, and combine it with a FEMA Hazus fragility function, which gives the
chance a building of a given type is badly damaged at each level of shaking. Summing the two over
all shaking levels gives one number per facility: the yearly rate of Extensive-or-worse structural
damage. I then weight that rate by certified beds.

A second, separate track takes one specific earthquake, the USGS HayWired magnitude 7.05 scenario
on the Hayward Fault, and counts how many Bay Area facilities and beds it would shake and damage.

## What I found

| | |
|---|---|
| Median shaking with a 2% chance of exceedance in 50 years | 0.80 g |
| Median return period of Extensive-or-worse damage, wood frame, moderate code | 503 years (9.5% in 50 years) |
| Same, under the best and worst building assumption | 1,814 years to 86 years |
| Top 116 by hazard that stay in the top 116 by damage rate | 82 |
| Top 116 by hazard that stay in the top 116 once beds are counted | 39 |
| HayWired: facilities and beds at intensity VIII or above | 150 and 13,673 |
| HayWired: facilities expected at Extensive or worse, wood frame, moderate code | 55 |

The third row is the one I would look at first. Not knowing how a building was built moves its
damage rate about 21-fold, which is more than the 17-fold gap between the 10th and 90th percentile
facilities across the state. The hazard is well mapped. The buildings are not.

## Three things to know before using these numbers

The building type is assumed. No public dataset says how these nursing homes were constructed, so
I report every result for a reference type (Hazus W2, moderate code) and for eight alternatives.
Read the rankings as "if the buildings were all alike," not as a verdict on any one facility.

The hazard is for reference rock (Vs30 of 760 m/s). I did not apply local soil amplification, so
facilities on soft ground are understated, and liquefaction and landslides are not in here at all.

Beds times damage rate is capacity sitting in buildings with modeled structural damage. It is not
residents hurt, residents displaced or care lost. Getting from one to the other needs
non-structural damage, occupancy and evacuation outcomes, none of which I modeled.

## Run it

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
[`data/README.md`](data/README.md) lists each file and where to download it.

| Step | Script | Needs a download? | What it produces |
|---|---|---|---|
| 1 | `01_build_inventory.py` | CMS provider file, Census geocoder output | facility list with coordinates |
| 2 | `02_hazard_at_facilities.py` | USGS hazard curves (112 MB) | hazard curve at each facility |
| 3 | `03_damage_rates.py` | no | damage rate for nine building types |
| 4 | `04_rankings_sensitivity.py` | no | the three rankings and how much they overlap |
| 5 | `05_scenario.py` | HayWired ShakeMap | scenario exposure and damage counts |
| 6 | `06_figures.py` | no | the figures in `outputs/figures/` |
| 7 | `07_svi_context.py` | CDC Social Vulnerability Index (61 MB) | community context for the appendix |

## Where things are

```
snfrisk/          the model: core.py holds the math, config.py holds every modeling choice
scripts/          one numbered script per step, plus run_all.py
tests/            unit tests for the core functions
data/derived/     small tables the pipeline builds from the raw inputs (committed)
data/raw/         large public inputs (not committed; see data/README.md)
outputs/tables/   every number quoted in the report
outputs/figures/  every figure in the report
```

If you only read one file, read [`snfrisk/config.py`](snfrisk/config.py). The fragility medians,
the dispersion, the reference building type and the number of shaking levels are all set there.

## Method, a little more precisely

Hazard comes from the USGS National Seismic Hazard Model 2023 (mean peak ground acceleration curves
on a 0.05 degree grid), interpolated to each facility. Each curve is published at 20 shaking levels
and I refine it to 400 before integrating, because at 20 the answer is still 3.6% off and at 400 it
has stopped moving. Fragility is the Hazus 6.1 equivalent-PGA lognormal form with a dispersion of
0.64, for wood frame (W2), concrete shear wall (C2L) and reinforced masonry (RM1L) at high-code,
moderate-code and pre-code design levels.

For the scenario, exposure counts use the mapped median intensity as is. Damage probabilities treat
shaking at each facility as lognormal around the mapped median, using the ShakeMap's own
uncertainty grids, so a facility just under a threshold still carries some chance of damage.

The appendix step compares tract-level social vulnerability with hazard. The two are close to
unrelated (rank correlation of -0.12), and I never multiply vulnerability into a rate.

## Data sources

CMS Nursing Home Provider Information (October 2026), the U.S. Census Bureau geocoder, the USGS
National Seismic Hazard Model 2023, the USGS HayWired scenario ShakeMap, the FEMA Hazus 6.1
Earthquake Model Technical Manual and the CDC/ATSDR Social Vulnerability Index 2022.

## Citing and contact

Kyra Jun, Harvard College. Citation details are in [`CITATION.cff`](CITATION.cff). The code is
under the MIT license; the input data are public products of the agencies above.
