"""SoilGrids 2.0 topsoil (0-30 cm thickness-weighted mean) for one point."""
import json
import time

import requests

from . import config as C

URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"


def fetch_point(lat, lon, cache_file, retries=4):
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    params = [("lon", lon), ("lat", lat), ("value", "mean")]
    params += [("property", p) for p in C.SOIL_PROPS] + [("depth", d) for d in C.SOIL_DEPTHS]
    for k in range(retries):
        try:
            r = requests.get(URL, params=params, timeout=120)
            r.raise_for_status()
            layers = r.json()["properties"]["layers"]
            break
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(15 * (k + 1))
    out = {}
    for layer in layers:
        f = layer["unit_measure"].get("d_factor", 1) or 1       # mapped units -> conventional units
        num = den = 0.0
        for dep in layer["depths"]:
            v = dep["values"].get("mean")
            if v is None:
                continue
            w = C.SOIL_DEPTHS[dep["label"]]
            num += w * v / f
            den += w
        out[layer["name"]] = num / den if den else None
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(out))
    return out
