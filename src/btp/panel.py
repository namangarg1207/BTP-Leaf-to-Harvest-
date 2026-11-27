"""District yield panel (Section 4.5) and trend anomaly (Eq. 4.4)."""
import numpy as np
import pandas as pd

from . import config as C


def load_apy(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    m = {v: k for k, v in C.APY_COLS.items()}
    df = df.rename(columns=m)[list(C.APY_COLS)]
    for col in ("state", "district", "season", "crop"):
        df[col] = df[col].astype(str).str.strip()
    df["year"] = pd.to_numeric(df["year"].astype(str).str[:4], errors="coerce")
    for col in ("area", "production"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def build_panel(apy: pd.DataFrame, crop: str) -> pd.DataFrame:
    """Return cleaned district-year rows (state, district, year, area, production, yield)."""
    r = C.CROPS[crop]
    d = apy[apy.crop.str.lower() == r["apy_crop"].lower()].copy()
    if crop == "potato":
        d = d[d.state.isin(C.POTATO_STATES)]            # plains states only
    if r["seasons"]:
        d = d[d.season.str.lower().isin([s.lower() for s in r["seasons"]])]
    d = d[(d.year >= C.FIRST_SEASON) & (d.year <= C.LAST_SEASON)]
    d = d.dropna(subset=["area", "production"])
    d = d[d.area > 0]

    # sum all seasons within a district-year (matters for potato)
    d = (d.groupby(["state", "district", "year"], as_index=False)[["area", "production"]].sum())
    d["yield"] = d.production / d.area                  # t/ha (APY: tonnes and hectares)

    lo, hi = r["yield_range"]
    med = d.groupby(["state", "district"])["yield"].transform("median")
    bad = (d["yield"] < lo) | (d["yield"] > hi) | (d["yield"] > C.MEDIAN_FACTOR * med) \
        | (d["yield"] < med / C.MEDIAN_FACTOR)
    d.attrs["dropped"], d.attrs["total"] = int(bad.sum()), len(d)
    d = d[~bad]

    g = d.groupby(["state", "district"])
    keep = (g["year"].transform("count") >= C.MIN_SEASONS) & (g["area"].transform("mean") >= r["min_area"])
    return d[keep].reset_index(drop=True)


def add_trend_anomaly(panel: pd.DataFrame, train_max_year: int | None = None) -> pd.DataFrame:
    """a = y / trend - 1, trend = linear fit on the district's own seasons.
    In Phase II pass train_max_year so the trend uses training seasons only."""
    if panel.empty:
        return panel.assign(trend=[], trend_pct_per_year=[], anomaly=[])
    out = []
    for _, g in panel.groupby(["state", "district"]):
        fit = g if train_max_year is None else g[g.year <= train_max_year]
        slope, icpt = np.polyfit(fit.year, fit["yield"], 1)
        g = g.assign(trend=slope * g.year + icpt)
        g["trend_pct_per_year"] = 100 * slope / g["yield"].mean()
        out.append(g)
    res = pd.concat(out, ignore_index=True)
    res["anomaly"] = res["yield"] / res["trend"] - 1
    return res


def summarise(panel: pd.DataFrame) -> dict:
    """Numbers of Table 12."""
    if panel.empty:
        return {"districts": 0, "district_seasons": 0}
    per_d = panel.groupby(["state", "district"])["trend_pct_per_year"].first()
    return {
        "districts": panel.groupby(["state", "district"]).ngroups,
        "district_seasons": len(panel),
        "median_yield_t_ha": round(panel.groupby(["state", "district"])["yield"].median().median(), 2),
        "median_trend_pct_per_year": round(per_d.median(), 2),
        "anomaly_sd_pct": round(100 * panel.anomaly.std(), 1),
        "pct_seasons_below_-15": round(100 * (panel.anomaly < -0.15).mean(), 1),
    }
