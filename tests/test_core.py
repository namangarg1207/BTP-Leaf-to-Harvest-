import numpy as np
import pandas as pd
from PIL import Image

from btp import config as C
from btp.dhash import dhash, group_ids, near_duplicate_pairs, stratified_group_split
from btp.indices import daily_table, dsv, season_indices
from btp.panel import add_trend_anomaly, build_panel
from btp.stats import corr_with_ci


def test_dhash_groups_resaved_copies(tmp_path):
    rng = np.random.default_rng(0)
    base = (rng.random((64, 64, 3)) * 255).astype("uint8")
    other = (rng.random((64, 64, 3)) * 255).astype("uint8")
    Image.fromarray(base).save(tmp_path / "a.png")
    Image.fromarray(base).save(tmp_path / "a_copy.jpg", quality=92)      # re-saved copy
    Image.fromarray(other).save(tmp_path / "b.png")
    h = [dhash(tmp_path / n) for n in ("a.png", "a_copy.jpg", "b.png")]
    g = group_ids(3, near_duplicate_pairs(h))
    assert g[0] == g[1] and g[0] != g[2]


def test_split_keeps_groups_together_and_ratios():
    labels = np.repeat(["x", "y"], 500)
    groups = np.concatenate([np.arange(500) // 2, 1000 + np.arange(500) // 5])
    s = stratified_group_split(labels, groups)
    for g in np.unique(groups):
        assert len(set(s[groups == g])) == 1
    frac = pd.Series(s).value_counts(normalize=True)
    assert abs(frac["train"] - 0.7) < 0.03 and abs(frac["test"] - 0.2) < 0.03


def test_wallin_table7():
    # band 7.2-11.6: 16h -> 1, 19h -> 2, 22h -> 3, 25h -> 4 ; below 16h -> 0
    assert list(dsv([15, 16, 19, 22, 25], [10] * 5)) == [0, 1, 2, 3, 4]
    assert list(dsv([13, 16, 19, 22], [13] * 4)) == [1, 2, 3, 4]      # 11.7-15.5
    assert list(dsv([10, 13, 16, 19], [20] * 4)) == [1, 2, 3, 4]      # 15.6-26.6
    assert dsv([24], [5.0])[0] == 0 and dsv([24], [30.0])[0] == 0     # outside bands


def _hourly(year, rh_night, t_night, days=120):
    idx = pd.date_range(f"{year}-11-01", periods=24 * days, freq="h")
    h = idx.hour
    rh = np.where((h < rh_night) | (h >= 24), 95.0, 60.0)
    return pd.DataFrame({"T": t_night, "RH": rh, "P": 0.0}, index=idx)


def test_potato_indices_on_synthetic_season():
    hourly = _hourly(2010, rh_night=20, t_night=12.0)      # 20 humid hours/day at 12 C, Tmin 12
    r = season_indices(daily_table(hourly), "potato", 2010)
    days = (pd.Timestamp(2011, 2, 15) - pd.Timestamp(2010, 11, 15)).days + 1
    assert r["hutton_days"] == days                         # Tmin >= 10 and >= 6 humid hours
    assert r["dsv"] == 3 * days                             # 20 h at 12 C -> DSV 3 (19-21 h band)


def test_season_skipped_when_weather_missing():
    hourly = _hourly(2010, 20, 12.0, days=30)
    assert season_indices(daily_table(hourly), "potato", 2010) is None


def test_panel_cleaning_and_anomaly():
    rows = []
    for d in ("A", "B", "C"):
        for y in range(2001, 2020):
            rows.append(("West Bengal", d, y, "Whole Year", "Potato", 2000.0, 2000.0 * (15 + 0.2 * (y - 2001))))
    rows.append(("West Bengal", "A", 2005, "Whole Year", "Potato", 2000.0, 2000.0 * 400))   # unit error
    apy = pd.DataFrame(rows, columns=list(C.APY_COLS.values()))
    from btp.panel import load_apy
    apy.to_csv("/tmp/apy_test.csv", index=False)
    p = build_panel(load_apy("/tmp/apy_test.csv"), "potato")
    n = p.groupby("district").size()
    assert n["B"] == 19 and n["C"] == 19 and n["A"] == 18          # A loses its impossible 2005
    assert 2005 not in set(p[p.district == "A"].year)
    p = add_trend_anomaly(p)
    assert abs(p.anomaly.mean()) < 0.05 and p.anomaly.abs().max() < 0.2


def test_bootstrap_detects_planted_relationship():
    rng = np.random.default_rng(1)
    rows = []
    for d in range(30):
        for y in range(2001, 2015):
            x = rng.normal()
            rows.append(("S", f"d{d}", y, x, -0.5 * x + rng.normal(), rng.normal(), rng.normal()))
    df = pd.DataFrame(rows, columns=["state", "district", "year", "idx", "anomaly", "rain_mm", "mean_temp"])
    rho, ci, prho, pci = corr_with_ci(df, "idx", n_boot=200)
    assert rho < -0.3 and ci[1] < 0 and prho < -0.3
    df["idx"] = rng.normal(size=len(df))                    # no relationship -> interval covers 0
    rho, ci, *_ = corr_with_ci(df, "idx", n_boot=200)
    assert ci[0] < 0 < ci[1]
