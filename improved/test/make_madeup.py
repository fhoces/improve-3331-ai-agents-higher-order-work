"""Write a MADE-UP merge-level file for execution tests only. No number from it may be reported anywhere.

Usage: python3 make_madeup.py OUT.csv PLANTED_MERGES_EFFECT [--seed 7]
32 firms (24 eligible, 8 baseline), the 34 weeks of the calendar, merges per firm-week drawn as Poisson around a
firm level times a week factor, plus the planted effect for eligible firms in the post-full weeks."""
import argparse
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, __file__.rsplit("/test/", 1)[0] + "/code")
import common as c

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("effect", type=float)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
weeks = c.all_weeks()
rows = []
for f in range(32):
    grp = "eligible" if f < 24 else "baseline"
    level = rng.uniform(20, 40)
    for w in weeks:
        lam = level * (0.8 if w.month == 12 and w.day > 20 else 1.0)
        if grp == "eligible" and w >= c.FULL_WEEK:
            lam += a.effect
        n = rng.poisson(lam)
        days = rng.integers(0, 7, n)
        for dd in days:
            rows.append((f"F{f:02d}", grp, (w + pd.Timedelta(days=int(dd))).date().isoformat(),
                         int(rng.lognormal(4.5, 1.2)), int(rng.poisson(4) + 1),
                         int(rng.random() < 0.01), int(rng.random() < 0.10)))
df = pd.DataFrame(rows, columns=["firm_id", "group", "merge_date", "lines_edited", "files_touched",
                                 "is_revert", "is_bugfix"])
with open(a.out, "w", encoding="utf-8") as fh:
    fh.write(c.MADE_UP_MARK + "\n")
    df.to_csv(fh, index=False)
