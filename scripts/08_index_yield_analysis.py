"""Within-district Spearman correlation between each index and the yield anomaly, with 95% intervals
from resampling whole seasons, plus a partial correlation controlling for season rain and mean
temperature (Section 5.5, Table 13). Output: data/processed/table13_index_vs_anomaly.csv"""
import pandas as pd

from btp import config as C
from btp.stats import corr_with_ci

INDICES = {"potato": ["dsv", "hutton_days", "rain_mm"],
           "maize": ["leaf_blight_days", "gls_days", "rain_mm"]}
rows = []
for crop, cols in INDICES.items():
    panel = pd.read_csv(C.PROCESSED / f"yield_panel_{crop}.csv")
    idx = pd.read_csv(C.PROCESSED / f"disease_indices_{crop}.csv")
    df = panel.merge(idx, on=["state", "district", "year"])
    for col in cols:
        ctrl = () if col == "rain_mm" else ("rain_mm", "mean_temp")      # rain is the reference row
        rho, ci, prho, pci = corr_with_ci(df, col, controls=ctrl, n_boot=C.BOOTSTRAPS)
        rows.append(dict(crop=crop, index=col, seasons=len(df),
                         districts=df[["state", "district"]].drop_duplicates().shape[0],
                         mean=df[col].mean(), sd=df[col].std(), rho=rho, rho_lo=ci[0], rho_hi=ci[1],
                         partial=prho, partial_lo=None if pci is None else pci[0],
                         partial_hi=None if pci is None else pci[1]))
out = pd.DataFrame(rows).round(3)
out.to_csv(C.PROCESSED / "table13_index_vs_anomaly.csv", index=False)
print(out.to_string(index=False))
