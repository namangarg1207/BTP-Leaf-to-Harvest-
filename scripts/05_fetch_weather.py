"""Download NASA POWER hourly weather per MERRA-2 cell. Restartable: finished cell-years are skipped.
Usage: python scripts/05_fetch_weather.py [--max-cells N]
(Phase I fetched 97 of 246 cells before pausing; run without --max-cells to complete the rest.)"""
import argparse

import pandas as pd
from tqdm import tqdm

from btp import config as C
from btp.weather import fetch_cell

ap = argparse.ArgumentParser()
ap.add_argument("--max-cells", type=int, default=None)
a = ap.parse_args()

d = pd.read_csv(C.PROCESSED / "districts.csv")
cells = d[d.placed][["cell_lat", "cell_lon"]].drop_duplicates().itertuples(index=False)
cells = list(cells)[: a.max_cells]
for lat, lon in tqdm(cells, desc="cells"):
    try:
        fetch_cell(lat, lon)
    except Exception as e:                      # keep going; rerun later picks up the rest
        print(f"cell {lat},{lon} failed: {e}")
