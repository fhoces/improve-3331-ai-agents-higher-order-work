# Improvement of "AI Agents and Higher-Order Work" (Sarkar)

Working paper of May 8, 2026 (earlier title "AI Agents, Productivity, and Higher-Order Thinking: Early Evidence From Software Development").

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It holds code, notes and tests only, and no data.

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the author published no code or data, and where we looked | (nothing of the author's to copy) |
| `improved/` | Python code from merge records to Table 12, Figure 11 and the bootstrap inference, every unstated choice a switch, checks on printed values, and tests on made-up files | the census project |

## How to get the data

The only input is the merge metadata of 32 firms, held by Anysphere, the maker of Cursor. It is not public. Access needs the company and the
author. `improved/out/layout.md` states the file the code expects.

## Running

Python 3 with pandas and numpy (R with fixest for one optional comparison). From `improved/`:

    python3 test/run_tests.py             # made-up files, execution test only
    cd code && python3 05_printed_checks.py   # Table 12 from the group means the paper prints

With the data: `01_panel.py` to `04_bootstrap.py` (see `improved/README.md`).
