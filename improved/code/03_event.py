"""Step 3. Equation (3), the weekly (dynamic) difference-in-differences of Figure 11 (PDF p. 29,
figure on PDF page 29): Y(i,t) = a(i) + a(t) + sum over k != -1 of beta_k x D(i,t,k) + e(i,t), where D(i,t,k) = 1
if firm i is eligible and week t is k weeks from the beta release week. Weeks -6 to 27; week -1 omitted.

Usage: python3 03_event.py PANEL.csv OUTDIR [--outcome merges] [--ss fixest|full|none]
Writes OUTDIR/event_<outcome>.csv (k, coef, se, ci_low, ci_high).
"""
import argparse
import os
import numpy as np
import pandas as pd
import common as c

ap = argparse.ArgumentParser()
ap.add_argument("panel")
ap.add_argument("outdir")
ap.add_argument("--outcome", default="merges")
ap.add_argument("--ss", default="fixest", choices=["fixest", "full", "none"])
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
p = pd.read_csv(a.panel, parse_dates=["week"])
ks = [k for k in sorted(p["rel_week"].unique()) if k != -1]
X = np.column_stack([((p["rel_week"] == k) & (p["eligible"] == 1)).astype(float) for k in ks])
r = c.fe_ols_cluster(p[a.outcome].values, X, p["firm_id"].values, p["week_index"].values, ss=a.ss)
out = pd.DataFrame({"k": ks, "coef": r["coef"], "se": r["se"]})
out["ci_low"] = out["coef"] - 1.96 * out["se"]
out["ci_high"] = out["coef"] + 1.96 * out["se"]
out.to_csv(os.path.join(a.outdir, f"event_{a.outcome}.csv"), index=False)
print(f"wrote event_{a.outcome}.csv ({len(ks)} coefficients)")
