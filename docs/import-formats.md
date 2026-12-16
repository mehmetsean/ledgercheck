# Import formats

`ledgercheck run DATA --from <system> --out OUT` reads the CSV exports of one accounting system from the folder DATA and turns them into the tables the rules use. Dates are read as month/day/year. Add `--date-order day_first` for day/month/year. Amounts may have thousand separators, a leading `$` or `USD`, parentheses or a trailing minus. Every error names the file, the line, the column and the value.

Each layout below says where its headers come from and the date the source was read. Headers that could not be confirmed on a vendor help page are marked "not confirmed". Check the headers against your own export before the first run.

## QuickBooks Online (`--from qbo`)

Put the exports in one folder with these file names. Export to CSV, or save the Excel export as CSV.

| File | Report in QuickBooks Online | Columns read |
|---|---|---|
| Journal.csv | Journal | Date, Transaction Type, Num, Account, Debit, Credit |
| Bills.csv | A bills list with one row per bill | Date, Num, Vendor, Amount |
| BillPayments.csv | Bill Payment List | Date, Num, Vendor, Amount |

All three files are optional, but at least one must be present. Title lines above the header row and a Total row at the end are skipped. Other columns, such as Name and Memo/Description, are not read.

Sources, read on 2026-12-16:
- Journal report columns Date, Transaction Type, Name, Memo/Description, Account, Debit, Credit: community answers, https://blog.coupler.io/export-journal-entries-from-quickbooks/ and https://quickbooks.intuit.com/community/other-questions-72/how-do-i-export-journal-entry-data-with-memo-information-showing-in-the-export-dataset-144447. The Num column in the Journal report is not confirmed.
- Bill Payment List columns Date, Num, Vendor, Amount: a user report in https://quickbooks.intuit.com/community/reports-and-accounting-5/bill-payment-list-report-46499. Intuit's help pages list no default columns, so these headers are not confirmed. Use Customize, then Rows/Columns, to show them.
- Bills.csv: no Intuit page names a bills list report with these columns. The headers Date, Num, Vendor and Amount are not confirmed. Build the list with Customize on a bill report, or rename the columns of your export to these four.

How the tables are built:
- A Journal row with a Date starts or continues an entry. A row with no Date belongs to the entry above it. An entry is closed when its debits equal its credits.
- The entry id is the Transaction Type and the Num, for example "Journal Entry 12". With no Num it is the type, the date and the file line.
- The Journal report has no user, approver or period column. The rules no_approver, rare_poster and period_mismatch are skipped, and the analysis says so.
- A bill payment is tied to a bill of the same vendor and amount dated on or before it, because the exports carry no link between them. A payment with no unused bill left reuses the latest match, so a second payment of one bill shows up as a repeat. A payment with no matching bill is still checked for near duplicates against other payments.
- The Transaction Detail by Account report is not read yet. It has one signed Amount column and group headings, and its layout is not confirmed.
