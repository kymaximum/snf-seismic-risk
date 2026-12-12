# Data

Every input is public. The raw files are not committed (one is 112 MB); put them in `data/raw/`
under the names below. The small derived tables in `data/derived/` are committed, so steps 3, 4
and 6 run without any download (`scripts/run_all.py` skips the others until their files are here).

| File in `data/raw/` | What it is | Where to get it |
|---|---|---|
| `4pq5-n9py_2026-10-01_NH_ProviderInfo_Oct2026.csv` | CMS Nursing Home Provider Information, October 2026 release (9,218,563 bytes; SHA-256 begins `ab70309ae6f0ee86`) | CMS Provider Data Catalog, archived data, nursing homes, archive `nursing-homes_2026-10-28.zip`: <https://data.cms.gov/provider-data/archived-data/nursing-homes> |
| `GeocodeResults.csv` | Census batch geocoder output for the 1,165 California addresses (benchmark Public_AR_Current, run 11 December 2026) | Upload `data/derived/geocoder_input.csv` at <https://geocoding.geo.census.gov/geocoder/locations/addressbatch?form> |
| `nshm_conus_2023R2_vs760_PGA_curves.csv` | NSHM CONUS 2023.R2 mean hazard curves, PGA, Vs30 = 760 m/s, 0.05 degree grid. This is `vs30-760/PGA/curves.csv` inside `conus_2023.R2-MPRS-scBC-vs760-0p05.zip` | USGS data release, <https://doi.org/10.5066/P14VGAV4> |
| `haywired_grid.xml`, `haywired_uncertainty.xml` | HayWired M7.05 scenario ShakeMap, version 33 (`grid.xml`, `uncertainty.xml`) | <https://earthquake.usgs.gov/scenarios/eventpage/ushaywiredm7.05_se> |
| `GeocodeResults_geographies.csv` | Census batch geocoder "Find Geographies" output for the same addresses (adds state, county and tract codes) | Upload `data/derived/geocoder_input.csv` at <https://geocoding.geo.census.gov/geocoder/geographies/addressbatch?form> |
| `SVI_2022_US.csv` | CDC/ATSDR Social Vulnerability Index 2022, U.S. census tracts (61 MB) | <https://www.atsdr.cdc.gov/place-health/php/svi/svi-data-documentation-download.html> |
| `bssc2014_hnhs_grid.xml`, `bssc2014_hnhs_uncertainty.xml` | Optional: BSSC 2014 Hayward-Rodgers Creek HN+HS M7.32 scenario ShakeMap | USGS scenario catalog |
| `legacy_hnhs_grid.xml`, `legacy_hnhs_uncertainty.xml` | Optional: legacy Hayward HN+HS M7.0 scenario ShakeMap | USGS scenario catalog |

Fragility parameters are typed into `snfrisk/config.py` from the Hazus 6.1 Earthquake Model Technical
Manual, Tables 5-37, 5-38 and 5-40 (FEMA, July 2024).

## Derived files (committed)

- `facilities.csv`: the inventory, one row per CMS record, with the coordinate used and its source.
- `geocoder_input.csv`: the address file sent to the Census geocoder.
- `hazard_curves_at_facilities.csv`: the hazard curve at each facility (20 PGA levels).
- `hazard_summary.csv`: PGA at 2% and 10% probability of exceedance in 50 years.
- `svi_2022_california_tracts.csv`: overall SVI percentile (national ranking) for California tracts.
- `california_outline.csv`, `california_counties.csv`: boundaries for the maps, simplified from the
  U.S. county shapefile distributed with the `basemap-data` Python package.

## Coordinates

CMS publishes longitudes rounded to 0.01 degrees. The inventory uses the Census geocoder coordinate
where the address matched (1,127 facilities) and the CMS coordinate otherwise (38 facilities).
Four facilities have no certified-bed count in this release and are carried with zero beds.
