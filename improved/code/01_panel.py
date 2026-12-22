"""Step 1. Merge-level records to the balanced firm-by-week panel of Section 5.1 (PDF pp. 14-15 and 28).

Input: a CSV with one row per merge (layout in out/layout.md): firm_id, group (eligible or baseline), merge_date
(or week_start), lines_edited, files_touched, is_revert (0/1), is_bugfix (0/1).
Output: a CSV with one row per firm and week: merges, lines_k (thousands, lines per merge winsorized at the right
tail before the weekly sum), revert_rate and bugfix_rate (percent of the week's merges), lines_per_merge,
files_per_merge (means of the week's merges, same winsorizing for lines).

Usage: python3 01_panel.py MERGES.csv PANEL.csv [--winsor pooled|firm|none] [--pct 0.99]
"""
import argparse
import numpy as np
import pandas as pd
import common as c

ap = argparse.ArgumentParser()
ap.add_argument("merges")
ap.add_argument("panel")
ap.add_argument("--winsor", default="pooled", choices=["pooled", "firm", "none"])
ap.add_argument("--pct", type=float, default=0.99)
a = ap.parse_args()

m = c.read_table(a.merges)
need = {"firm_id", "group", "lines_edited", "files_touched", "is_revert", "is_bugfix"}
missing = need - set(m.columns)
if missing:
    raise SystemExit(f"missing columns: {sorted(missing)}")
if "week_start" in m.columns:
    m["week"] = pd.to_datetime(m["week_start"])
else:
    m["week"] = c.week_start(m["merge_date"])
weeks = c.all_weeks()
m = m[m["week"].isin(weeks)].copy()

lines = m["lines_edited"].astype(float)
if a.winsor == "pooled":
    m["lines_w"] = lines.clip(upper=lines.quantile(a.pct))
elif a.winsor == "firm":
    cap = m.groupby("firm_id")["lines_edited"].transform(lambda s: s.astype(float).quantile(a.pct))
    m["lines_w"] = np.minimum(lines, cap)
else:
    m["lines_w"] = lines

g = m.groupby(["firm_id", "week"])
wk = pd.DataFrame({
    "merges": g.size(),
    "lines_k": g["lines_w"].sum() / 1000.0,
    "revert_rate": g["is_revert"].mean() * 100.0,
    "bugfix_rate": g["is_bugfix"].mean() * 100.0,
    "lines_per_merge": g["lines_w"].mean(),
    "files_per_merge": g["files_touched"].mean(),
})
firms = m.groupby("firm_id")["group"].first()
if firms.groupby(level=0).size().max() != 1 or m.groupby("firm_id")["group"].nunique().max() != 1:
    raise SystemExit("a firm has more than one group label")
idx = pd.MultiIndex.from_product([firms.index, weeks], names=["firm_id", "week"])
panel = wk.reindex(idx)
# a firm-week with no merge: zero merges and zero lines; the rates and per-merge means stay missing
panel["merges"] = panel["merges"].fillna(0).astype(int)
panel["lines_k"] = panel["lines_k"].fillna(0.0)
panel = panel.reset_index()
panel["group"] = panel["firm_id"].map(firms)
panel["eligible"] = (panel["group"] == "eligible").astype(int)
panel["week_index"] = ((panel["week"] - c.FIRST_WEEK).dt.days // 7).astype(int)
panel["rel_week"] = ((panel["week"] - c.BETA_WEEK).dt.days // 7).astype(int)
panel["period"] = np.select(
    [panel["week"] < c.BETA_WEEK, panel["week"] < c.FULL_WEEK], ["pre_beta", "beta_to_full"], "post_full")
panel.to_csv(a.panel, index=False)
print(f"panel: {panel['firm_id'].nunique()} firms x {panel['week'].nunique()} weeks = {len(panel)} rows")
