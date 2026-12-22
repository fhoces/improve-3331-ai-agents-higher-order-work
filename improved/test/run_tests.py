"""Execution tests on a MADE-UP file. Writes only "passed" or "failed" per check to test/RESULT.txt; every output of
the run goes to a temporary folder that is deleted at the end. Never copy a number from these runs anywhere.

Usage: python3 run_tests.py [--full]   (--full: bootstrap and placebo at their defaults, 9,999 and 50,000 draws)
The comparison with fixest needs R with fixest; without it the check is written as "skipped"."""
import os
import shutil
import subprocess
import sys
import tempfile
# one thread each: on a busy machine the linear algebra library slows down badly with many
for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "code")
PY = sys.executable
EFFECT = 15.0
FULL = "--full" in sys.argv
BOOT = [] if FULL else ["--reps", "999", "--placebo-draws", "2000"]
DRAWS = 50000 if FULL else 2000
results = []


def check(name, ok):
    results.append(f"{name}: {'passed' if ok else 'failed'}")


def run(script, *args):
    r = subprocess.run([PY, os.path.join(CODE, script), *args], cwd=CODE, capture_output=True, text=True)
    return r.returncode == 0, r


tmp = tempfile.mkdtemp(prefix="t3331_")
try:
    merges = os.path.join(tmp, "merges.csv")
    subprocess.run([PY, os.path.join(HERE, "make_madeup.py"), merges, str(EFFECT)], check=True)
    with open(merges) as fh:
        check("made-up file carries the mark on its first line", fh.readline().strip() == "MADE UP, FOR EXECUTION ONLY")

    panel = os.path.join(tmp, "panel.csv")
    ok, _ = run("01_panel.py", merges, panel)
    check("01_panel.py finishes (pooled winsorizing)", ok)
    p = pd.read_csv(panel, parse_dates=["week"])
    check("panel is balanced, 32 firms x 34 weeks", len(p) == 32 * 34 and p.groupby("firm_id").size().nunique() == 1)
    check("6 pre-beta, 13 intermediate, 15 post-full weeks",
          p.groupby("period")["week"].nunique().to_dict() == {"pre_beta": 6, "beta_to_full": 13, "post_full": 15})
    check("event weeks run from -6 to 27", p["rel_week"].min() == -6 and p["rel_week"].max() == 27)
    for mode in ("firm", "none"):
        ok, _ = run("01_panel.py", merges, os.path.join(tmp, f"panel_{mode}.csv"), "--winsor", mode)
        check(f"01_panel.py finishes (winsorizing {mode})", ok)
    pn = pd.read_csv(os.path.join(tmp, "panel_none.csv"))
    check("winsorized weekly lines never exceed unwinsorized ones", bool((p["lines_k"].values <= pn["lines_k"].values + 1e-12).all()))

    # a firm-week with no merge becomes zero merges and missing rates
    m = pd.read_csv(merges, skiprows=1)
    wk = pd.to_datetime(m["merge_date"])
    wk = wk - pd.to_timedelta(wk.dt.weekday, unit="D")
    gap = os.path.join(tmp, "merges_gap.csv")
    m[~((m["firm_id"] == "F00") & (wk == pd.Timestamp("2024-12-02")))].to_csv(gap, index=False)
    ok, _ = run("01_panel.py", gap, os.path.join(tmp, "panel_gap.csv"))
    pg = pd.read_csv(os.path.join(tmp, "panel_gap.csv"), parse_dates=["week"])
    cell = pg[(pg["firm_id"] == "F00") & (pg["week"] == pd.Timestamp("2024-12-02"))]
    check("empty firm-week: zero merges, missing revert rate, panel still balanced",
          ok and len(pg) == 32 * 34 and int(cell["merges"].iloc[0]) == 0 and cell["revert_rate"].isna().all())

    out = os.path.join(tmp, "out")
    ok, _ = run("02_did.py", panel, out)
    check("02_did.py finishes", ok)
    t = pd.read_csv(os.path.join(out, "table12.csv"))
    check("Table 12 has 8 cells (2 panels x 4 outcomes)", len(t) == 8)
    bal = t[t["outcome"].isin(["Merges", "Lines Edited (K)"])]
    check("fixed-effects coefficient equals the 2x2 difference of means (balanced outcomes, both panels)",
          bool(np.allclose(bal["coef"], bal["did_2x2_of_means"], atol=1e-8)))
    check("observations: 1,088 in panel a and 672 in panel b for merges",
          set(t[t["outcome"] == "Merges"].set_index("panel")["n"].to_dict().items()) == {("a", 1088), ("b", 672)})
    mb = t[(t["panel"] == "b") & (t["outcome"] == "Merges")].iloc[0]
    check("planted merges effect inside the 95% interval (panel b)",
          mb["coef"] - 1.96 * mb["se"] <= EFFECT <= mb["coef"] + 1.96 * mb["se"])
    check("percent change = coefficient over the eligible pre-beta mean",
          bool(np.allclose(t["pct_change"], 100 * t["coef"] / t["pre_beta_mean"])))
    for ss in ("full", "none"):
        ok, _ = run("02_did.py", panel, os.path.join(tmp, f"out_{ss}"), "--ss", ss)
        t2 = pd.read_csv(os.path.join(tmp, f"out_{ss}", "table12.csv"))
        check(f"02_did.py --ss {ss}: finishes, same coefficients", ok and bool(np.allclose(t2["coef"], t["coef"])))

    ok, _ = run("03_event.py", panel, out)
    ev = pd.read_csv(os.path.join(out, "event_merges.csv")) if ok else None
    check("03_event.py finishes with 33 coefficients and no week -1",
          ok and len(ev) == 33 and -1 not in set(ev["k"]))
    late = ev[ev["k"] >= 13]
    check("planted effect inside the 95% interval of most post-full weekly coefficients",
          ok and ((late["ci_low"] <= EFFECT) & (EFFECT <= late["ci_high"])).mean() >= 0.8)

    ok, r = run("04_bootstrap.py", panel, out, *BOOT)
    check("04_bootstrap.py finishes" + (" (default 9,999 and 50,000 draws)" if FULL else ""), ok)
    if ok:
        b = pd.read_csv(os.path.join(out, "tableA22.csv"))
        check("bootstrap p-values lie in [0, 1]", bool(b["p_value"].between(0, 1).all()))
        check("bootstrap intervals hold the estimate", bool(((b["ci_low"] <= b["estimate"]) & (b["estimate"] <= b["ci_high"])).all()))
        bm = b[(b["panel"] == "b") & (b["outcome"] == "Merges")].iloc[0]
        check("bootstrap interval holds the planted merges effect (panel b)", bm["ci_low"] <= EFFECT <= bm["ci_high"])
        check("bootstrap estimates equal Table 12 coefficients", bool(np.allclose(b["estimate"].values, t["coef"].values)))
        pl = pd.read_csv(os.path.join(out, "placebo.csv")).iloc[0]
        check("placebo: requested number of distinct draws, Fisher p in [0, 1], estimate equals Table 12",
              int(pl["draws"]) == DRAWS and 0 <= pl["fisher_p"] <= 1 and abs(pl["estimate"] - mb["coef"]) < 1e-8)
    else:
        sys.stderr.write(r.stderr[-2000:])

    r = subprocess.run([PY, os.path.join(HERE, "cross_bootstrap.py"), panel], capture_output=True, text=True)
    check("bootstrap p-values equal a brute-force re-estimation, null at 0 and away from 0", r.stdout.strip().endswith("ok"))
    have_r = shutil.which("Rscript") and subprocess.run(
        ["Rscript", "-e", "q(status = !requireNamespace('fixest', quietly = TRUE))"], capture_output=True).returncode == 0
    if have_r:
        r = subprocess.run(["Rscript", os.path.join(HERE, "cross_fixest.R"), tmp], capture_output=True, text=True)
        items = [l.split("|") for l in r.stdout.splitlines() if "|" in l]
        check("comparison with R's fixest finishes", r.returncode == 0 and len(items) == 6)
        for name, verdict in items:
            check(f"equal to R's fixest: {name}", verdict == "ok")
    else:
        results.append("comparison with R's fixest: skipped")
finally:
    shutil.rmtree(tmp)

with open(os.path.join(HERE, "RESULT.txt"), "w") as fh:
    fh.write("Execution tests on a made-up file (no numbers kept). Run: python3 test/run_tests.py" + (" --full" if FULL else "") + "\n")
    fh.write("\n".join(results) + "\n")
print("\n".join(results))
