# ledgercheck

**For.** Controllers and AP leads at companies with 5 to 200 million USD revenue, and the fractional CFOs who serve them.

**Problem.** Duplicate payments and odd journal entries hide among ordinary rows in a ledger export, and nobody has time to read every row.

**Result.** On synthetic data with planted anomalies, seven of nine rules have recall 1.0000 at the run defaults, and precision ranges from 0.3562 for no_approver to 1.0000 for duplicate_exact. These are not rates on real books. See [What was measured](#what-was-measured).

**Try it.** Run the demo in your browser at https://mehmetsean.github.io/ledgercheck/. Nothing is uploaded.

**Buy.** The fixed-fee data and payables diagnostic is at https://tuzunko.com/services/#diagnostic.

**Compared with.** It runs on your own computer, every rule is readable, the fee is fixed and the error rates are measured. It has no live connection to your accounting system and has been validated on synthetic data only.

ledgercheck checks CSV exports of journal entries, AP invoices and AP payments for patterns worth a second look. It uses only the Python standard library and runs on your own machine. It writes a list of items to check, with a plain reason for each one. It also scores nine rules against synthbiz data, where the anomalies are labeled, so each scored rule has a measured precision and recall next to it. Every flag is an item to check, not a finding of fraud or error. The output is an analysis.

Status: version 0.2.0. Changes are listed in CHANGELOG.md. What is read and where the output goes: DATA-HANDLING.md.

A sample output is in examples/ledgercheck-seed42-12m/analysis.md. It is made from synthetic data.

![The demo after a synthetic run: summary and precision and recall per rule](docs/screenshots/demo.png)

## Compared with

Three other ways to deal with duplicate payments, and how ledgercheck differs. Each fact about another product is from the page linked next to it, read on 2026-12-16. Vendor pages describe their own products, and the figures they quote are their claims, not checked here.

| | Recovery audit firms | Continuous AP monitoring software | The duplicate check in the accounting system |
|---|---|---|---|
| What it does | Reviews financial records to find overpayments and duplicate payments, then recovers them. | Checks invoices and payments as they flow through AP and your ERP. | Warns when a bill is entered again. |
| How it is paid | Generally a percentage of the recovered funds, and some firms offer fixed-fee or hourly pricing. | Pricing is not stated on the pages read. | Included in the system. |
| Source | [Auditec, recovery audit guide](https://auditecsolutions.com/recovery-audit/) | [Oversight](https://www.oversight.com/platform/payables-monitoring), [AppZen](https://www.appzen.com/ap-automation) | [QuickBooks Desktop community thread](https://quickbooks.intuit.com/community/other-questions-9/warn-about-duplicate-bill-numbers-from-same-vendor-not-working-375015) |

What the pages say:

- Recovery audit: "Generally, recovery audit firms work on a contingency basis, meaning that they only get paid a percentage of the recovered funds." The page also says some firms offer fixed-fee or hourly-rate pricing. The page is a guide published by a recovery audit firm.
- Oversight says it "continuously analyzes 100% of monitored P2P activity" and connects invoice, PO, vendor, payment and approval data across ERP, AP, procurement and accounting systems. Its pages list vendor master manipulation and shell vendors among what it detects.
- AppZen says its agents catch duplicates "before payment" and "read from and write back to the ERP and finance systems you use everyday".
- APEX Analytix (firstStrike): not confirmed. The APEX pages could not be read on 2026-12-16, so nothing is claimed here about what the product does or costs.
- Accounting system check: in the QuickBooks Desktop thread, a moderator says the warning needs the bill number, vendor name and transaction type to "match exactly", and another reply says "A00025" and "a00025" are not the same. That is the Desktop product. The check in QuickBooks Online, Xero, NetSuite and Business Central is not confirmed, because their help pages could not be read.

What ledgercheck does differently:

- It runs on your own computer and reads exports you choose. Nothing leaves the machine and there is no network call.
- Every rule is readable in the code and in the Rules table, and the reason for each item is written out.
- The diagnostic is a fixed fee, not a share of recovered money: https://tuzunko.com/services/#diagnostic.
- Its error rates per rule are measured and shown in [What was measured](#what-was-measured), with the caveat that they come from synthetic data.
- It also finds near duplicates, where the amount matches and the vendor name or invoice number is close but not the same.

What it does not do:

- No live connection to your accounting system. You export files and run it on them, so it looks at the past and does not stop a payment.
- No vendor master monitoring.
- It has been validated on synthetic data only so far. Rates on real books may differ.
- It does not recover money. It lists items for you to check, and recovering a payment is a step you take with the vendor.

## Who it is for

- People who review journal entries and AP payments at small and mid-size companies and want a first pass before a close or before outside accountants start.
- Analytics engineers who want rules they can read, run and test.
- Instructors who want to show what each rule catches and misses on labeled data.

## Disclaimer

Decision support only, not legal, tax, accounting or assurance advice. No guarantee of compliance, and no guarantee that all errors or duplicate payments are found. False positives and misses are expected; the measured rates are shown.

## Quickstart

These steps work from a clean clone. They need Python 3.11 or newer and git.

1. Clone the repo and enter it.

```
git clone https://github.com/mehmetsean/ledgercheck
cd ledgercheck
```

2. Make a virtual environment and install ledgercheck with the eval extra. The extra installs synthbiz, which makes the synthetic data.

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[eval]"
```

On Windows, run `.venv\Scripts\activate` instead.

3. Make synthetic data and run the rules on it.

```
synthbiz generate --seed 42 --size small --months 12 --out data
ledgercheck run data --out results
```

4. Open results/analysis.md. The items are in results/items_to_check.csv. A finished copy of this run is in examples/.

5. To run on a QuickBooks Online export, put Journal.csv, Bills.csv and BillPayments.csv in one folder and use the qbo preset. The column layout is in [docs/import-formats.md](docs/import-formats.md). A synthetic example is in tests/fixtures/exports/qbo. Every preset also reads .xlsx files with the same names after `pip install 'ledgercheck[xlsx]'`.

```
ledgercheck run tests/fixtures/exports/qbo --from qbo --out results-qbo
```

Add `--date-order day_first` if your dates read day/month/year. This preset has no user, approver or period columns, so three rules are skipped and the analysis says which.

For Xero, put AccountTransactions.csv, PayableInvoices.csv and Payments.csv in one folder and use the xero preset. A synthetic example with day/month/year dates is in tests/fixtures/exports/xero.

```
ledgercheck run tests/fixtures/exports/xero --from xero --date-order day_first --out results-xero
```

For NetSuite, save a journal search and two transaction searches as Journal.csv, Bills.csv and BillPayments.csv and use the netsuite preset. The columns are in [docs/import-formats.md](docs/import-formats.md). A synthetic example is in tests/fixtures/exports/netsuite.

```
ledgercheck run tests/fixtures/exports/netsuite --from netsuite --out results-netsuite
```

For Sage Intacct, export a General Ledger Detail custom report and two bill reports as Journal.csv, Bills.csv and BillPayments.csv and use the intacct preset. The columns are in [docs/import-formats.md](docs/import-formats.md). A synthetic example is in tests/fixtures/exports/intacct.

```
ledgercheck run tests/fixtures/exports/intacct --from intacct --out results-intacct
```

For Business Central, export the G/L Entries page and two Vendor Ledger Entries lists to CSV as Journal.csv, Bills.csv and BillPayments.csv and use the bc preset. The columns are in [docs/import-formats.md](docs/import-formats.md). A synthetic example is in tests/fixtures/exports/bc.

```
ledgercheck run tests/fixtures/exports/bc --from bc --out results-bc
```

A task-based walk through is in [docs/guide.md](docs/guide.md). Every error message and its fix is in [docs/faq.md](docs/faq.md).

The run writes items_to_check.csv, analysis.md, analysis.html and README.txt. The analysis starts with the possible duplicate payments, largest amount first, with the total at stake. Then it lists the other rules with their counts and amounts, and a table of precision and recall per rule, read from src/ledgercheck/measured.json. Those rates are measured on synthetic data (synthbiz) and do not predict results on real books.

## What was measured

**Problem.** Duplicate payments, entries with no approver and invoices split under a limit can hide among ordinary rows in a ledger export. A reviewer needs a short list to check first and needs to know how often each rule is wrong.

**What was measured.** Nine rules were scored against anomalies that synthbiz plants and labels in synthetic data (size large, 12 months, planted rate 0.1, report seeds 101-130). A flag on a legitimate background row counts as a false alarm. The blocked duplicate search was timed on one synthetic dataset (seed 42, 1,387 payments).

**Result.** At the run defaults, seven of nine rules have recall 1.0000, and precision ranges from 0.3562 for no_approver to 1.0000 for duplicate_exact. With sequence_max_step 2, duplicate_fuzzy precision rises from 0.5134 to 1.0000 on this data, a value picked on the report seeds (see [How to read the numbers](#how-to-read-the-numbers)). The blocked search made 167 pair compares instead of 961,191 for an all-pairs search, with the same near duplicate recall, 0.868. Details are in [Numbers](#numbers).

## Rules

| Rule | What it flags |
| --- | --- |
| weekend_posting | An entry posted on a Saturday or Sunday. |
| holiday_posting | An entry posted on a US federal holiday, or on a date you add in the settings file. |
| round_amount | An entry whose debit total is a whole multiple of a step setting. |
| rare_poster | An entry created by a user id that posts under a share threshold of that source type. It says the id posts rarely, nothing more. |
| no_approver | An entry with an empty approved_by. |
| period_mismatch | An entry whose period differs from the month of its posting date. |
| split_under_limit | Two or more invoices from one vendor, close in time, each just under the approval limit setting and together at or over it. |
| duplicate_exact | The same invoice paid twice, or the same vendor, invoice number and amount paid twice. |
| duplicate_fuzzy | Payments with the same amount inside a date window and a similar vendor name and invoice number. |
| entry_number_gap | A missing number in the journal entry id sequence. Not scored. |
| benford_first_digit | A first digit table for one amount field, printed with a status line (weak_sample, not_applicable or ok). Not scored. |

The approval limit, the round step, the windows and the thresholds are settings. Pass a JSON file with `--settings`. If the data folder has a synthbiz `manifest.json` with `approval_limit_cents`, `run` and `evaluate` use that value as the approval limit. A value in the settings file wins over the manifest, and without a manifest the default of 500,000 cents applies. `--profile client` (or `"profile": "client"` in the settings file) starts from the client settings: `sequence_max_step` 2, `recurring_min_count` 3, `close_window_days` 3, `round_recurring_min_months` 4, and `rare_skip_prefixes` set to `SYSTEM_`, which keeps rare_poster from flagging user ids that start with it. Any other value in your settings file replaces the profile value. The default profile is `research`, which keeps every setting at its default, so the measured numbers do not change. The numbers block shows both profiles side by side and how many items the seed 42 demo run lists under each. The values were picked on synthetic data. The browser demo uses the client profile by default and can switch back. `rare_skip_users` in the settings file is a list of user ids that rare_poster never flags, for system or batch users. It is empty by default, so the measured numbers do not change. Their entries still count toward the source type total. `close_window_days` is a number from 0 to 31. An entry posted on that day of the month or earlier, with the previous month as its period, is normal close activity and period_mismatch skips it. It is 0 by default, so the measured numbers do not change. `recurring_min_count` under `duplicates` is 0 (off) or at least 2. With 3, duplicate_fuzzy skips pairs inside a regular series of same-vendor, same-amount payments, such as a weekly fixed invoice. `sequence_max_step` under `duplicates` is 0 (off) or the largest invoice number step to skip. With 2, duplicate_fuzzy skips INV-1001 and INV-1002 style pairs. `round_recurring_min_months` is 0 (off) or at least 2. With 4, round_amount skips round entries with the same debit accounts and total in at least 4 different months, such as the monthly rent accrual. See the Limits section below. A JSON column map (`--column-map`) lets you read an export that does not use synthbiz column names. In the column map, `"amounts": "flexible"` reads dollar amounts written as `$1,234.50`, `USD 1,234.50`, `(1,234.50)` or `1,234.50-`, and `"date_order": "us"` or `"day_first"` reads dates such as `3/5/2025`. The default stays strict.

## Check the numbers

Most numbers in this README are in the numbers block below. Caps, limits, the Python version, the pinned commit and the benchmark figures are checked by tests/test_readme_facts.py. Run these from the repo root after `pip install -e ".[eval]"`.

```
python scripts/reproduce_readme.py --check
python scripts/make_measured.py --check
python benchmarks/bench.py --quick
python scripts/make_examples.py --check
```

- reproduce_readme.py --check rebuilds the numbers block and exits 1 if it differs from the one below.
- make_measured.py --check reruns the evaluation and exits 1 if src/ledgercheck/measured.json differs.
- bench.py --quick runs a small 3 month duplicate search benchmark with one repeat. It exits non-zero if blocking misses a same-amount match inside the window.
- make_examples.py --check rebuilds the examples folders and compares them byte for byte.

Rebuild the shipped rates with `python scripts/make_measured.py`. The full benchmark is `python benchmarks/bench.py`.

## Evaluate

The evaluate command scores the rules against the labeled anomalies in synthbiz data. It needs the eval extra.

```
ledgercheck evaluate data/
ledgercheck evaluate --size large --months 12 --tune-seeds 1-10 --seeds 101-130 --rate 0.1 --out eval/
```

The first form scores one labeled folder. The second generates each seed in memory and reports at the run defaults on the report seeds. For the two rules that have a setting to tune (duplicate_fuzzy and rare_poster) it also picks the fuzzy thresholds and the rare_share with the lowest placeholder cost on the tuning seeds, keeps the default on a tie, and shows the tuned rows next to the default rows. It writes evaluation.md, evaluation.html, metrics.json and README.txt. Intervals are 95 percent percentile bootstrap intervals over seeds (2,000 draws, fixed RNG seed). Costs are placeholders; pass your own with --costs. Limits: 50 tuning seeds, 200 report seeds, and (tuning seeds + report seeds) times months at most 6,000.

## How to read the numbers

- The data comes from synthbiz 0.2.0 at commit e60de623bba11135dac1794a8e883bcc9b02face, the commit pinned in pyproject.toml. It adds legitimate background rows that labels.csv does not list. The synthbiz README.txt in the data folder says the background rows are legitimate and not listed in labels.csv, and manifest.json counts them. Every flag on one of them counts as a false alarm for that rule. The precision shown is on synthetic data, not on real books.
- With synthbiz 0.1.x most rules showed a precision of 1.0, because the data had no ordinary rows for those rules to hit. That 1.0 did not show the false alarms a rule raises on ordinary entries. The lower precision here is the number to read.
- Which background rows each rule flags:
  - weekend_posting: system batch entries on weekends and the quarter-end weekend close entries made by a person.
  - holiday_posting: system batch entries on US federal holidays.
  - no_approver: system batch entries and recurring system entries, which have no approver.
  - period_mismatch: close-window accruals posted on business days 1 to 3 with the previous period.
  - round_amount: the round monthly rent accrual and the entries made from the round monthly retainer invoice.
  - rare_poster: the CFO and the tax accountant, who post rarely.
  - duplicate_fuzzy: the weekly freight invoices, whose invoice numbers are one apart.
  - duplicate_exact: none. No background row repeats a vendor, invoice number and amount, so it has no false positives and is the only rule at a precision of 1.0.
  - split_under_limit: none. No background kind targets it. Its false positives are ordinary invoices: two invoices from one vendor inside the split window, each in the band under the approval limit and together over it. The clean ledger run below shows these items. The same kind of false positive was already in the 0.1.x numbers.
- A zero-width interval means every report seed scored the same. It is not high certainty.
- rare_poster at its default rare_share and duplicate_fuzzy at its default thresholds miss some planted rows. The tuned rows use the settings picked on the tuning seeds. Both are in the numbers block.
- rare_skip_users: synthbiz posts system entries under SYSTEM_BATCH and SYSTEM_RECURRING. At the default rare_share of 0.05 they are not flagged, so the skip list changes nothing there. It matters when you raise rare_share to catch more rare posters. On the data behind the numbers block (large, 12 months, rate 0.1, report seeds 101-130), rare_share 0.1 without the list gives 2,340 flags at precision 0.3333 and recall 1.0000. With both system ids listed it gives 930 flags at precision 0.8387 and recall 1.0000. The default rare_share of 0.05 without the list gives 875 flags at precision 0.8286 and recall 0.9295, so rare_share 0.1 with the list is better on both. Reproduce with `python scripts/measure_skip_users.py --seeds 101-130`. On synthetic data only.
- close_window_days: synthbiz posts close-window accruals on business days 1 to 3, which is day 1 to 5 of the month. At the default of 0 they are flagged. On the data behind the numbers block (large, 12 months, rate 0.1, report seeds 101-130), period_mismatch has precision 0.5417 and recall 1.0000 at 0. At 3 it has precision 0.7761 and recall 1.0000. At 5 it has precision 1.0000 and recall 0.9718, because planted entries posted on day 4 or 5 are hidden too. Reproduce with `python scripts/measure_close_window.py --seeds 101-130`. On synthetic data only.
- recurring_min_count: synthbiz posts a weekly fixed freight invoice with counting invoice numbers, so duplicate_fuzzy flags it again and again. On the data behind the numbers block (large, 12 months, rate 0.1, report seeds 101-130), duplicate_fuzzy has 2,647 flags, precision 0.5134 and recall 0.8547 at the default of 0. At 3 it has 1,451 flags, precision 0.9366 and recall 0.8547. At 2 recall falls to 0.5094. A real duplicate that sits on the cadence of a real series would be hidden too. Reproduce with `python scripts/measure_recurring.py --seeds 101-130 --minimums 0,2,3`. On synthetic data only.
- sequence_max_step: duplicate_fuzzy flags payments of the same amount to one vendor whose invoice numbers count up (INV-1001, INV-1002). On the data behind the numbers block (large, 12 months, rate 0.1, report seeds 101-130), duplicate_fuzzy has 2,647 flags, precision 0.5134 and recall 0.8547 at the default of 0. At 1 it has precision 0.5758. At 2 it has 1,359 flags, precision 1.0000 and recall 0.8547, and recall stays the same up to 1000 on this data. Real books may differ: a large value hides adjacent swap typos such as 1012 and 1021, and a real second payment of the next number is hidden too. Keep it small. Reproduce with `python scripts/measure_sequence.py --seeds 101-130 --steps 0,1,2,5,10,20,100,1000`. On synthetic data only.
- round_recurring_min_months: round_amount flags the monthly rent accrual and the entries from a monthly retainer invoice, which repeat the same round total. On the data behind the numbers block (large, 12 months, rate 0.1, report seeds 101-130), round_amount has 1,859 flags, precision 0.4196 and recall 1.0000 at the default of 0. At 4 it has 800 flags, precision 0.9625 and recall 0.9872, because 10 planted round entries share an account and total with a recurring series and are hidden too. At 2 recall falls to 0.8513, so use 4 or more, and less than the number of months in the data. Reproduce with `python scripts/measure_round_series.py --seeds 101-130 --minimums 0,2,4`. On synthetic data only.
- Typo duplicates: synthbiz plants them (typo_duplicate_payment, an invoice number with one deletion, duplication or adjacent swap). duplicate_fuzzy scores against them and near_duplicate_payment together. The numbers block shows the recall on typo duplicates at the run defaults and the recall of duplicate_fuzzy at the tuned invoice_threshold, which is higher. It flags more payments, and its precision is a little higher too, see the tuned rows.
- "Caught by any scored rule" (shown in the evaluation report) counts a labeled unit as caught when a flag from any of the nine scored rules lands on it. entry_number_gap and benford_first_digit are not scored.
- Label types that no rule scores are never an error. A folder score lists them with their counts.

A clean ledger still has items to check. To see what the rules flag when nothing is planted (synthbiz with seed 42, size small, 12 months, rate 0 and the other defaults), run these two commands, then open /tmp/clean_ledger_out/analysis.md and read the "Other rules" table.

```
synthbiz generate --anomaly-rate 0 --out /tmp/clean_ledger
ledgercheck run /tmp/clean_ledger --out /tmp/clean_ledger_out
```

That run still holds the background rows, so many rules show items. They are the rows listed above: weekend and holiday system entries, entries with no approver, close-window accruals, round rent and retainer entries, rare posters and freight invoices. split_under_limit items and one round_amount item (the opening entry) come from ordinary rows. items_to_check.csv lists every item, and the numbers block has the counts.

## Numbers

Written by scripts/reproduce_readme.py. Do not edit by hand.

<!-- numbers:start -->
### Measured rates, synthetic data

Command: `ledgercheck evaluate --size large --months 12 --tune-seeds 1-10 --seeds 101-130 --rate 0.1`. Size large, 12 months, planted rate 0.1, tuning seeds 1-10, report seeds 101-130. Run defaults: 0.05 rare_share, 0.8 name_threshold, 0.8 invoice_threshold.

| Rule | Flags | Precision | Recall |
| --- | --- | --- | --- |
| duplicate_exact | 810 | 1.0000 | 1.0000 |
| duplicate_fuzzy | 2647 | 0.5134 | 0.8547 |
| holiday_posting | 1110 | 0.7027 | 1.0000 |
| no_approver | 2190 | 0.3562 | 1.0000 |
| period_mismatch | 1440 | 0.5417 | 1.0000 |
| rare_poster | 875 | 0.8286 | 0.9295 |
| round_amount | 1859 | 0.4196 | 1.0000 |
| split_under_limit | 1800 | 0.4319 | 1.0000 |
| weekend_posting | 1260 | 0.6190 | 1.0000 |

Flags and counts are summed over the 30 report seeds. Precision is true positives over true plus false positives. True positives are counted per labeled unit and false positives per flag, so Flags can be lower than that sum when one flag covers several units. split_under_limit is the example: 1800 flags, 780 true positives plus 1026 false positives is 1806.

Tuned rows (settings picked on the tuning seeds):

| Rule | Flags | Precision | Recall |
| --- | --- | --- | --- |
| duplicate_fuzzy | 3008 | 0.5286 | 1.0000 |
| rare_poster | 875 | 0.8286 | 0.9295 |

rare_poster has recall 0.9295 at rare_share 0.05. Tuning kept rare_share 0.05, so its tuned row equals its default row.

duplicate_fuzzy at invoice_threshold 0.8 has recall 0.8547. At invoice_threshold 0.6 it has recall 1.0000.

typo_duplicate_payment: 549 of 780 labeled payments are flagged by a scored rule at the run defaults, recall 0.7038 (95 percent interval 0.6744 to 0.7321).

### Client profile and research defaults

Same data and report seeds as the rates above. The research columns are the run defaults. The client columns use `--profile client`.

The client profile sets sequence_max_step 2, recurring_min_count 3, close_window_days 3, round_recurring_min_months 4 and skips rare posters whose id starts with SYSTEM_. These values were picked on synthetic data, so the gain may be smaller on real books.

| Rule | Research flags | Research precision | Research recall | Client flags | Client precision | Client recall |
| --- | --- | --- | --- | --- | --- | --- |
| duplicate_exact | 810 | 1.0000 | 1.0000 | 810 | 1.0000 | 1.0000 |
| duplicate_fuzzy | 2647 | 0.5134 | 0.8547 | 1359 | 1.0000 | 0.8547 |
| holiday_posting | 1110 | 0.7027 | 1.0000 | 1110 | 0.7027 | 1.0000 |
| no_approver | 2190 | 0.3562 | 1.0000 | 2190 | 0.3562 | 1.0000 |
| period_mismatch | 1440 | 0.5417 | 1.0000 | 1005 | 0.7761 | 1.0000 |
| rare_poster | 875 | 0.8286 | 0.9295 | 875 | 0.8286 | 0.9295 |
| round_amount | 1859 | 0.4196 | 1.0000 | 800 | 0.9625 | 0.9872 |
| split_under_limit | 1800 | 0.4319 | 1.0000 | 1800 | 0.4319 | 1.0000 |
| weekend_posting | 1260 | 0.6190 | 1.0000 | 1260 | 0.6190 | 1.0000 |

The browser demo with its default inputs (seed 42, 12 months, size small, planted rate 0.1) lists 201 items to check under the research defaults and 117 items to check under the client profile.

### Clean ledger

synthbiz with anomaly rate 0 and seed 42, then `ledgercheck run`. Items to check: 169. Rules with items:

- duplicate_fuzzy: 41
- holiday_posting: 11
- no_approver: 47
- period_mismatch: 11
- rare_poster: 5
- round_amount: 36
- split_under_limit: 2
- weekend_posting: 16

### Duplicate search benchmark

Rows are copied from docs/benchmark.md and this script does not rerun them. Times are from one machine, see that file for the machine. A test reruns the exact key and blocked methods on 12 months and checks their near duplicate counts and recall against that file. It also checks the blocked compare count.

large, 12 months, 1,387 payments:

| Method | Pair compares | Time s | Near P | Near R |
| --- | --- | --- | --- | --- |
| exact key only | 0 | 0.002 | n/a | 0.000 |
| all-pairs fuzzy | 961,191 | 14.112 | 0.430 | 0.868 |
| blocked fuzzy | 167 | 0.005 | 0.529 | 0.868 |

All-pairs matches that blocking leaves out: 244, of which 9 have a different amount.

large, 36 months, 4,439 payments:

| Method | Pair compares | Time s | Near P | Near R |
| --- | --- | --- | --- | --- |
| exact key only | 0 | 0.007 | n/a | 0.000 |
| all-pairs fuzzy | 9,850,141 | 146.359 | 0.336 | 0.842 |
| blocked fuzzy | 526 | 0.016 | 0.489 | 0.842 |

All-pairs matches that blocking leaves out: 1191, of which 91 have a different amount.

### Example folders

examples/ holds synthbiz seed 42, size small, 12 months, and the analysis of it. The synthetic data has 6 planted anomalies. The analysis lists 176 items to check:

- duplicate_exact: 1
- duplicate_fuzzy: 43
- holiday_posting: 11
- no_approver: 47
- period_mismatch: 11
- rare_poster: 5
- round_amount: 37
- split_under_limit: 4
- weekend_posting: 17
<!-- numbers:end -->

## Benchmark summary

After `pip install -e ".[eval]"`, `python benchmarks/bench.py` times exact-key matching, all-pairs fuzzy matching and the blocked fuzzy search on synthetic data (synthbiz, seed 42, size large). The benchmark tables in the numbers block show the compare counts, times and near duplicate precision and recall for 12 and 36 months. Blocked fuzzy compares far fewer pairs than all-pairs and finds the same planted near and typo duplicates on this data, at the run defaults. Exact-key matching finds none of them. Both fuzzy methods have a low precision here, partly because of legitimate weekly freight invoices with invoice numbers one apart, which synthbiz does not label. All-pairs also matches pairs with a different amount or outside the date window. This is synthetic data, not real books. The full tables and the machine details are in docs/benchmark.md. Times are from one machine and may differ on yours. Add `--quick` for a small 3 month run with one repeat.

## Limits

- The skip list (`rare_skip_users`) matches user ids exactly, with the same case and no whitespace around them. Each id is 1 to 200 characters and the list holds at most 10,000. The tuning step does not use it.
- Measurements on synthetic data do not predict results on real books. Rates on real books may differ.
- Blocked fuzzy duplicate search compares only payments with the same amount, so a near duplicate whose amount was changed is never found. On the 36 month benchmark all-pairs fuzzy found 91 different-amount pairs, and none of them was planted. synthbiz plants near and typo duplicates with the amount of the original payment (`_near_duplicate` and `_typo_duplicate` in src/synthbiz/anomalies.py), and tests/test_evaluate_seeds.py checks this on labels. docs/benchmark.md shows 263 near duplicate false positives for that run. They also include pairs outside the date window and legitimate background rows. The numbers block lists the pair count for both sizes. The reason for blocking is speed, see docs/adr/0004-fuzzy-duplicates-are-blocked.md.
- duplicate_fuzzy finds a typo duplicate only when the amount is the same and the invoice numbers are similar enough. At the run defaults it flags part of the planted typo duplicates, see the numbers block. A lower invoice_threshold finds more and flags more payments, see the tuned rows.
- The holiday calendar is US federal holidays only, computed by rule. You can add dates in the settings file.
- Input is CSV only. Parquet, Excel and direct ERP or bank connections are not supported.
- Input caps: 3,000,000 rows per file, 5,000,000 rows in the folder, 500,000,000 bytes per file, 1,000,000,000 bytes in the folder, 128 characters in a field and 256 characters in a vendor name. A file over a cap is refused with a clear message.
- The fuzzy duplicate search stops with an error when its work passes max_cell_steps (400,000,000 by default), which can happen when many payments share one amount in one window.
- entry_number_gap and benford_first_digit are not scored, so they have no measured rates.
- Text is English only. Vendor name matching strips an English list of legal suffixes, and every reason is written in English.

## Demo

The demo runs in your browser at https://mehmetsean.github.io/ledgercheck/. You can also build and run it locally.

It has two modes. Synthetic data makes synthbiz data from a seed, a size, a number of months and a planted anomaly rate, runs the rules and scores each flag as a hit, a false alarm or a miss, with precision, recall and F1 per rule. Your files lets you choose CSV files, say which file is which table and which column is which field, and run. It shows the items to check and a Benford table, and it gives you items_to_check.csv to download. Files are read in the page and nothing is uploaded. The page serves Python (Pyodide) and both wheels from its own site, and its Content-Security-Policy blocks any background request to another host. Links you click still open. GitHub Pages sees the normal page request (IP address, browser), as any web host does, and never your files. A meta CSP cannot set frame-ancestors and GitHub Pages cannot set headers, so another site could frame the page. The page has no login and sets no cookies. A framed copy cannot read your files or the results, but framing is a known limit. A browser test in CI fails on any request to another host. The page stops at 150 MB of files in total, because a browser tab can run out of memory. The command line has no such limit.

Build and run it locally. This needs Python 3.11 or newer, git and network access to download the Pyodide archive once. The script checks the archive against a pinned sha256 and stops on a mismatch.

```
pip install -e ".[browser]"
python scripts/build_site.py
python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open http://127.0.0.1:8000/. To run the browser test, install Chromium once with `python -m playwright install chromium`, keep the server running, and run this in a second terminal.

```
LEDGERCHECK_DEMO_URL=http://127.0.0.1:8000/ pytest tests_browser --no-cov
```

The unit tests for the page entry points are in tests/test_demo.py and run with the normal `pytest`. See docs/adr/0012-demo-unpacks-wheels-and-fetches-pyodide-at-build-time.md for how the site is built.

## Contributions

Outside code contributions are not accepted. Bug reports by issue are fine.

## License

All rights reserved. You may view the code and run it to evaluate it. Commercial use needs a paid license from Mehmet Tuzunkan: https://www.linkedin.com/in/mstuzunkan
