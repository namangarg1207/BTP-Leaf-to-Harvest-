"""Build the cleaned potato and maize district panels from the APY csv (Section 4.5, Table 12).

Usage: python scripts/03_build_yield_panel.py data/raw/apy.csv
Outputs: data/processed/yield_panel_{potato,maize}.csv, panel_summary.json
"""
import json
import sys

from btp import config as C
from btp.panel import add_trend_anomaly, build_panel, load_apy, summarise

apy = load_apy(sys.argv[1])
print(f"APY rows: {len(apy):,}")
C.PROCESSED.mkdir(parents=True, exist_ok=True)
summary = {}
for crop in C.CROPS:
    p = build_panel(apy, crop)
    print(f"{crop}: dropped {p.attrs['dropped']} of {p.attrs['total']} district-years as impossible")
    p = add_trend_anomaly(p)
    p.to_csv(C.PROCESSED / f"yield_panel_{crop}.csv", index=False)
    summary[crop] = summarise(p)
(C.PROCESSED / "panel_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
