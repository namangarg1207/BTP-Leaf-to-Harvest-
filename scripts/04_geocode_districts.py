"""Place each panel district at its headquarters town (Open-Meteo) and assign its MERRA-2 cell.
Output: data/processed/districts.csv  (state, district, lat, lon, cell_lat, cell_lon, placed)"""
import pandas as pd
from tqdm import tqdm

from btp import config as C
from btp.geo import geocode_district, snap_to_cell

ds = pd.concat([pd.read_csv(C.PROCESSED / f"yield_panel_{c}.csv")[["state", "district"]]
                for c in C.CROPS]).drop_duplicates().reset_index(drop=True)
rows = []
for s, d in tqdm(list(ds.itertuples(index=False)), desc="geocode"):
    hit = geocode_district(s, d, C.CACHE / "geocode")
    if hit is None:
        rows.append((s, d, None, None, None, None, False))
    else:
        cl, co = snap_to_cell(*hit)
        rows.append((s, d, hit[0], hit[1], cl, co, True))
out = pd.DataFrame(rows, columns=["state", "district", "lat", "lon", "cell_lat", "cell_lon", "placed"])
out.to_csv(C.PROCESSED / "districts.csv", index=False)
print(f"placed {out.placed.sum()} of {len(out)} districts; {out[out.placed][['cell_lat','cell_lon']].drop_duplicates().shape[0]} cells")
