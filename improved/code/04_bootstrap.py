"""Step 4 (option). Inference of Table A22 and the placebo of Figure A23 (PDF pp. 70-71).

Wild cluster bootstrap-t, clustered by firm, Rademacher weights, 9,999 draws, firm and week effects partialled out.
The p-value imposes the null (beta = 0); the 95% interval inverts the same test over beta0 with the same weights
(bisection). The paper used the R package fwildclusterboot; this is our own numpy version.
Placebo: random 24/8 relabellings of the 32 firms (distinct assignments, 50,000 draws), Equation (4) re-estimated
for each with the full-release timing; two-sided Fisher p-value = share of draws with |beta| >= |beta hat|.

Usage: python3 04_bootstrap.py PANEL.csv OUTDIR [--reps 9999] [--placebo-draws 50000] [--seed 20261218]
       [--ss fixest|full|none] [--skip-placebo]
Writes OUTDIR/tableA22.csv and OUTDIR/placebo.csv.
"""
import argparse
import os
import numpy as np
import pandas as pd
import common as c
import importlib

did = importlib.import_module("02_did")


def orth_basis(fe):
    u, s, _ = np.linalg.svd(fe, full_matrices=False)
    return u[:, s > s.max() * 1e-10]


def resid(Q, v):
    return v - Q @ (Q.T @ v)


class WildBoot:
    def __init__(self, y, x, firm, week, W, ss):
        ok = np.isfinite(y)
        self.y, self.x, self.firm, week = y[ok], x[ok], firm[ok], week[ok]
        Df, Dw = c.dummies(self.firm), c.dummies(week)
        self.Q = orth_basis(np.hstack([Df, Dw[:, 1:]]))
        self.yt, self.xt = resid(self.Q, self.y), resid(self.Q, self.x)
        self.sxx = self.xt @ self.xt
        self.G = Df  # N x G cluster indicators
        n, g = len(self.y), Df.shape[1]
        k = 1 + Dw.shape[1] if ss == "fixest" else 1 + Df.shape[1] + Dw.shape[1] - 1
        self.cf = c.ss_correction(n, g, k, ss)
        self.bhat = self.xt @ self.yt / self.sxx
        self.se = self._se(self.yt - self.xt * self.bhat)
        self.Wn = W[:, np.unique(self.firm, return_inverse=True)[1]].T  # N x B weights by cluster

    def _se(self, u):
        s = self.G.T @ (self.xt[:, None] * u) if u.ndim == 2 else self.G.T @ (self.xt * u)
        return np.sqrt(self.cf * np.sum(s ** 2, axis=0)) / self.sxx

    def pvalue(self, beta0):
        ur = self.yt - beta0 * self.xt                     # restricted residuals under beta = beta0
        ystar_t = beta0 * self.xt[:, None] + resid(self.Q, ur[:, None] * self.Wn)
        bstar = self.xt @ ystar_t / self.sxx
        sestar = self._se(ystar_t - self.xt[:, None] * bstar)
        tstar = (bstar - beta0) / sestar
        t = (self.bhat - beta0) / self.se
        return np.mean(np.abs(tstar) >= np.abs(t))

    def ci(self, level=0.95):
        alpha = 1 - level
        out = []
        for side in (-1, 1):
            inside, outside = self.bhat, self.bhat + side * 2 * self.se
            while self.pvalue(outside) > alpha:
                outside = outside + side * 2 * self.se
            for _ in range(40):
                mid = (inside + outside) / 2
                if self.pvalue(mid) > alpha:
                    inside = mid
                else:
                    outside = mid
            out.append((inside + outside) / 2)
        return out


def placebo(panel, outcome, draws, rng, n_elig):
    d = did.window(panel, "b")
    y, firm, week, post = d[outcome].values.astype(float), d["firm_id"].values, d["week_index"].values, d["post"].values
    ok = np.isfinite(y)
    y, firm, week, post = y[ok], firm[ok], week[ok], post[ok]
    firms, inv = np.unique(firm, return_inverse=True)
    Df, Dw = c.dummies(firm), c.dummies(week)
    Q = orth_basis(np.hstack([Df, Dw[:, 1:]]))
    yt = resid(Q, y)
    Zt = resid(Q, Df * post[:, None])                     # N x F, column f = firm f's post weeks, residualized
    elig = panel.groupby("firm_id")["eligible"].first().reindex(firms).values
    xt = Zt @ elig
    bhat = xt @ yt / (xt @ xt)
    seen, assign = set(), []
    while len(assign) < draws:
        e = np.zeros(len(firms))
        e[rng.choice(len(firms), n_elig, replace=False)] = 1
        key = e.tobytes()
        if key not in seen:
            seen.add(key)
            assign.append(e)
    E = np.array(assign)
    b = np.empty(draws)
    for s in range(0, draws, 5000):
        Xt = Zt @ E[s:s + 5000].T
        b[s:s + 5000] = (Xt.T @ yt) / np.sum(Xt ** 2, axis=0)
    return bhat, np.mean(np.abs(b) >= np.abs(bhat)), b


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("panel")
    ap.add_argument("outdir")
    ap.add_argument("--reps", type=int, default=9999)
    ap.add_argument("--placebo-draws", type=int, default=50000)
    ap.add_argument("--seed", type=int, default=20261218)
    ap.add_argument("--ss", default="fixest", choices=["fixest", "full", "none"])
    ap.add_argument("--skip-placebo", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    p = pd.read_csv(a.panel, parse_dates=["week"])
    n_firms = p["firm_id"].nunique()
    W = rng.choice([-1.0, 1.0], size=(a.reps, n_firms))
    rows = []
    for which in ("a", "b"):
        d = did.window(p, which)
        for var, label in did.OUTCOMES:
            wb = WildBoot(d[var].values.astype(float), d["treat"].values.astype(float), d["firm_id"].values,
                          d["week_index"].values, W, a.ss)
            lo, hi = wb.ci()
            rows.append({"panel": which, "outcome": label, "estimate": wb.bhat, "p_value": wb.pvalue(0.0),
                         "ci_low": lo, "ci_high": hi, "t_statistic": wb.bhat / wb.se})
    pd.DataFrame(rows).to_csv(os.path.join(a.outdir, "tableA22.csv"), index=False)
    if not a.skip_placebo:
        n_elig = int(p.groupby("firm_id")["eligible"].first().sum())
        bhat, pf, b = placebo(p, "merges", a.placebo_draws, rng, n_elig)
        pd.DataFrame([{"outcome": "Merges", "panel": "b", "estimate": bhat, "draws": len(b), "fisher_p": pf}]).to_csv(
            os.path.join(a.outdir, "placebo.csv"), index=False)
    print("wrote tableA22.csv" + ("" if a.skip_placebo else " and placebo.csv"), "to", a.outdir)
