"""Presets: read one accounting system's own CSV exports into a Ledger."""

import csv
from collections.abc import Callable
from datetime import date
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


def _open_table(
    folder: Path, file: str, needed: tuple[str, ...], budget: _Budget
) -> list[tuple[int, dict[str, str]]] | None:
    """Rows as (line number, values by header). None when the file is absent."""
    path = folder / file
    if path.is_symlink():
        raise ValueError(f"{plain(file)}: is a symbolic link, not read")
    if not path.is_file():
        return None
    name = plain(file)
    rows: list[tuple[int, dict[str, str]]] = []
    try:
        budget.add_bytes(name, path.stat().st_size)
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f, strict=True)
            header: list[str] | None = None
            for row in reader:
                line = reader.line_num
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
    return rows


def _qbo_journal(
    rows: list[tuple[int, dict[str, str]]], name: str, order: str
) -> tuple[JournalLine, ...]:
    lines: list[JournalLine] = []
    key = ("", "", "")
    je_id = ""
    debit_sum = credit_sum = 0
    when = date.min
    kind = number = ""
    for line, row in rows:
        text = row["Date"]
        if text:
            when = _parse_date(text, "", name, line, "Date", order)
            kind = row["Transaction Type"]
            number = row["Num"]
        elif not lines:
            raise _fail(name, line, "Date", "no date on the first line")
        debit = _parse_money(row["Debit"], "flexible", name, line, "Debit", True)
        credit = _parse_money(row["Credit"], "flexible", name, line, "Credit", True)
        new_key = (when.isoformat(), kind, number)
        balanced = debit_sum == credit_sum and debit_sum > 0
        if text and (new_key != key or balanced):
            key = new_key
            debit_sum = credit_sum = 0
            if number:
                je_id = f"{kind} {number}"
            else:
                je_id = f"{kind} {when.isoformat()} (line {line})"
        debit_sum += debit
        credit_sum += credit
        lines.append(
            JournalLine(
                f"L{line}", je_id, when, when.strftime("%Y-%m"),
                row["Account"], debit, credit, kind, "", "",
            )
        )  # fmt: skip
    return tuple(lines)


def _qbo_bills(
    rows: list[tuple[int, dict[str, str]]], name: str, order: str
) -> list[tuple[int, str, str, date, int]]:
    out = []
    for line, row in rows:
        when = _parse_date(row["Date"], "", name, line, "Date", order)
        money = _parse_money(row["Amount"], "flexible", name, line, "Amount", False)
        if not row["Vendor"]:
            raise _fail(name, line, "Vendor", "no vendor name")
        out.append((line, row["Vendor"], row["Num"], when, money))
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


def read_qbo(folder: Path, order: str) -> Ledger:
    budget = _Budget()
    jfile, bfile, pfile = QBO_FILES
    jrows = _open_table(folder, jfile, QBO_JOURNAL, budget)
    brows = _open_table(folder, bfile, QBO_BILLS, budget)
    prows = _open_table(folder, pfile, QBO_BILLS, budget)
    if jrows is None and brows is None and prows is None:
        raise ValueError(
            f"no QuickBooks files found in {plain(str(folder))}, "
            f"expected {', '.join(QBO_FILES)}"
        )
    journal = None if jrows is None else _qbo_journal(jrows, jfile, order)
    bills = None
    if brows is not None:
        raw = _qbo_bills(brows, bfile, order)
        bills = [Invoice(f"BILL-{n}", v, num, d, m) for n, v, num, d, m in raw]
    paid = None
    names: set[str] = {b.vendor_id for b in bills or ()}
    if prows is not None:
        raw_pay = _qbo_bills(prows, pfile, order)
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
        unavailable=dict(QBO_UNAVAILABLE) if journal is not None else {},
    )


PRESETS: dict[str, Callable[[Path, str], Ledger]] = {"qbo": read_qbo}
