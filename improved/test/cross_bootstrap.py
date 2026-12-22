"""Compares the bootstrap p-value of 04_bootstrap.py with a brute-force version that re-estimates the full regression
for each of 199 weight draws, on the MADE-UP panel. Prints only "ok" or "differs".
Usage: python3 cross_bootstrap.py PANEL.csv"""
import importlib
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
import numpy as np
import pandas as pd
import common as c
bs = importlib.import_module("04_bootstrap")

p = pd.read_csv(sys.argv[1], parse_dates=["week"])
d = bs.did.window(p, "b")
y, x = d["merges"].values.astype(float), d["treat"].values.astype(float)
f, w = d["firm_id"].values, d["week_index"].values
firms, inv = np.unique(f, return_inverse=True)
W = np.random.default_rng(1).choice([-1.0, 1.0], size=(199, len(firms)))
wb = bs.WildBoot(y, x, f, w, W, "fixest")
fe = np.hstack([c.dummies(f), c.dummies(w)[:, 1:]])
same = True
for beta0 in (0.0, wb.bhat - 1.5 * wb.se):
    u = c.residualize((y - beta0 * x)[:, None], fe)[:, 0]
    t = []
    for row in W:
        r = c.fe_ols_cluster(y - u + u * row[inv], x, f, w)
        t.append((r["coef"][0] - beta0) / r["se"][0])
    brute = np.mean(np.abs(t) >= abs((wb.bhat - beta0) / wb.se))
    same = same and abs(brute - wb.pvalue(beta0)) < 1e-12
print("ok" if same else "differs")
