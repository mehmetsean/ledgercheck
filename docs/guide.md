# Guide

This guide takes one task at a time. Every command runs on your own computer, and nothing is sent anywhere. Errors are explained in [faq.md](faq.md). The exact column headers for each system are in [import-formats.md](import-formats.md).

## 1. Install

You need Python 3.11 or newer.

```
git clone https://github.com/mehmetsean/ledgercheck
cd ledgercheck
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

On Windows, run `.venv\Scripts\activate` instead. To read Excel files, also run `pip install 'ledgercheck[xlsx]'`.

## 2. Export from your system

Put the exports for one run in one new folder. Use the file names in the table. Every file is optional, but at least one must be present, and a rule that needs a missing table is skipped (the analysis says which).

| System | `--from` | Journal | Bills | Payments |
|---|---|---|---|---|
| QuickBooks Online | `qbo` | Journal.csv | Bills.csv | BillPayments.csv |
| Xero | `xero` | AccountTransactions.csv | PayableInvoices.csv | Payments.csv |
| NetSuite | `netsuite` | Journal.csv | Bills.csv | BillPayments.csv |
| Sage Intacct | `intacct` | Journal.csv | Bills.csv | BillPayments.csv |
| Business Central | `bc` | Journal.csv | Bills.csv | BillPayments.csv |

Which report to export in each system, and the column headers read, are in [import-formats.md](import-formats.md). Several headers are marked "not confirmed" there. Compare the first row of your export with that file before the first run. Pick a period that covers at least the last 12 months of payments if you can, because duplicates often sit months apart.

For `.xlsx` exports, keep the same file name with the ending `.xlsx`.

## 3. Run

Run it on the folder, with the preset for your system. These commands use the synthetic examples that ship with the repository. Replace the folder with yours.

```
ledgercheck run tests/fixtures/exports/qbo --from qbo --out results-qbo
ledgercheck run tests/fixtures/exports/xero --from xero --date-order day_first --out results-xero
ledgercheck run tests/fixtures/exports/netsuite --from netsuite --out results-netsuite
ledgercheck run tests/fixtures/exports/intacct --from intacct --out results-intacct
ledgercheck run tests/fixtures/exports/bc --from bc --out results-bc
```

Dates are read as month/day/year. Add `--date-order day_first` if your export writes day/month/year. The `--out` folder must be new or empty. Add `--force` to replace the files of an earlier run.

If your export is not one of these systems, give a JSON column map instead of `--from`. See the README, section Rules, for the keys.

## 4. Read the report

The run writes four files into the output folder.

| File | What it is |
|---|---|
| analysis.html | The report. Open it in a browser. The first page is a summary. Use the browser's print dialog and "Save as PDF" for a PDF. |
| analysis.md | The same content as plain text. |
| items_to_check.csv | One row per item, for filtering in a spreadsheet. |
| README.txt | A short note on the files. |

Read the report in this order.

1. The summary page: period, rows read, items to check, the money at stake and the top five items.
2. "Possible duplicate payments": every pair, largest amount first, with the vendor, both dates, both invoice numbers, the rule and the reason. Check each pair in your system. A pair is an item to check, not a finding.
3. The other rules, each with its count and the dollars it touches. A rule with a low measured precision is noisy. The table of precision and recall per rule shows which ones. The rates come from synthetic data, so real books may differ.
4. The list of skipped rules, which says what data was missing.

## 5. Tune the settings

Two profiles are built in. The default is `research`, which keeps every setting at its default. `--profile client` uses settings that remove common noise, such as weekly fixed invoices and month-end accruals, and ignores user ids that start with `SYSTEM_`.

```
ledgercheck run tests/fixtures/exports/qbo --from qbo --profile client --out results-client
```

To change single values, write a JSON file and pass it with `--settings`. A value in the file replaces the profile value. This file sets the approval limit to 25,000 dollars, adds a holiday and skips a batch user:

```
{
  "profile": "client",
  "approval_limit_cents": 2500000,
  "extra_holidays": ["2025-12-24"],
  "rare_skip_users": ["BATCH_USER"]
}
```

```
ledgercheck run tests/fixtures/exports/qbo --from qbo --settings settings.json --out results-tuned
```

The full list of settings, what each one hides and the measured effect on synthetic data are in the README, sections Rules and How to read the numbers. A setting that hides more items can also hide a real one, so change one value at a time and read the items it removes.

## 6. Check the result on a known case

To see what the rules do on data where the answers are known, make synthetic data and score it.

```
pip install -e ".[eval]"
synthbiz generate --seed 42 --size small --months 12 --out data
ledgercheck run data --out results
ledgercheck evaluate data
```

`evaluate` prints precision and recall per rule against the labeled anomalies. Use it to understand the rules, not to predict your own books.
