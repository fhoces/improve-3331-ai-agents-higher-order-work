"""Shared settings and estimators for the code of census entry 3331 (Sarkar, "AI Agents and Higher-Order Work", May 8, 2026).

Calendar (derived, not printed; see out/choices.tsv): Monday-start weeks from the week of 2024-10-07 to the week of
2025-05-26 (34 weeks). Beta release week = week of 2024-11-18 (holds Sunday 2024-11-24); full release week = week of
2025-02-17 (holds Wednesday 2025-02-19). That gives 6 pre-beta, 13 intermediate and 15 post-full weeks.
"""
import datetime as dt
import numpy as np
import pandas as pd

FIRST_WEEK = pd.Timestamp("2024-10-07")
N_WEEKS = 34
BETA_WEEK = pd.Timestamp("2024-11-18")
FULL_WEEK = pd.Timestamp("2025-02-17")
MADE_UP_MARK = "MADE UP, FOR EXECUTION ONLY"


def week_start(dates):
    """Monday of the week holding each date."""
    d = pd.to_datetime(dates)
    return (d - pd.to_timedelta(d.dt.weekday, unit="D")).dt.normalize()


def all_weeks(first=FIRST_WEEK, n=N_WEEKS):
    return pd.date_range(first, periods=n, freq="7D")


def read_table(path):
    """Read a CSV; a first line that is the made-up mark is skipped."""
    with open(path, encoding="utf-8") as fh:
        first = fh.readline().strip()
    skip = 1 if first.startswith("MADE UP") else 0
    return pd.read_csv(path, skiprows=skip)


def dummies(codes):
    """Indicator matrix for an integer-coded factor (all levels)."""
    codes = np.asarray(codes)
    levels, inv = np.unique(codes, return_inverse=True)
    m = np.zeros((len(codes), len(levels)))
    m[np.arange(len(codes)), inv] = 1.0
    return m


def residualize(mat, fe):
    """Residuals of each column of mat on the fixed-effect matrix fe (least squares)."""
    coef, *_ = np.linalg.lstsq(fe, mat, rcond=None)
    return mat - fe @ coef


def ss_correction(n_obs, n_clusters, k, mode):
    """Small-sample factor for clustered variance.
    mode 'fixest': G/(G-1) * (N-1)/(N-K), K = regressors + week effects (firm effects nested in clusters not counted).
    mode 'full':   same, K counts firm effects too.
    mode 'none':   1.
    """
    if mode == "none":
        return 1.0
    return n_clusters / (n_clusters - 1) * (n_obs - 1) / (n_obs - k)


def fe_ols_cluster(y, X, firm, week, ss="fixest"):
    """OLS of y on X with firm and week fixed effects, clustered by firm.
    Returns dict: coef, se, r2, within_r2, n, residuals, the residualized design.
    Firm and week effects enter as dummies, partialled out (Frisch-Waugh-Lovell)."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    y, X, firm, week = y[ok], X[ok], np.asarray(firm)[ok], np.asarray(week)[ok]
    Df, Dw = dummies(firm), dummies(week)
    fe = np.hstack([Df, Dw[:, 1:]])
    yt = residualize(y[:, None], fe)[:, 0]
    Xt = residualize(X, fe)
    XtX_inv = np.linalg.inv(Xt.T @ Xt)
    b = XtX_inv @ Xt.T @ yt
    u = yt - Xt @ b
    G = Df.shape[1]
    meat = np.zeros((X.shape[1], X.shape[1]))
    for g in np.unique(firm):
        s = Xt[firm == g].T @ u[firm == g]
        meat += np.outer(s, s)
    n = len(y)
    k_fixest = X.shape[1] + Dw.shape[1]          # regressors + week effects (firm effects nested)
    k_full = X.shape[1] + Df.shape[1] + Dw.shape[1] - 1
    k = k_fixest if ss == "fixest" else k_full
    V = ss_correction(n, G, k, ss) * XtX_inv @ meat @ XtX_inv
    tss = np.sum((y - y.mean()) ** 2)
    rss = np.sum(u ** 2)
    rss_fe_only = np.sum(yt ** 2)
    return {"coef": b, "se": np.sqrt(np.diag(V)), "r2": 1 - rss / tss, "within_r2": 1 - rss / rss_fe_only,
            "n": n, "n_clusters": G, "u": u, "Xt": Xt, "yt": yt, "fe": fe, "firm": firm, "week": week, "ok": ok}


def did_from_means(elig_pre, elig_post, base_pre, base_post):
    """2x2 difference of group-by-period means. On a balanced panel with one common treatment date this equals the
    coefficient of Equation (4)."""
    return (elig_post - elig_pre) - (base_post - base_pre)
