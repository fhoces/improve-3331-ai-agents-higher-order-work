"""Step 5. Checks on printed values (no data): Table A21 group-by-period means (PDF p. 69, PDF page 69)
through did_from_means of common.py, against the Table 12 coefficients (PDF p. 31, PDF page 31), and
the percent change of Table 12b column 1. On a balanced panel with one common treatment date the coefficient of
Equation (4) equals the 2x2 difference of means, so the two must agree up to the rounding of the printed means.
This is arithmetic on printed values, not a run of the chain.

Usage: python3 05_printed_checks.py OUT.txt"""
import sys
import common as c

# Table A21: (pre, post complete window, post full) for eligible and baseline
A21 = {
    "Merges":           {"eligible": (271.7, 322.7, 375.2), "baseline": (264.3, 245.2, 263.1), "unit": 0.1},
    "Lines Edited (K)": {"eligible": (50.5, 62.4, 74.8),    "baseline": (47.7, 44.8, 47.4),    "unit": 0.1},
    "Revert Rate (%)":  {"eligible": (1.07, 0.92, 0.86),    "baseline": (0.87, 0.79, 0.73),    "unit": 0.01},
    "Bugfix Rate (%)":  {"eligible": (10.4, 9.3, 8.6),      "baseline": (10.0, 10.3, 10.6),    "unit": 0.1},
}
# Table 12 coefficients: panel a (post beta), panel b (post full)
T12 = {"Merges": (70.09, 104.69), "Lines Edited (K)": (14.80, 24.61),
       "Revert Rate (%)": (-0.07, -0.08), "Bugfix Rate (%)": (-1.41, -2.40)}

lines = ["Checks on printed values for census entry 3331 (no data; arithmetic, not a run of the chain).",
         "Source of the means: Table A21 (PDF page 69). Source of the coefficients: Table 12 (PDF page 31).",
         "Rounding bound: four printed means, each off by at most half a unit, so the difference is off by at most",
         "2 units of the printed means (0.2 for merges, lines and bugfix rate; 0.02 for revert rate).",
         "Match rule of the plan: within 4 percent in levels, same sign; a pair that misses 4 percent only because",
         "the printed means are rounded is marked so.",
         ""]
for out, m in A21.items():
    for k, (which, post_i) in enumerate((("a, post beta (complete window)", 1), ("b, post full release", 2))):
        d = c.did_from_means(m["eligible"][0], m["eligible"][post_i], m["baseline"][0], m["baseline"][post_i])
        printed = T12[out][k]
        gap = d - printed
        rel = abs(gap) / abs(printed) * 100
        within4 = rel <= 4 and (d > 0) == (printed > 0)
        within_round = abs(gap) <= 2 * m["unit"] + 1e-9
        verdict = ("agrees (within 4 percent, same sign)" if within4 else
                   "agrees within the rounding of the printed means (not within 4 percent)" if within_round else
                   "DOES NOT AGREE")
        lines.append(f"Table 12{which[0]} {out}, panel {which}: 2x2 of printed means {d:.3f}; printed coefficient "
                     f"{printed}; gap {gap:+.3f} ({rel:.1f} percent); {verdict}")
pct = 104.69 / 271.7 * 100
lines.append("")
lines.append(f"Table 12b column 1 percent change: 104.69 / 271.7 = {pct:.2f} percent; printed 38.5 percent; "
             f"{'agrees' if round(pct, 1) == 38.5 else 'DOES NOT AGREE'}")
lines.append(f"Text: 'weekly code merges were 39% higher' (PDF pp. 5 and 30): {pct:.2f} rounds to "
             f"{round(pct):.0f}; {'agrees' if round(pct) == 39 else 'DOES NOT AGREE'}")
lines.append(f"Table 12a column 1 percent change: 70.09 / 271.7 = {70.09 / 271.7 * 100:.2f} percent; printed 25.8 percent")
lines.append("Observations: 32 firms x 34 weeks = 1,088 (Table 12a, printed 1,088); 32 x 21 = 672 (Table 12b, "
             "printed 672); 21 = 6 pre-beta + 15 post-full weeks under the derived calendar")
lines.append("t-statistic of Table 12b column 1: 104.69 / 25.54 = %.2f; Table A22 prints 4.10" % (104.69 / 25.54))

# Added 2026-12-21: the derived calendar against printed means and totals (merges), and every printed percent change
lines.append("")
lines.append("Calendar (derived, 6 pre-beta, 13 intermediate, 15 post-full weeks), merges:")
MID = {"eligible": 262.1, "baseline": 224.5}      # Table A21, Post Beta Release & Pre Full Release
for g in ("eligible", "baseline"):
    _, full, post = A21["Merges"][g]
    got = {n: (n * MID[g] + (28 - n) * post) / 28 for n in (12, 13, 14)}
    lines.append(f"{g}, mean of the 28 weeks from the beta week on: {got[13]:.1f} with 13 + 15 weeks, {got[12]:.1f} with "
                 f"12 + 16, {got[14]:.1f} with 14 + 14; printed {full}; "
                 f"{'agrees with 13 + 15 only' if [n for n in got if abs(got[n] - full) <= 0.1] == [13] else 'DOES NOT AGREE'}")
tot = {n: sum(k * (n * A21["Merges"][g][0] + (34 - n) * A21["Merges"][g][1]) for g, k in (("eligible", 24), ("baseline", 8)))
       for n in (5, 6, 7)}
bound = 0.05 * 32 * 34                            # each printed mean is off by at most 0.05
lines.append(f"Total merges over 34 weeks from the printed means: {tot[6]:,.0f} with 6 pre-beta weeks, {tot[5]:,.0f} with 5, "
             f"{tot[7]:,.0f} with 7; printed 323,589 (PDF p. 15); rounding bound {bound:.0f}; "
             f"{'agrees with 6 only' if [n for n in tot if abs(tot[n] - 323589) <= bound] == [6] else 'DOES NOT AGREE'}")
lines.append("")
lines.append("Percent changes of Table 12 (coefficient over the pre-beta mean; revert rate with the three-decimal "
             "coefficients of Table A22):")
PCT = {"Merges": (25.8, 38.5), "Lines Edited (K)": (29.3, 48.7), "Revert Rate (%)": (-6.9, -7.6), "Bugfix Rate (%)": (-13.6, -23.1)}
for out, pr in PCT.items():
    coef = (-0.074, -0.081) if out.startswith("Revert") else T12[out]
    for k in (0, 1):
        v = 100 * coef[k] / A21[out]["eligible"][0]
        lines.append(f"Table 12{'ab'[k]} {out}: {v:.2f}; printed {pr[k]}; {'agrees' if abs(v - pr[k]) <= 0.0501 else 'DOES NOT AGREE'}")
open(sys.argv[1], "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
