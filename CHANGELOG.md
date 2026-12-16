# Changelog

All notable changes are listed here. The format follows Keep a Changelog.

## Unreleased

## 0.2.0 - 2026-12-16

### Added

- Import presets: `ledgercheck run DATA --from qbo|xero|netsuite|intacct|bc` reads each system's own export layout, with `--date-order us|day_first` for numeric dates. The layouts and what is not confirmed are in docs/import-formats.md. Synthetic fixtures for each layout are in tests/fixtures/exports.
- Excel files: the optional `xlsx` extra (openpyxl) lets every preset read .xlsx files.
- Flexible amounts in a column map: `"amounts": "flexible"` reads thousand separators, a leading $ or USD, parentheses and a trailing minus. `"date_order"` reads numeric dates. The default stays strict.
- docs/guide.md, docs/faq.md (every error message from io.py, checked by a test) and a sourced Compared with section in the README.
- DATA-HANDLING.md: what is read, what is written and that nothing leaves the computer.
- `ledgercheck --version`. Every report footer shows the version and the run date. `SOURCE_DATE_EPOCH` sets the run date, which keeps the examples reproducible.
- The client profile: `--profile client` or `"profile": "client"` in the settings file sets sequence_max_step 2, recurring_min_count 3, close_window_days 3, round_recurring_min_months 4 and the new rare_skip_prefixes setting to SYSTEM_. The default stays the research profile, so no measured number changes. The evaluation, measured.json and the README numbers block show both profiles. The browser demo uses the client profile by default and can switch back.
- The rare_skip_prefixes setting: rare_poster never flags a user id that starts with one of the listed texts.
- docs/SUMMARY.md (a short overview of the project).
- The round_recurring_min_months setting: round entries with the same debit accounts and total in at least that many different months, such as the monthly rent accrual, are not flagged by round_amount. The default is 0 (off), so no measured number changes. On synthetic data (large, 12 months, rate 0.1, seeds 101-130), round_amount precision goes from 0.4196 to 0.9625 at 4 and recall goes from 1.0000 to 0.9872. See docs/adr/0018-round-amount-recurring-series-skip.md.
- scripts/measure_round_series.py, which scores round_amount for several series minimums.
- The duplicates.sequence_max_step setting: fuzzy pairs whose invoice numbers have the same text before their final digits and differ by 1 up to that value (INV-1001 and INV-1002) are not flagged. The default is 0 (off), so no measured number changes. On synthetic data (large, 12 months, rate 0.1, seeds 101-130), duplicate_fuzzy precision goes from 0.5134 to 1.0000 at 2 and recall stays 0.8547. See docs/adr/0017-sequential-invoice-number-guard.md.
- scripts/measure_sequence.py, which scores duplicate_fuzzy for several sequence steps.
- The duplicates.recurring_min_count setting: fuzzy pairs inside a regular same-vendor, same-amount series of at least that many payments are not flagged. The default is 0 (off), so no measured number changes. On synthetic data (large, 12 months, rate 0.1, seeds 101-130), duplicate_fuzzy precision goes from 0.5134 to 0.9366 at 3 and recall stays 0.8547. See docs/adr/0016-recurring-series-skip-for-fuzzy-duplicates.md.
- scripts/measure_recurring.py, which scores duplicate_fuzzy for several series minimums.
- The close_window_days setting: an entry posted on day N of the month or earlier, where N is close_window_days, with the previous month as its period, is not flagged by period_mismatch. The default is 0, so no measured number changes. See docs/adr/0015-close-window-days.md.
- scripts/measure_close_window.py, which scores period_mismatch for several windows.
- The rare_skip_users setting: user ids that rare_poster never flags. The default is empty, so no measured number changes. See docs/adr/0014-rare-poster-skip-list.md.
- scripts/measure_skip_users.py, which scores rare_poster with and without the system user skip list.

### Changed

- analysis.html and analysis.md start with possible duplicate payments ranked by amount, with the total at stake, then the other rules with their counts and dollars.
- analysis.html is rebuilt in the report look: a one-page summary first, then the sections, with print styles for A4 and Letter and no horizontal scroll at 390 px.
- The README starts with who it is for, the problem, the result, the demo and the fixed-fee diagnostic. The measurement text moved below Quickstart.

### Fixed

- holiday_posting found no US holidays in year 9999. The year check in dates.holidays skipped 9999 by one.

## 0.1.0 - 2026-11-18

First release.

### Added

- The in-browser demo in site/, built by scripts/build_site.py. It runs synthetic data and your own CSV files in the page with Pyodide served from the Pages origin, and downloads items_to_check.csv. A browser test in CI fails on any request to another host. See docs/adr/0012-demo-unpacks-wheels-and-fetches-pyodide-at-build-time.md.
- ledgercheck.demo, the entry points the page calls.
- The Pages workflow, and a browser test job in CI that the ci job waits for.
- Scoring of typo_duplicate_payment. duplicate_fuzzy now scores against near_duplicate_payment and typo_duplicate_payment.
- The evaluation lists label types that no rule scores, and never fails on them.
- Rules core: weekend_posting, holiday_posting, round_amount, rare_poster, no_approver, period_mismatch, split_under_limit and entry_number_gap, with a plain reason for every flag.
- Duplicate checks: exact keys, then fuzzy matching blocked by amount and a date window, with a work budget.
- A Benford first digit table that prints a status line (weak_sample, not_applicable or ok) before the numbers.
- The `ledgercheck run` command, which writes items_to_check.csv, analysis.md, analysis.html and README.txt.
- The evaluation harness, `ledgercheck evaluate`, which scores the rules against synthbiz labels with bootstrap intervals over seeds.
- src/ledgercheck/measured.json, the measured rates shipped with the package, and scripts/make_measured.py to rebuild and check it. The rates, the benchmark in docs/benchmark.md and the examples were made on synthbiz 0.2.0 (tag v0.2.0, commit e60de623bba11135dac1794a8e883bcc9b02face). That data has unlabeled background rows, so precision shows false alarms.
- A duplicate search benchmark, benchmarks/bench.py, and docs/benchmark.md.
- Docs: a rewritten README, docs/adr/, DATA.md, THIRD_PARTY_NOTICES.md and SECURITY.md.
- Issue templates and a pull request template.
- examples/, built from synthbiz seed 42 with scripts/make_examples.py, which also checks them byte for byte.
- scripts/reproduce_readme.py, which rebuilds the numbers block in the README and checks it in CI.
- The metrics file lists miss_costs per label type for each rule, and unscored_label_types.
