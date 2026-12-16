# Import formats

`ledgercheck run DATA --from <system> --out OUT` reads the CSV exports of one accounting system from the folder DATA and turns them into the tables the rules use. Dates are read as month/day/year. Add `--date-order day_first` for day/month/year. Amounts may have thousand separators, a leading `$` or `USD`, parentheses or a trailing minus. Every error names the file, the line, the column and the value.

## Excel files

Each preset also reads `.xlsx` files. Name the file like the CSV in the table, with the ending `.xlsx` (for example `Journal.xlsx`). If both exist, the CSV is read. Only the first sheet is read, and cached values are used, not formulas. Date cells and number cells work as well as text cells. Install the reader with `pip install 'ledgercheck[xlsx]'`. Without it, an `.xlsx` file stops with a message that names the extra. For a line number in an error, read the Excel row number.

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

## Xero (`--from xero`)

Put the exports in one folder with these file names. Export each report to CSV, or save the Excel export as CSV. Run the reports without grouping, so every row is one line with a date. Use `--date-order day_first` if your Xero uses day/month/year dates, which is the default for most regions outside the United States.

| File | Report in Xero | Columns read |
|---|---|---|
| AccountTransactions.csv | Account Transactions, all accounts, with the Account column | Date, Source, Reference, Account, Debit, Credit |
| PayableInvoices.csv | Payable Invoice Detail | Invoice Date, Invoice Number, Contact, Gross |
| Payments.csv | A list of bill payments with one row per payment | Date, Reference, Contact, Amount |

All three files are optional, but at least one must be present. Title lines above the header row and a Total row at the end are skipped. Other columns, such as Description, are not read.

Sources, read on 2026-12-16:
- Account Transactions: Xero's help pages could not be read by the tool used for this work (they load with a script). The column names Date, Source, Description, Reference, Debit and Credit come from user posts on https://community.xero.com/business/discussion/4393287. The Account column and the exact export headers are not confirmed.
- Payable Invoice Detail: user posts at https://productideas.xero.com/forums/967133-reports-tax/suggestions/45486706-payable-invoice-detail-report-total-invoices-pay name the optional columns Due Date, Description, Gross, Tax and Net, and grouping by Contact. The headers Invoice Date, Invoice Number, Contact and Gross are not confirmed.
- Payments.csv: no Xero page names a payments export with these columns. The headers Date, Reference, Contact and Amount are not confirmed. Rename the columns of your export to these four.

How the tables are built:
- The entry id is the Source and the Reference, for example "Manual Journal MJ-1". An entry ends when its debits equal its credits.
- The Account Transactions report has no user, approver or period column. The rules no_approver, rare_poster and period_mismatch are skipped, and the analysis says so.
- A payment is tied to a bill of the same contact and amount dated on or before it, the same way as for QuickBooks Online.

## NetSuite (`--from netsuite`)

NetSuite has no fixed export for these tables, so this layout is a recommended one. Build three saved searches with the record type Transaction, show the columns below with exactly these labels, and export each result to CSV. Dates are read as month/day/year unless you pass `--date-order day_first`.

| File | Saved search | Columns read |
|---|---|---|
| Journal.csv | Type is Journal, one row per line | Date, Type, Document Number, Account, Debit, Credit |
| Bills.csv | Type is Bill, main line only | Date, Document Number, Name, Amount |
| BillPayments.csv | Type is Bill Payment, main line only | Date, Document Number, Name, Amount |

All three files are optional, but at least one must be present. Title lines above the header row and a Total row at the end are skipped. Other columns are not read.

Sources, read on 2026-12-16:
- Journal search: an Oracle community answer describes a Transaction saved search with the criteria Type = Journal and the results Document Number, Date, Account, Debit and Credit, https://community.oracle.com/netsuite/english/discussion/4493539/nsc-journal-entry-saved-search-to-show-document-numbers-and-other-fields. The Oracle help pages list Internal ID, Type, Posting Period and Date as transaction fields, https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_161097418588.html. The exact column labels Debit and Credit are not confirmed. Your account may label them Amount (Debit) and Amount (Credit). Set the column labels to the names above.
- Bills.csv and BillPayments.csv: Name is the Entity field of a transaction, and Amount is the transaction amount, same Oracle help page. The two searches themselves are not described on a help page, so this layout is not confirmed.

How the tables are built:
- The entry id is the Type and the Document Number, for example "Journal JE-1". An entry ends when its debits equal its credits.
- A saved search has no approver, user or period column unless you add one. The rules no_approver, rare_poster and period_mismatch are skipped, and the analysis says so.
- A payment is tied to a bill of the same name and amount dated on or before it, the same way as for QuickBooks Online.

## Sage Intacct (`--from intacct`)

This layout is a recommended one and is not confirmed against Sage Intacct help pages or a real account. Build three custom reports, show the columns below with exactly these labels, and export each to CSV. Dates are read as month/day/year unless you pass `--date-order day_first`.

| File | Report | Columns read |
|---|---|---|
| Journal.csv | General Ledger Detail, one row per line | Entry date, Journal, Document number, Account, Debit, Credit |
| Bills.csv | Accounts Payable bills | Date, Bill number, Vendor name, Amount |
| BillPayments.csv | Accounts Payable payments | Payment date, Reference number, Vendor name, Amount |

All three files are optional, but at least one must be present. Title lines above the header row and a Total row at the end are skipped. Other columns are not read.

Sources, read on 2026-12-16:
- The Sage Intacct help page for the General Ledger report could not be read (HTTP 404). A search result describes the General Ledger Detail data source (GLDETAIL) as holding journal entry detail with debit and credit amounts, https://cdn.cdata.com/help/CTN/ado/pg_SageIntacctResttable-journal.htm. Every column label above is not confirmed. Set the column labels in your report to the names above.

How the tables are built:
- The entry id is the Journal and the Document number, for example "GJ JE-1". An entry ends when its debits equal its credits.
- A custom report has no approver, user or period column unless you add one. The rules no_approver, rare_poster and period_mismatch are skipped, and the analysis says so.
- A payment is tied to a bill of the same vendor name and amount dated on or before it, the same way as for QuickBooks Online.

## Microsoft Dynamics 365 Business Central (`--from bc`)

This layout is a recommended one. The column captions are not confirmed against Business Central help pages or a real account. Open the pages below, add the columns shown with exactly these captions (personalize the page if a column is hidden), and use Export to Excel, then save as CSV. Dates are read as month/day/year unless you pass `--date-order day_first`.

| File | Page | Columns read |
|---|---|---|
| Journal.csv | G/L Entries | Posting Date, Document Type, Document No., G/L Account Name, Debit Amount, Credit Amount |
| Bills.csv | Vendor Ledger Entries, filtered to Document Type Invoice | Posting Date, External Document No., Vendor Name, Amount |
| BillPayments.csv | Vendor Ledger Entries, filtered to Document Type Payment | Posting Date, Document No., Vendor Name, Amount |

All three files are optional, but at least one must be present. Title lines above the header row and a Total row at the end are skipped. Other columns are not read.

Sources, read on 2026-12-16:
- The Business Central API reference for the general ledger entry lists the fields postingDate, documentNumber, debitAmount and creditAmount, https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/api-reference/v2.0/resources/dynamics_generalledgerentry. These are API field names, not the captions on the page, so every caption above is not confirmed.
- The Business Central help pages for the G/L Entries and Vendor Ledger Entries pages could not be read (HTTP 404 on the addresses tried). Set the captions in your export to the names above.

How the tables are built:
- The entry id is the Document Type and the Document No., or the Document No. alone when the type is blank, for example "GJ-1". An entry ends when its debits equal its credits.
- Business Central shows invoices as negative amounts in the vendor ledger. The Amount of bills and payments is read as a positive number, so the sign does not matter.
- A G/L Entries export has no approver, user or period column unless you add one. The rules no_approver, rare_poster and period_mismatch are skipped, and the analysis says so.
- A payment is tied to a bill of the same vendor name and amount dated on or before it, the same way as for QuickBooks Online.
