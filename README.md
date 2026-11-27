# From Leaf to Harvest: Phase I code

Disease-aware crop yield prediction for potato and maize, combining leaf-image diagnosis with
weather-driven disease pressure. B.Tech Project-I (CO401), Delhi Technological University.
Authors: Naman Garg (23/CS/272), Mansoor Alam (23/CS/246). Supervisor: Dr. Manoj Sethi.

This repository holds the **Phase I** pipeline: dataset download and audit, the district yield panel,
disease-pressure indices from hourly weather, and the first index-vs-yield analysis. No classifier or
yield model is trained in Phase I; those are Phase II (see the report).

## Layout

```
src/btp/            importable modules (config, dhash, class_map, panel, indices, geo, weather, soil, stats)
scripts/            numbered pipeline steps, run in order
tests/              unit tests on synthetic data (pytest)
data/raw/           downloaded datasets   (git-ignored)
data/cache/         API caches            (git-ignored)
data/interim/       hashes, duplicate pairs (git-ignored)
data/processed/     small derived tables  (committed)
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate     # Python 3.10+ (report used 3.12)
pip install -r requirements.txt
pip install -e .
pytest -q                                             # 7 tests, no data needed
```

## Pipeline

| Step | Command | What it does | Report |
|---|---|---|---|
| 1 | `bash scripts/01_get_leaf_data.sh` | Clones PlantDoc and PlantVillage into `data/raw/` | 4.2 |
| 2 | `python scripts/02_audit_leaf_datasets.py` | dHash duplicate audit, label conflicts, duplicate-aware 70/10/20 split | 4.3, 5.2 |
| 3 | `python scripts/03_build_yield_panel.py data/raw/apy.csv` | Cleans APY into the potato and maize panels, adds trend anomaly | 4.5, 5.3 |
| 4 | `python scripts/04_geocode_districts.py` | Open-Meteo geocoding and MERRA-2 cell assignment | 4.5, 4.6 |
| 5 | `python scripts/05_fetch_weather.py` | NASA POWER hourly weather per cell (restartable) | 4.6 |
| 6 | `python scripts/06_fetch_soil.py` | SoilGrids 2.0 topsoil per district (restartable, slow) | 4.6 |
| 7 | `python scripts/07_compute_indices.py` | Wallin DSV, Hutton days, leaf-blight days, grey-leaf-spot days | 4.6, 5.4 |
| 8 | `python scripts/08_index_yield_analysis.py` | Within-district Spearman with season-bootstrap CIs and partial correlation | 5.5 |

Targets to compare against after running (values from the report): 230 PlantVillage near-duplicates;
PlantDoc 2,570 photos in the 27 classes, 38 within-class pairs, 35 conflicting-label pairs, 15 pairs across the
official split; 145 potato / 180 maize districts; 285 of 290 districts placed on the map; Hutton days for
potato rho = -0.18 [-0.35, 0.01].

## Datasets (not stored in this repo)

All are public. See `data/README.md` for sources, licences and why they are not committed.

- PlantVillage (54,305 photos, 38 classes) and PlantDoc (27 matched classes)
- APY district statistics, Ministry of Agriculture and Farmers Welfare (you must download the csv yourself)
- NASA POWER hourly weather, SoilGrids 2.0 topsoil, Open-Meteo geocoding (fetched by the scripts)

## Read before trusting the numbers

This code was **reconstructed from the methods written in the report**, not copied from the original
Phase I scripts. It has unit tests on synthetic data, but steps 1, 2 and 4 to 6 (real images and live
APIs) were not run when it was written. Check these things first:

1. **APY column names.** `src/btp/config.py` (`APY_COLS`) assumes `State_Name, District_Name, Crop_Year,
   Season, Crop, Area, Production`. Edit it to match your file.
2. **Potato states.** The report says "twelve plains states" without listing them. `POTATO_STATES` in
   `config.py` is a guess; replace it with the list you used.
3. **Daily minimum temperature** for Hutton days is derived from the hourly series here; the report
   downloaded daily minimums separately. Values can differ slightly.
4. **Hutton days** follow the per-day definition in Table 8 of the report (Tmin >= 10 C and >= 6 humid hours).
5. **PlantDoc counts** depend on the file system: on a case-insensitive file system some file names
   collide, which is why the report has 2,570 rather than 2,598 photos.
6. **API limits.** SoilGrids allows roughly 5 requests a minute, so step 6 takes about an hour for 285 districts.

If your numbers differ from the report, compare against your original scripts before changing the report.
