"""Disease-pressure indices from hourly weather (Section 4.6, Tables 7 and 8)."""
import numpy as np
import pandas as pd

# (lower, upper-exclusive, hours-with-RH>=90 needed for DSV 1,2,3,4).
# Table 7 bands are 7.2-11.6, 11.7-15.5, 15.6-26.6 degC; edges are closed at one decimal.
DSV_BANDS = [(7.2, 11.65, (16, 19, 22, 25)),
             (11.65, 15.55, (13, 16, 19, 22)),
             (15.55, 26.65, (10, 13, 16, 19))]


def daily_table(hourly: pd.DataFrame) -> pd.DataFrame:
    """hourly: datetime index, columns T (degC), RH (%), optional P (mm)."""
    d = hourly.copy()
    d["humid"] = d["RH"] >= 90
    d["date"] = d.index.normalize()
    g = d.groupby("date")
    out = pd.DataFrame({"h90": g["humid"].sum(), "tmin": g["T"].min(), "tmean": g["T"].mean(),
                        "n": g["T"].count()})
    out["t_h90"] = d.loc[d.humid].groupby("date")["T"].mean()      # mean T of the humid hours
    out["rain"] = g["P"].sum() if "P" in d else np.nan
    return out


def dsv(h90, t_h90) -> np.ndarray:
    """Wallin daily severity value, 0-4 (Table 7)."""
    h = np.nan_to_num(np.asarray(h90, dtype=float))
    t = np.asarray(t_h90, dtype=float)
    out = np.zeros(h.shape, dtype=int)
    for lo, hi, thr in DSV_BANDS:
        m = (t >= lo) & (t < hi)
        out[m] = sum((h[m] >= x).astype(int) for x in thr)
    return out


def season_window(crop: str, year: int):
    if crop == "potato":
        return pd.Timestamp(year, 11, 15), pd.Timestamp(year + 1, 2, 15)
    return pd.Timestamp(year, 7, 1), pd.Timestamp(year, 9, 30)


def season_indices(daily: pd.DataFrame, crop: str, year: int, min_cover: float = 0.9):
    """Season totals of the Table 8 indices, or None if the weather record is too gappy."""
    start, end = season_window(crop, year)
    w = daily.loc[start:end]
    if len(w) < min_cover * ((end - start).days + 1):
        return None
    out = {"rain_mm": float(w.rain.sum()), "mean_temp": float(w.tmean.mean())}
    if crop == "potato":
        out["dsv"] = int(dsv(w.h90.values, w.t_h90.values).sum())
        out["hutton_days"] = int(((w.tmin >= 10) & (w.h90 >= 6)).sum())
    else:
        out["leaf_blight_days"] = int(((w.h90 >= 6) & w.t_h90.between(18, 27)).sum())
        out["gls_days"] = int(((w.h90 >= 11) & w.t_h90.between(22, 30)).sum())
    return out


def gdd(tmax, tmin, base, cap=30.0):
    """Growing degree days, Eq. 4.6 (cap=30 for maize; potato uses base 7)."""
    tmax, tmin = np.asarray(tmax, float), np.asarray(tmin, float)
    return np.maximum(0, (np.minimum(tmax, cap) + np.maximum(tmin, base)) / 2 - base).sum()
