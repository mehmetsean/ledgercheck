"""Presets: read one accounting system's own CSV exports into a Ledger."""

import csv
from collections.abc import Callable, Iterator
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from .io import (
    FIELD_CAP,
    MAX_ROWS_PER_FILE,
    _Budget,
    _fail,
    _parse_date,
    _parse_money,
    plain,
)
from .models import Invoice, JournalLine, Ledger, Payment, Vendor

HEADER_SEARCH_ROWS = 30
QBO_FILES = ("Journal.csv", "Bills.csv", "BillPayments.csv")
QBO_JOURNAL = ("Date", "Transaction Type", "Num", "Account", "Debit", "Credit")
QBO_BILLS = ("Date", "Num", "Vendor", "Amount")
QBO_UNAVAILABLE = {
    "no_approver": "the QuickBooks Journal report has no approver column",
    "rare_poster": "the QuickBooks Journal report has no user column",
    "period_mismatch": "the QuickBooks Journal report has no period column",
}
XERO_FILES = ("AccountTransactions.csv", "PayableInvoices.csv", "Payments.csv")
XERO_JOURNAL = ("Date", "Source", "Reference", "Account", "Debit", "Credit")
XERO_BILLS = ("Invoice Date", "Invoice Number", "Contact", "Gross")
XERO_PAYMENTS = ("Date", "Reference", "Contact", "Amount")
XERO_UNAVAILABLE = {
    "no_approver": "the Xero Account Transactions report has no approver column",
    "rare_poster": "the Xero Account Transactions report has no user column",
    "period_mismatch": "the Xero Account Transactions report has no period column",
}
NS_FILES = ("Journal.csv", "Bills.csv", "BillPayments.csv")
NS_JOURNAL = ("Date", "Type", "Document Number", "Account", "Debit", "Credit")
NS_BILLS = ("Date", "Document Number", "Name", "Amount")
NS_UNAVAILABLE = {
    "no_approver": "the NetSuite journal saved search has no approver column",
    "rare_poster": "the NetSuite journal saved search has no user column",
    "period_mismatch": "the NetSuite journal saved search has no period column",
}
INTACCT_FILES = ("Journal.csv", "Bills.csv", "BillPayments.csv")
INTACCT_JOURNAL = (
    "Entry date",
    "Journal",
    "Document number",
    "Account",
    "Debit",
    "Credit",
)
INTACCT_BILLS = ("Date", "Bill number", "Vendor name", "Amount")
INTACCT_PAYMENTS = ("Payment date", "Reference number", "Vendor name", "Amount")
INTACCT_UNAVAILABLE = {
    "no_approver": "the Sage Intacct journal report has no approver column",
    "rare_poster": "the Sage Intacct journal report has no user column",
    "period_mismatch": "the Sage Intacct journal report has no period column",
}
BC_FILES = ("Journal.csv", "Bills.csv", "BillPayments.csv")
BC_JOURNAL = (
    "Posting Date",
    "Document Type",
    "Document No.",
    "G/L Account Name",
    "Debit Amount",
    "Credit Amount",
)
BC_BILLS = ("Posting Date", "External Document No.", "Vendor Name", "Amount")
BC_PAYMENTS = ("Posting Date", "Document No.", "Vendor Name", "Amount")
BC_UNAVAILABLE = {
    "no_approver": "the Business Central G/L Entries export has no approver column",
    "rare_poster": "the Business Central G/L Entries export has no user column",
    "period_mismatch": "the Business Central G/L Entries export has no period column",
}


def _xlsx_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float):
        return f"{Decimal(repr(value)):.2f}"
    return str(value)


def _xlsx_rows(path: Path, name: str) -> Iterator[tuple[int, list[str]]]:
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise ValueError(
            f"{name}: reading .xlsx files needs the xlsx extra, "
            "install it with: pip install 'ledgercheck[xlsx]'"
        ) from None
    try:
        book = load_workbook(path, read_only=True, data_only=True)
    except Exception:
        raise ValueError(f"{name}: not a valid .xlsx file") from None
    try:
        sheet = book.worksheets[0]
        for number, row in enumerate(sheet.iter_rows(values_only=True), start=1):
            yield number, [_xlsx_text(c) for c in row]
    finally:
        book.close()


def _csv_rows(path: Path, name: str) -> Iterator[tuple[int, list[str]]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)
        for row in reader:
            yield reader.line_num, row


def _open_table(
    folder: Path, file: str, needed: tuple[str, ...], budget: _Budget
) -> tuple[str, list[tuple[int, dict[str, str]]]] | None:
    """File name and rows as (line number, values by header). None when the file
    is absent. A missing .csv falls back to a .xlsx file with the same name."""
    path = folder / file
    if not path.exists() and not path.is_symlink():
        other = path.with_suffix(".xlsx")
        if other.exists() or other.is_symlink():
            path = other
            file = other.name
    if path.is_symlink():
        raise ValueError(f"{plain(file)}: is a symbolic link, not read")
    if not path.is_file():
        return None
    name = plain(file)
    source = _xlsx_rows if path.suffix == ".xlsx" else _csv_rows
    rows: list[tuple[int, dict[str, str]]] = []
    try:
        budget.add_bytes(name, path.stat().st_size)
        header: list[str] | None = None
        for line, row in source(path, name):
            if line > MAX_ROWS_PER_FILE + HEADER_SEARCH_ROWS:
                raise ValueError(f"{name}: more than {MAX_ROWS_PER_FILE} lines")
            cells = [c.strip() for c in row]
            if header is None:
                if all(n in cells for n in needed):
                    header = cells
                elif line >= HEADER_SEARCH_ROWS:
                    break
                continue
            if not any(cells) or cells[0].lower().startswith("total"):
                continue
            budget.add(name)
            cells += [""] * (len(header) - len(cells))
            for c in cells:
                if len(c) > FIELD_CAP:
                    raise ValueError(
                        f"{name}: line {line}: a value is longer than "
                        f"{FIELD_CAP} characters"
                    )
            rows.append((line, dict(zip(header, cells, strict=False))))
    except UnicodeDecodeError:
        raise ValueError(f"{name}: not valid UTF-8") from None
    except csv.Error as e:
        raise ValueError(f"{name}: not valid CSV, {e}") from None
    except OSError as e:
        raise ValueError(f"{name}: could not read the file ({e.strerror})") from None
    if header is None:
        wanted = ", ".join(needed)
        raise ValueError(
            f"{name}: no header row with the columns {wanted} in the first "
            f"{HEADER_SEARCH_ROWS} lines"
        )
    return name, rows


def _qbo_journal(
    rows: list[tuple[int, dict[str, str]]],
    name: str,
    order: str,
    cols: tuple[str, ...] = QBO_JOURNAL,
) -> tuple[JournalLine, ...]:
    c_date, c_kind, c_num, c_acct, c_debit, c_credit = cols
    lines: list[JournalLine] = []
    key = ("", "", "")
    je_id = ""
    debit_sum = credit_sum = 0
    when = date.min
    kind = number = ""
    for line, row in rows:
        text = row[c_date]
        if text:
            when = _parse_date(text, "", name, line, c_date, order)
            kind = row[c_kind]
            number = row[c_num]
        elif not lines:
            raise _fail(name, line, c_date, "no date on the first line")
        debit = _parse_money(row[c_debit], "flexible", name, line, c_debit, True)
        credit = _parse_money(row[c_credit], "flexible", name, line, c_credit, True)
        new_key = (when.isoformat(), kind, number)
        balanced = debit_sum == credit_sum and debit_sum > 0
        if text and (new_key != key or balanced):
            key = new_key
            debit_sum = credit_sum = 0
            if number:
                je_id = f"{kind} {number}".strip()
            else:
                je_id = f"{kind} {when.isoformat()} (line {line})"
        debit_sum += debit
        credit_sum += credit
        lines.append(
            JournalLine(
                f"L{line}", je_id, when, when.strftime("%Y-%m"),
                row[c_acct], debit, credit, kind, "", "",
            )
        )  # fmt: skip
    return tuple(lines)


def _qbo_bills(
    rows: list[tuple[int, dict[str, str]]],
    name: str,
    order: str,
    cols: tuple[str, ...] = QBO_BILLS,
    absolute: bool = False,
) -> list[tuple[int, str, str, date, int]]:
    c_date, c_num, c_vendor, c_amount = cols
    out = []
    for line, row in rows:
        when = _parse_date(row[c_date], "", name, line, c_date, order)
        money = _parse_money(row[c_amount], "flexible", name, line, c_amount, False)
        if not row[c_vendor]:
            raise _fail(name, line, c_vendor, "no vendor name")
        if absolute:
            money = abs(money)
        out.append((line, row[c_vendor], row[c_num], when, money))
    return out


def _link_payments(
    bills: list[Invoice], payments: list[tuple[int, str, str, date, int]]
) -> tuple[Payment, ...]:
    """Tie each payment to a bill of the same vendor and amount, dated on or
    before it. A payment with no unused bill left reuses the latest match, so a
    second payment of one bill shows as a repeat."""
    used: set[str] = set()
    out = []
    for line, vendor, _, when, money in sorted(payments, key=lambda p: (p[3], p[0])):
        fits = [
            b
            for b in bills
            if b.vendor_id == vendor
            and b.amount_cents == money
            and b.invoice_date <= when
        ]
        fresh = [b for b in fits if b.invoice_id not in used]
        pick = fresh[0] if fresh else (fits[-1] if fits else None)
        if pick is not None:
            used.add(pick.invoice_id)
        out.append(
            Payment(f"PAY-{line}", vendor, pick.invoice_id if pick else "", when, money)
        )
    return tuple(sorted(out, key=lambda p: (p.payment_date, p.payment_id)))


def _read(
    folder: Path,
    order: str,
    label: str,
    files: tuple[str, ...],
    layouts: tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]],
    unavailable: dict[str, str],
    absolute: bool = False,
) -> Ledger:
    budget = _Budget()
    jfile, bfile, pfile = files
    jcols, bcols, pcols = layouts
    jtable = _open_table(folder, jfile, jcols, budget)
    btable = _open_table(folder, bfile, bcols, budget)
    ptable = _open_table(folder, pfile, pcols, budget)
    if jtable is None and btable is None and ptable is None:
        raise ValueError(
            f"no {label} files found in {plain(str(folder))}, "
            f"expected {', '.join(files)}"
        )
    journal = None
    if jtable is not None:
        journal = _qbo_journal(jtable[1], jtable[0], order, jcols)
    bills = None
    if btable is not None:
        raw = _qbo_bills(btable[1], btable[0], order, bcols, absolute)
        bills = [Invoice(f"BILL-{n}", v, num, d, m) for n, v, num, d, m in raw]
    paid = None
    names: set[str] = {b.vendor_id for b in bills or ()}
    if ptable is not None:
        raw_pay = _qbo_bills(ptable[1], ptable[0], order, pcols, absolute)
        paid = _link_payments(bills or [], raw_pay)
        names |= {p.vendor_id for p in paid}
    vendors = (
        None
        if bills is None and paid is None
        else tuple(Vendor(n, n) for n in sorted(names))
    )
    return Ledger(
        journal_lines=journal,
        invoices=None if bills is None else tuple(bills),
        payments=paid,
        vendors=vendors,
        unavailable=dict(unavailable) if journal is not None else {},
    )


def read_qbo(folder: Path, order: str) -> Ledger:
    layouts = (QBO_JOURNAL, QBO_BILLS, QBO_BILLS)
    return _read(folder, order, "QuickBooks", QBO_FILES, layouts, QBO_UNAVAILABLE)


def read_xero(folder: Path, order: str) -> Ledger:
    layouts = (XERO_JOURNAL, XERO_BILLS, XERO_PAYMENTS)
    return _read(folder, order, "Xero", XERO_FILES, layouts, XERO_UNAVAILABLE)


def read_netsuite(folder: Path, order: str) -> Ledger:
    layouts = (NS_JOURNAL, NS_BILLS, NS_BILLS)
    return _read(folder, order, "NetSuite", NS_FILES, layouts, NS_UNAVAILABLE)


def read_intacct(folder: Path, order: str) -> Ledger:
    layouts = (INTACCT_JOURNAL, INTACCT_BILLS, INTACCT_PAYMENTS)
    return _read(
        folder, order, "Sage Intacct", INTACCT_FILES, layouts, INTACCT_UNAVAILABLE
    )


def read_bc(folder: Path, order: str) -> Ledger:
    layouts = (BC_JOURNAL, BC_BILLS, BC_PAYMENTS)
    return _read(
        folder, order, "Business Central", BC_FILES, layouts, BC_UNAVAILABLE, True
    )


PRESETS: dict[str, Callable[[Path, str], Ledger]] = {
    "qbo": read_qbo,
    "xero": read_xero,
    "netsuite": read_netsuite,
    "intacct": read_intacct,
    "bc": read_bc,
}
