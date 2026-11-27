"""SoilGrids 2.0 topsoil properties at each district point. Output: data/processed/soil.csv.
The public API is rate-limited (about 5 requests a minute), so this is slow but restartable."""
import time

import pandas as pd
from tqdm import tqdm

from btp import config as C
from btp.geo import norm
from btp.soil import fetch_point

d = pd.read_csv(C.PROCESSED / "districts.csv")
d = d[d.placed]
rows = []
for r in tqdm(list(d.itertuples()), desc="soil"):
    f = C.CACHE / "soil" / f"{norm(r.state)}__{norm(r.district)}.json"
    fresh = not f.exists()
    props = fetch_point(r.lat, r.lon, f)
    rows.append({"state": r.state, "district": r.district, **props})
    if fresh:
        time.sleep(12)
pd.DataFrame(rows).to_csv(C.PROCESSED / "soil.csv", index=False)
