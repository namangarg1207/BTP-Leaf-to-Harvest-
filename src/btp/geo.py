"""Geocoding (Open-Meteo) and NASA POWER grid cells."""
import json
import re
import time

import requests

from . import config as C

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"


def norm(s: str) -> str:
    return re.sub(r"[^a-z]", "", str(s).lower())


def snap_to_cell(lat: float, lon: float):
    """Centre of the MERRA-2 0.5 x 0.625 degree cell containing the point."""
    return round(round(lat / C.CELL_LAT) * C.CELL_LAT, 3), round(round(lon / C.CELL_LON) * C.CELL_LON, 4)


def geocode_district(state: str, district: str, cache_dir):
    """Place a district at its headquarters town, restricted to the right state."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / f"{norm(state)}__{norm(district)}.json"
    if f.exists():
        res = json.loads(f.read_text())
    else:
        r = requests.get(GEOCODE_URL, params=dict(name=district.title(), count=20,
                         country_code="IN", language="en", format="json"), timeout=30)
        r.raise_for_status()
        res = r.json().get("results", [])
        f.write_text(json.dumps(res))
        time.sleep(0.2)
    for hit in res:                      # first hit whose admin1 (state) matches
        if norm(hit.get("admin1", "")) == norm(state):
            return hit["latitude"], hit["longitude"]
    return None
