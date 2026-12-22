# Input layout for the code

Paper: Sarkar, "AI Agents and Higher-Order Work", working paper of May 8, 2026.
The data are the platform company's merge metadata for 32 firms (PDF pp. 14-15). They are not public.

## One input file: merges.csv, one row per merge

| column | type | meaning | paper |
|---|---|---|---|
| firm_id | text | firm identifier | 32 firms, PDF pp. 14-15 |
| group | text, "eligible" or "baseline" | eligible: on the platform before October 2024; baseline: not on the platform during the sample | PDF pp. 14-15, Table A19 notes |
| merge_date | date (YYYY-MM-DD) | date of the merge to the main codebase; or a column week_start (the Monday of the merge week) instead | "merge week", PDF p. 14 |
| lines_edited | integer | lines edited by the merge | PDF p. 14 |
| files_touched | integer | files touched by the merge | PDF p. 14 |
| is_revert | 0 or 1 | merge labelled a revert | PDF p. 14 |
| is_bugfix | 0 or 1 | merge labelled a bugfix | PDF p. 14 |

A first line "MADE UP, FOR EXECUTION ONLY" marks a test file and is skipped.

## Calendar (derived, see choices.tsv)

Monday-start weeks, week of 2024-10-07 to week of 2025-05-26 (34 weeks). Beta release week: week of 2024-11-18.
Full release week: week of 2025-02-17. Periods: 6 pre-beta weeks, 13 intermediate weeks, 15 post-full weeks.

## Windows (PDF p. 30)

- Table 12a: all 34 weeks; Post = on or after the beta week. 32 x 34 = 1,088 firm-weeks.
- Table 12b: intermediate weeks dropped; Post = on or after the full release week. 32 x 21 = 672 firm-weeks.

## Firm-week panel built by 01_panel.py

merges (count), lines_k (sum of winsorized lines per merge, in thousands), revert_rate and bugfix_rate (percent of the
week's merges), lines_per_merge and files_per_merge (Table A19 and Table A28 scope proxies), eligible, week_index
(0 to 33), rel_week (-6 to 27, weeks from the beta week), period.
