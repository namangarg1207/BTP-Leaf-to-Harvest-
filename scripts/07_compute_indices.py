"""Season totals of the four disease-pressure indices for every district with downloaded weather.
Output: data/processed/disease_indices_{potato,maize}.csv"""
import pandas as pd
from tqdm import tqdm

from btp import config as C
from btp.indices import daily_table, season_indices
from btp.weather import load_cell

dist = pd.read_csv(C.PROCESSED / "districts.csv")
dist = dist[dist.placed]
daily_cache = {}
for crop in C.CROPS:
    panel = pd.read_csv(C.PROCESSED / f"yield_panel_{crop}.csv")[["state", "district", "year"]]
    panel = panel.merge(dist, on=["state", "district"])
    rows = []
    for (s, dname, lat, lon), g in tqdm(panel.groupby(["state", "district", "cell_lat", "cell_lon"]), desc=crop):
        key = (lat, lon)
        if key not in daily_cache:
            h = load_cell(lat, lon)
            daily_cache[key] = None if h is None else daily_table(h)
        daily = daily_cache[key]
        if daily is None:
            continue                                  # cell not downloaded yet
        for y in g.year.astype(int):
            r = season_indices(daily, crop, y)
            if r:
                rows.append({"state": s, "district": dname, "year": y, **r})
    out = pd.DataFrame(rows)
    out.to_csv(C.PROCESSED / f"disease_indices_{crop}.csv", index=False)
    print(crop, len(out), "district-seasons,", out[["state", "district"]].drop_duplicates().shape[0], "districts")
