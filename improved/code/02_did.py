"""Step 2. Equation (4) for the four outcomes and both windows: Table 12 (PDF p. 31), plus the
group-by-period means of Table A21 (PDF p. 69) and the 2x2 difference of means.

Panel a: all weeks; Post = on or after the beta week (week of 2024-11-18).
Panel b: intermediate weeks dropped; Post = on or after the full release week (week of 2025-02-17).
Y(i,t) = a(i) + a(t) + beta x Eligible(i) x Post(t) + e(i,t); standard errors clustered by firm.

Usage: python3 02_did.py PANEL.csv OUTDIR [--ss fixest|full|none]
Writes OUTDIR/table12.csv and OUTDIR/tableA21.csv.
"""
import argparse
import os
import numpy as np
import pandas as pd
import common as c

OUTCOMES = [("merges", "Merges"), ("lines_k", "Lines Edited (K)"),
            ("revert_rate", "Revert Rate (%)"), ("bugfix_rate", "Bugfix Rate (%)")]


def window(panel, which):
    if which == "a":
        d = panel.copy()
        d["post"] = (d["week"] >= c.BETA_WEEK).astype(int)
    else:
        d = panel[(panel["week"] < c.BETA_WEEK) | (panel["week"] >= c.FULL_WEEK)].copy()
        d["post"] = (d["week"] >= c.FULL_WEEK).astype(int)
    d["treat"] = d["eligible"] * d["post"]
    return d


def table12(panel, ss="fixest"):
    rows = []
    for which in ("a", "b"):
        d = window(panel, which)
        for var, label in OUTCOMES:
            r = c.fe_ols_cluster(d[var].values, d["treat"].values, d["firm_id"].values,
                                 d["week_index"].values, ss=ss)
            pre_mean = panel.loc[(panel["eligible"] == 1) & (panel["week"] < c.BETA_WEEK), var].mean()
            b = r["coef"][0]
            rows.append({"panel": which, "outcome": label, "coef": b, "se": r["se"][0], "t": b / r["se"][0],
                         "r2": r["r2"], "within_r2": r["within_r2"], "n": r["n"], "clusters": r["n_clusters"],
                         "pre_beta_mean": pre_mean, "pct_change": 100 * b / pre_mean})
    return pd.DataFrame(rows)


def tableA21(panel):
    per = {"Pre Beta Release": panel["week"] < c.BETA_WEEK,
           "Post Beta Release (Complete Window)": panel["week"] >= c.BETA_WEEK,
           "Post Beta Release & Pre Full Release": (panel["week"] >= c.BETA_WEEK) & (panel["week"] < c.FULL_WEEK),
           "Post Beta Release & Post Full Release": panel["week"] >= c.FULL_WEEK}
    rows = []
    for name, sel in per.items():
        for grp in ("eligible", "baseline"):
            s = panel[sel & (panel["group"] == grp)]
            rows.append({"period": name, "group": grp, **{label: s[var].mean() for var, label in OUTCOMES}})
    return pd.DataFrame(rows)


def did_2x2(a21, label, which):
    m = a21.set_index(["period", "group"])[label]
    post = "Post Beta Release (Complete Window)" if which == "a" else "Post Beta Release & Post Full Release"
    return c.did_from_means(m[("Pre Beta Release", "eligible")], m[(post, "eligible")],
                            m[("Pre Beta Release", "baseline")], m[(post, "baseline")])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("panel")
    ap.add_argument("outdir")
    ap.add_argument("--ss", default="fixest", choices=["fixest", "full", "none"])
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    p = pd.read_csv(a.panel, parse_dates=["week"])
    t12 = table12(p, a.ss)
    a21 = tableA21(p)
    t12["did_2x2_of_means"] = [did_2x2(a21, r.outcome, r.panel) for r in t12.itertuples()]
    t12.to_csv(os.path.join(a.outdir, "table12.csv"), index=False)
    a21.to_csv(os.path.join(a.outdir, "tableA21.csv"), index=False)
    print("wrote table12.csv and tableA21.csv to", a.outdir)
