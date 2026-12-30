# Improvement report: AI Agents and Higher-Order Work

| | |
|---|---|
| Study | AI Agents and Higher-Order Work (earlier title: "AI Agents, Productivity, and Higher-Order Thinking: Early Evidence From Software Development") |
| Authors | Suproteem K. Sarkar, 2025 (first version November 6, 2025) |
| Version used | Working paper of May 8, 2026, https://suproteem.cc/agents.pdf (79 pages, sha256 0c2825e06a26e74a2171ab26add3487ee9319f94351a0849c6e0b928be74df55) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code for the main result now exists, and it cannot be run without the platform company's data; mark "our code" |
| Date | 18 December 2026 (searches, plan, code); 21 December 2026 (second check, this report) |
| Done by | Opus 5.5 (claude-opus-5-5) for the plan and the first build; Opus 5.6 (claude-opus-5-6) for the checks and this report; under the census project's improvement protocol |
| Cost | 5.84 dollars at API list prices: 4.12 for the plan, code and checks of 18 December and 1.72 for the second check. The plan estimated 3 to 9 dollars |

## 1. Summary
The author published a detailed method, and no code or data. This improvement adds code, written from the paper, for the study's estimate of the effect of coding agents on software output (Table 12) and for its inference. The new score means that the calculation can be read and run by anyone who holds the data, not that the published numbers were reproduced.

## 2. What the authors published
The working paper with its appendix. It has no data or code availability statement. Every search below found no code or data for this paper.

- Author's page (https://suproteem.is/), 2026-12-12, 2026-12-15 and 2026-12-18: the paper's entry links only the PDF.
- GitHub, 2026-12-12 and 2026-12-18: no repository found by title or author name. The author's own account and the two accounts of the platform company (anysphere, cursor) were looked through by repository name.
- OSF, 2026-12-12 and 2026-12-18: no result for the title.
- Harvard Dataverse, 2026-12-12 and 2026-12-18: no result for this paper. One loose search returned 3,843 results, of which only the first ten were read.
- Zenodo, 2026-12-12 and 2026-12-18: nothing of this paper.
- NBER working papers, 2026-12-18: no version of this paper.
- openICPSR, 2026-12-18: the site refused the script (status 500), so it was not searched.
- SSRN: a version is listed there. It was not opened, because the census project does not load SSRN by script.

## 3. What was improved
All code is in Python and was written from the paper alone.

- **Panel** (`code/01_panel.py`). Turns merge records into a table of 32 firms by 34 weeks: merges, lines edited, revert rate, bugfix rate, and lines and files per merge.
- **Main estimate** (`code/02_did.py`). Equation (4) with firm and week fixed effects and standard errors clustered by firm, for the four outcomes and both windows of Table 12. It also writes the group means of Table A21. The main output is Table 12b, column 1. The paper prints 104.69 more merges a week at eligible firms after the full release (standard error 25.54), 38.5% of the pre-beta mean of 271.7.
- **Weekly estimates** (`code/03_event.py`). Equation (3), the 33 weekly coefficients of Figure 11, as a table.
- **Inference** (`code/04_bootstrap.py`). The wild cluster bootstrap of Table A22 and the placebo exercise of Figure A23.
- **Printed-value checks** (`code/05_printed_checks.py`). Arithmetic on numbers printed in the paper, described in section 4.
- **Input layout** (`out/layout.md`). The one file the code expects, column by column, and the week calendar.

## 4. How it was checked
All checks were run by the agents named above. None is a run on the author's data.

- **Printed means against Table 12.** With the same weeks for every firm, Equation (4) gives the same number as a simple difference of four group means, and Table A21 prints those means. They give 104.70 against the printed 104.69 for the main output. Seven of the eight cells agree within 4 percent.
- **One cell fell short of the 4 percent rule.** For the revert rate after the full release, the printed means give -0.07 and the paper prints -0.08. The gap is within the rounding of the printed means.
- **Percent changes.** All eight printed percent changes of Table 12 agree with the coefficient over the pre-beta mean.
- **Week calendar.** The paper does not print it. Of the splits tried, only 13 weeks between the releases and 15 after reproduce the printed full-window means of merges. Only 6 weeks before the beta reproduce the printed total: 323,590 from rounded means against 323,589. Figure 11 shows the same calendar.
- **Execution on made-up data.** All 33 tests passed, and they include the comparisons in the next point. They cover the run from start to end, a balanced panel, a planted effect that falls inside its 95% interval, and the bootstrap and placebo at their full number of draws. No number from the made-up file was kept.
- **Comparison with other implementations, on the made-up data.** Coefficients, clustered standard errors, R2, within R2 and the weekly estimates equal those of the R package fixest 0.14.0. Bootstrap p-values equal those of a brute-force version. The bootstrap was not compared with fwildclusterboot, the package the paper used, because it was not installed.

## 5. What it does not do
- It does not reproduce any estimate of the paper. The agreement in section 4 is arithmetic on printed numbers.
- It does not check the standard errors, p-values or weekly estimates against the paper. That needs the data.
- It does not cover the paper's other results: usage shares, acceptance rates, the role of experience, the split by firm type (Table 13), the logs of output (Table A25) and merge scope (Table A28).
- It is not the author's code, and the author has not reviewed it.

## 6. Choices the paper does not state
All 16 choices, with their options and the place in the paper, are in `out/choices.tsv`. The ones that could matter:

- **Week calendar.** Monday-start weeks from the week of October 7, 2024 to the week of May 26, 2025. The beta week is that of November 18, 2024 and the full release week that of February 17, 2025. This decides which weeks enter the main estimate.
- **Extreme values of lines edited.** Cut at the 99th percentile over all merges together. A switch cuts within each firm. This does not affect merges.
- **Weeks with no merge.** Zero merges, and missing rates.
- **Small-sample correction of the standard errors.** The default of the R package fixest, with switches. It does not change the coefficients.
- **Bootstrap.** The null hypothesis is imposed, and the interval comes from inverting the test.

## 7. How to get the data
The only input is the merge metadata of 32 firms, held by Anysphere, the maker of Cursor. The author was a visiting researcher there. The paper gives no route for others to request the data, so access would have to come from the company and the author. No public data set can replace it, because public code does not show which firms used the platform or when. Nothing was obtained in this improvement, and the folder holds no data.

## 8. How to run it
Python 3 with pandas and numpy (tested with Python 3.11.11, pandas 2.2.3 and numpy 1.26.4).

From the folder `improved/`:

    cd code
    python3 01_panel.py merges.csv panel.csv
    python3 02_did.py panel.csv results
    python3 03_event.py panel.csv results
    python3 04_bootstrap.py panel.csv results

The tests run from `improved/` with `python3 test/run_tests.py`. Add `--full` for the full number of draws. The comparison with fixest also needs R with that package, and is skipped without it.

## 9. Files
`original/` holds a note only, because the author published no code or data. The improvement is in `improved/`:

- `code/`: the five scripts and `common.py`, which holds the calendar and the estimators.
- `test/`: the maker of the made-up file, the tests, the two comparisons with other implementations, and `RESULT.txt`.
- `out/`: `layout.md`, `choices.tsv` and `checks.txt`.
- `inputs/`: `SOURCES.tsv`, which records that no public input exists.
- `README.md`: the switches and a short guide.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
