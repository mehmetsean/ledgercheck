# ledgercheck in two minutes

## What it solves

Duplicate payments, journal entries with no approver and invoices split under an approval limit can hide among normal rows in a ledger export. ledgercheck reads CSV exports of journal lines, AP invoices, AP payments and vendors and writes a short list of items to check, each with a plain reason. Every flag is an item to check, not a finding of fraud or error.

## How it works

- Nine scored rules: weekend_posting, holiday_posting, round_amount, rare_poster, no_approver, period_mismatch, split_under_limit, duplicate_exact and duplicate_fuzzy. Two more outputs are not scored: entry_number_gap and a Benford first digit table with a status line.
- Fuzzy duplicate search only compares payments with the same amount inside a date window, with a work budget, instead of comparing every pair.
- The runtime uses only the Python standard library, so the same wheel also runs in the browser demo (Pyodide) at https://mehmetsean.github.io/ledgercheck/. Files picked in the page are read in the page and not uploaded.
- `ledgercheck evaluate` scores each rule against the anomalies that synthbiz plants and labels in synthetic data, with legitimate background rows that are not labeled, so precision shows false alarms. The measured rates ship in the package and appear in every analysis.

## How to run it

Python 3.11 or newer and git.

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[eval]"
synthbiz generate --seed 42 --size small --months 12 --out data
ledgercheck run data --out results
```

Then open results/analysis.md. A finished copy of this run is in examples/ledgercheck-seed42-12m/.

Checks: `ruff check .`, `ruff format --check .`, `mypy --strict src` and `pytest` (90 percent coverage floor), plus the scripts in the README section "Check the numbers", which rebuild the README numbers, the shipped rates and the example folders and fail on any difference.

## What it shows

- Rules that can be read, run and tested, each with a measured precision and recall next to it, measured on synthetic data only. The README numbers block has the table. The rates do not predict results on real books.
- Honest reporting of false alarms: settings such as sequence_max_step or round_recurring_min_months are documented with what they raise and what they hide, and are off by default.
- Input hardening: caps on rows, bytes and field length, spreadsheet formula escaping in the CSV output, and a browser test in CI that fails on any request to another host.
- CI on Python 3.11 to 3.14, CodeQL and Dependabot.

Status: version 0.1.0. Later changes are in CHANGELOG.md under Unreleased.
