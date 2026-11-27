"""NASA POWER hourly weather, cached per cell and year so downloads can be stopped and restarted."""
import time

import pandas as pd
import requests

from . import config as C

URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"
PARAMS = "T2M,RH2M,PRECTOTCORR"


def cell_dir(lat, lon):
    return C.CACHE / "power" / f"{lat:+.3f}_{lon:+.4f}"


def fetch_year(lat, lon, year, retries=4) -> pd.DataFrame:
    f = cell_dir(lat, lon) / f"{year}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    end = f"{year}0228" if year == C.WEATHER_LAST_YEAR else f"{year}1231"
    q = dict(parameters=PARAMS, community="AG", longitude=lon, latitude=lat,
             start=f"{year}0101", end=end, format="JSON", **{"time-standard": "LST"})
    for k in range(retries):
        try:
            r = requests.get(URL, params=q, timeout=120)
            r.raise_for_status()
            p = r.json()["properties"]["parameter"]
            break
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(5 * (k + 1))
    df = pd.DataFrame({"T": p["T2M"], "RH": p["RH2M"], "P": p["PRECTOTCORR"]})
    df.index = pd.to_datetime(df.index, format="%Y%m%d%H")
    df = df.where(df > -900)                      # POWER fill value is -999
    f.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(f)
    return df


def load_cell(lat, lon) -> pd.DataFrame | None:
    """Concatenate cached years; None if the cell has not been downloaded."""
    d = cell_dir(lat, lon)
    files = sorted(d.glob("*.parquet")) if d.exists() else []
    expected = C.WEATHER_LAST_YEAR - C.WEATHER_FIRST_YEAR + 1
    if len(files) < expected:
        return None
    return pd.concat([pd.read_parquet(f) for f in files]).sort_index()


def fetch_cell(lat, lon):
    for y in range(C.WEATHER_FIRST_YEAR, C.WEATHER_LAST_YEAR + 1):
        fetch_year(lat, lon, y)
