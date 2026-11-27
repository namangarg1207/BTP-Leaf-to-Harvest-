"""Within-district rank correlation with season-bootstrap intervals (Section 5.5)."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata


def spearman(x, y) -> float:
    x, y = rankdata(x), rankdata(y)
    if x.std() == 0 or y.std() == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


def demean(df: pd.DataFrame, col: str) -> np.ndarray:
    return (df[col] - df.groupby(["state", "district"])[col].transform("mean")).to_numpy()


def residualise(v: np.ndarray, controls: np.ndarray) -> np.ndarray:
    X = np.column_stack([np.ones(len(v)), controls])
    beta, *_ = np.linalg.lstsq(X, v, rcond=None)
    return v - X @ beta


def _stat(x, y, ctrl, partial):
    if partial:
        x, y = residualise(x, ctrl), residualise(y, ctrl)
    return spearman(x, y)


def corr_with_ci(df: pd.DataFrame, index_col: str, controls=("rain_mm", "mean_temp"),
                 anomaly_col="anomaly", n_boot=2000, seed=0):
    """Returns (rho, ci, partial_rho, partial_ci). Resamples whole seasons, as the report does."""
    x, y = demean(df, index_col), demean(df, anomaly_col)
    ctrl = np.column_stack([demean(df, c) for c in controls]) if controls else None
    seasons = df["year"].to_numpy()
    useasons = np.unique(seasons)
    rows = {s: np.nonzero(seasons == s)[0] for s in useasons}
    rng = np.random.default_rng(seed)
    out = {}
    for partial in ((False, True) if controls else (False,)):
        point = _stat(x, y, ctrl, partial)
        draws = []
        for _ in range(n_boot):
            pick = np.concatenate([rows[s] for s in rng.choice(useasons, len(useasons))])
            draws.append(_stat(x[pick], y[pick], ctrl[pick] if ctrl is not None else None, partial))
        out[partial] = (point, tuple(np.nanpercentile(draws, [2.5, 97.5])))
    if not controls:
        return out[False] + (None, None)
    return out[False] + out[True]
