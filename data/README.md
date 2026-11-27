# Data

Nothing in `raw/`, `cache/` or `interim/` is committed: the files are large, public and re-downloadable,
and GitHub rejects single files over 100 MB. `processed/` holds the small tables that the later
steps and the report figures read; commit those after you run the pipeline.

| Source | Where it comes from | Licence | Goes to |
|---|---|---|---|
| PlantVillage | https://github.com/spMohanty/PlantVillage-Dataset (`raw/color`, `raw/segmented`) | Public research dataset | `raw/PlantVillage-Dataset/` |
| PlantDoc | https://github.com/pratikkayal/PlantDoc-Dataset | CC BY 4.0 | `raw/PlantDoc-Dataset/` |
| APY statistics | Directorate of Economics and Statistics, Ministry of Agriculture and Farmers Welfare (data.gov.in) | Government Open Data Licence | `raw/apy.csv` (manual download) |
| NASA POWER | https://power.larc.nasa.gov/ (MERRA-2 reanalysis, hourly point API) | Free, no key | `cache/power/` |
| SoilGrids 2.0 | https://rest.isric.org/soilgrids/v2.0/ | CC BY 4.0 | `cache/soil/` |
| Open-Meteo geocoding | https://geocoding-api.open-meteo.com/ | Free for non-commercial use | `cache/geocode/` |

## Files written to `processed/`

| File | Step | Content |
|---|---|---|
| `audit_summary.json` | 2 | Counts of Table 11 |
| `plantvillage_split.csv` | 2 | Photo path, class, duplicate group, train/val/test |
| `yield_panel_potato.csv`, `yield_panel_maize.csv` | 3 | Cleaned district-seasons with trend and anomaly |
| `panel_summary.json` | 3 | Numbers of Table 12 |
| `districts.csv` | 4 | Latitude, longitude and MERRA-2 cell of each district |
| `soil.csv` | 6 | Six topsoil properties per district |
| `disease_indices_potato.csv`, `disease_indices_maize.csv` | 7 | Season totals of the four indices |
| `table13_index_vs_anomaly.csv` | 8 | Correlations and 95% intervals |

If you want the image datasets under version control anyway, use Git LFS or DVC with a remote;
do not commit them to plain git.
