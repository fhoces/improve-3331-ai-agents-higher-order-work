# Code for "AI Agents and Higher-Order Work" (Sarkar, working paper of May 8, 2026): Table 12 and its inference

The author published no code and no data. This folder holds code written from the paper for the firm-level
difference-in-differences of Section 5.1: Table 12 (the main output is Table 12b, column 1: weekly merges at the 24
eligible firms against the 8 baseline firms after the agent's full release, 104.69 with s.e. 25.54, 38.5% of the
pre-beta mean 271.7), Table A21 (group-by-period means), Figure 11 (weekly estimates), Table A22 (wild cluster
bootstrap) and Figure A23 (placebo). It has never run on the author's data: those are private.

## Getting the input

The only input is the merge metadata of the 32 firms (PDF pp. 14-15). It is held by the platform company
(Anysphere, maker of Cursor); the author was a visiting researcher there. It is not public and there is no public
stand-in. Access would have to be granted by the company and the author. The layout the code expects is in
out/layout.md.

## Scripts (run from code/)

| script | does | writes |
|---|---|---|
| common.py | calendar, fixed-effects OLS clustered by firm (Frisch-Waugh-Lovell), small-sample factor, 2x2 difference of means | (module) |
| 01_panel.py MERGES.csv PANEL.csv | merge rows to the balanced 32 x 34 firm-week panel; lines per merge winsorized at the right tail, then summed | PANEL.csv |
| 02_did.py PANEL.csv OUTDIR | Equation (4), four outcomes, panels a and b; pre-beta mean, percent change, R2, within R2; Table A21 means and the 2x2 difference | table12.csv, tableA21.csv |
| 03_event.py PANEL.csv OUTDIR | Equation (3), weeks -6 to 27, week -1 omitted (Figure 11) | event_merges.csv |
| 04_bootstrap.py PANEL.csv OUTDIR | wild cluster bootstrap-t (Rademacher, 9,999 draws, null imposed, interval by test inversion) for the eight Table 12 cells; placebo with 50,000 distinct 24/8 relabellings (Fisher p) | tableA22.csv, placebo.csv |
| 05_printed_checks.py OUT.txt | arithmetic on printed values: Table A21 means through the 2x2 function against Table 12 | out/checks.txt |

Order: 01, 02, 03, 04. Example:

    cd code
    python3 01_panel.py /path/merges.csv /path/panel.csv
    python3 02_did.py /path/panel.csv /path/results
    python3 03_event.py /path/panel.csv /path/results
    python3 04_bootstrap.py /path/panel.csv /path/results     # three to four minutes on a busy laptop

## Switches

- 01_panel.py --winsor pooled|firm|none (default pooled), --pct 0.99: the cut for lines per merge (PDF p. 28).
- 02_did.py and 03_event.py --ss fixest|full|none (default fixest): small-sample factor of the clustered variance.
  The coefficients do not depend on it.
- 03_event.py --outcome (default merges).
- 04_bootstrap.py --reps (9999), --placebo-draws (50000), --seed (20261218), --ss, --skip-placebo.
- The calendar (first week, number of weeks, beta and full release weeks) is set at the top of common.py.

The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). Every choice the paper does not settle is in out/choices.tsv, with its page.

## Tests

python3 test/run_tests.py builds a made-up merge file (first line "MADE UP, FOR EXECUTION ONLY") with a planted
effect, runs every script into a temporary folder that is deleted afterwards, and writes only "passed" or "failed"
per check to test/RESULT.txt. Numbers from made-up files are never kept or reported.
With --full the bootstrap and the placebo run at their defaults (9,999 and 50,000 draws). Two of the checks compare the
code with other implementations: test/cross_fixest.R (R's fixest: coefficients, clustered standard errors, R2, within
R2, the event study) and test/cross_bootstrap.py (a brute-force version of the bootstrap p-value). The fixest check is
skipped when R or fixest is not installed.

## Checks against the paper

out/checks.txt: on a balanced panel with one common treatment date, the Equation (4) coefficient equals the 2x2
difference of group-by-period means (the tests confirm this for the code). The printed Table A21 means give the
Table 12 coefficients through that identity, within the rounding of the printed means, for all eight cells. This
is arithmetic on printed values, not a run of the chain. The same file checks the eight printed percent changes and the
derived calendar: only 13 + 15 weeks reproduce the printed full-window means of merges, and only 6 pre-beta weeks
reproduce the printed total of 323,589 merges.

Software: Python 3 with pandas and numpy (tested with pandas 2.2.3, numpy 1.26.4). The paper used the R package
fwildclusterboot for the bootstrap (PDF p. 70); this code does not use R, except for the optional check
against fixest (tested with 0.14.0).

Page numbers are those of the PDF of the working paper of May 8, 2026, https://suproteem.cc/agents.pdf (sha256 of the PDF
0c2825e06a26e74a2171ab26add3487ee9319f94351a0849c6e0b928be74df55).
