"""Read CSV tables into a Ledger. Only the listed columns are read."""

import csv
import re
from collections.abc import Callable
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from .models import (
    ColumnMap,
    Invoice,
    JournalLine,
    Ledger,
    Payment,
    Vendor,
)

MAX_ROWS_PER_FILE = 3_000_000
MAX_TOTAL_ROWS = 5_000_000
MAX_FILE_BYTES = 500_000_000
MAX_TOTAL_BYTES = 1_000_000_000
FIELD_CAP = 128
NAME_CAP = 256

TEXT = "text"
DATE = "date"
MONEY = "money"
MONEY_OR_BLANK = "money_or_blank"

SPECS: dict[str, tuple[tuple[str, str], ...]] = {
    "journal_lines": (
        ("line_id", TEXT),
        ("je_id", TEXT),
        ("posting_date", DATE),
        ("period", TEXT),
        ("account_id", TEXT),
        ("debit_cents", MONEY_OR_BLANK),
        ("credit_cents", MONEY_OR_BLANK),
        ("source_type", TEXT),
        ("created_by", TEXT),
        ("approved_by", TEXT),
    ),
    "ap_invoices": (
        ("invoice_id", TEXT),
        ("vendor_id", TEXT),
        ("invoice_number", TEXT),
        ("invoice_date", DATE),
        ("amount_cents", MONEY),
    ),
    "ap_payments": (
        ("payment_id", TEXT),
        ("vendor_id", TEXT),
        ("invoice_id", TEXT),
        ("payment_date", DATE),
        ("amount_cents", MONEY),
    ),
    "vendors": (
        ("vendor_id", TEXT),
        ("vendor_name", TEXT),
    ),
}

INT_RE = re.compile(r"-?[0-9]{1,18}")
DOLLAR_RE = re.compile(r"-?[0-9]{1,16}(\.[0-9]{1,2})?")
ISO_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
NUMERIC_DATE_RE = re.compile(r"([0-9]{1,2})([/.-])([0-9]{1,2})\2([0-9]{4})")
FLEX_RE = re.compile(r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,16})(?:\.[0-9]{1,2})?")


def plain(text: str) -> str:
    """Printable ASCII only, so file names cannot move the cursor or hide text."""
    keep = (
        c if 32 <= ord(c) < 127 else c.encode("unicode_escape").decode() for c in text
    )
    return "".join(keep)


class _Budget:
    def __init__(self) -> None:
        self.total = 0
        self.bytes = 0

    def add_bytes(self, name: str, size: int) -> None:
        if size > MAX_FILE_BYTES:
            raise ValueError(f"{name}: file is larger than {MAX_FILE_BYTES} bytes")
        self.bytes += size
        if self.bytes > MAX_TOTAL_BYTES:
            raise ValueError(f"{name}: folder has more than {MAX_TOTAL_BYTES} bytes")

    def add(self, name: str) -> None:
        self.total += 1
        if self.total > MAX_TOTAL_ROWS:
            raise ValueError(f"{name}: folder has more than {MAX_TOTAL_ROWS} rows")


def _show(value: str) -> str:
    return ascii(value[:40])


def _fail(name: str, line: int, column: str, message: str) -> ValueError:
    return ValueError(f"{name}: line {line}: column {column}: {message}")


def _parse_numeric_date(value: str, order: str) -> date:
    value = value.strip()
    if ISO_RE.fullmatch(value):
        return date.fromisoformat(value)
    found = NUMERIC_DATE_RE.fullmatch(value)
    if not found:
        raise ValueError(value)
    first, _, second, year = found.groups()
    if order == "day_first":
        return date(int(year), int(second), int(first))
    return date(int(year), int(first), int(second))


def _parse_date(
    value: str, fmt: str, name: str, line: int, column: str, order: str = ""
) -> date:
    try:
        if order:
            return _parse_numeric_date(value, order)
        if fmt == "%Y-%m-%d":
            if not ISO_RE.fullmatch(value):
                raise ValueError(value)
            return date.fromisoformat(value)
        if len(value) > 40:
            raise ValueError(value)
        return datetime.strptime(value, fmt).date()
    except ValueError:
        form = {"us": "month/day/year", "day_first": "day/month/year"}.get(order, fmt)
        raise _fail(
            name, line, column, f"not a date in the form {form}: {_show(value)}"
        ) from None


def _parse_flexible(value: str) -> int | None:
    text = value.strip()
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative = True
        text = text[1:-1].strip()
    if text.startswith("-"):
        if negative:
            return None
        negative = True
        text = text[1:].strip()
    if text.endswith("-"):
        if negative:
            return None
        negative = True
        text = text[:-1].strip()
    upper = text.upper()
    if upper.startswith("USD"):
        text = text[3:].strip()
    elif text.startswith("$"):
        text = text[1:].strip()
    if not FLEX_RE.fullmatch(text):
        return None
    whole, _, cents = text.replace(",", "").partition(".")
    total = int(whole) * 100 + int(cents.ljust(2, "0") or "0")
    return -total if negative else total


def _parse_money(
    value: str, amounts: str, name: str, line: int, column: str, blank_ok: bool
) -> int:
    if blank_ok and (value == "" or (amounts == "flexible" and not value.strip())):
        return 0
    if amounts == "flexible":
        parsed = _parse_flexible(value)
        if parsed is None:
            raise _fail(name, line, column, f"not an amount: {_show(value)}")
        return parsed
    if amounts == "dollars":
        if not DOLLAR_RE.fullmatch(value):
            raise _fail(name, line, column, f"not an amount in dollars: {_show(value)}")
        return int(Decimal(value) * 100)
    if not INT_RE.fullmatch(value):
        raise _fail(name, line, column, f"not an integer in cents: {_show(value)}")
    return int(value)


def _convert(
    kind: str, value: str, cmap: ColumnMap, name: str, line: int, column: str
) -> Any:
    if kind == TEXT:
        return value
    if kind == DATE:
        return _parse_date(value, cmap.date_format, name, line, column, cmap.date_order)
    return _parse_money(value, cmap.amounts, name, line, column, kind == MONEY_OR_BLANK)


def _header_positions(
    name: str, header: list[str], table: str, cmap: ColumnMap
) -> list[int]:
    names = cmap.columns.get(table, {})
    positions: list[int] = []
    for field, _ in SPECS[table]:
        wanted = names.get(field, field)
        if header.count(wanted) > 1:
            raise ValueError(f"{name}: column {ascii(wanted)} appears twice")
        if wanted not in header:
            raise ValueError(f"{name}: missing required column {ascii(wanted)}")
        positions.append(header.index(wanted))
    return positions


def _read_rows(
    path: Path, table: str, cmap: ColumnMap, budget: _Budget
) -> list[list[Any]]:
    name = plain(path.name)
    spec = SPECS[table]
    rows: list[list[Any]] = []
    try:
        budget.add_bytes(name, path.stat().st_size)
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f, strict=True)
            header = next(reader, None)
            if header is None:
                raise ValueError(f"{name}: file is empty")
            positions = _header_positions(name, header, table, cmap)
            for row in reader:
                line = reader.line_num
                if line > MAX_ROWS_PER_FILE + 1:
                    raise ValueError(f"{name}: more than {MAX_ROWS_PER_FILE} lines")
                if not row:
                    continue
                budget.add(name)
                if len(row) != len(header):
                    raise ValueError(
                        f"{name}: line {line}: has {len(row)} fields, "
                        f"expected {len(header)}"
                    )
                values = []
                for (field, kind), pos in zip(spec, positions, strict=True):
                    column = cmap.columns.get(table, {}).get(field, field)
                    cap = NAME_CAP if field == "vendor_name" else FIELD_CAP
                    if len(row[pos]) > cap:
                        raise _fail(name, line, column, f"longer than {cap} characters")
                    values.append(_convert(kind, row[pos], cmap, name, line, column))
                rows.append(values)
    except UnicodeDecodeError:
        raise ValueError(f"{name}: not valid UTF-8") from None
    except csv.Error as e:
        raise ValueError(f"{name}: not valid CSV, {e}") from None
    except OSError as e:
        raise ValueError(f"{name}: could not read the file ({e.strerror})") from None
    return rows


def _load(
    folder: Path,
    table: str,
    cmap: ColumnMap,
    budget: _Budget,
    build: Callable[..., Any],
) -> tuple[Any, ...] | None:
    path = folder / cmap.files.get(table, f"{table}.csv")
    if path.parent != folder:
        raise ValueError(f"{table}: file name must not contain a folder")
    if path.is_symlink():
        raise ValueError(f"{plain(path.name)}: is a symbolic link, not read")
    if not path.is_file():
        return None
    return tuple(build(*row) for row in _read_rows(path, table, cmap, budget))


def read_folder(path: Path, column_map: ColumnMap | None = None) -> Ledger:
    """Read the four tables. A table with no file is left as None."""
    if not path.is_dir():
        raise ValueError(f"folder not found: {plain(str(path))}")
    cmap = column_map or ColumnMap()
    budget = _Budget()
    ledger = Ledger(
        journal_lines=_load(path, "journal_lines", cmap, budget, JournalLine),
        invoices=_load(path, "ap_invoices", cmap, budget, Invoice),
        payments=_load(path, "ap_payments", cmap, budget, Payment),
        vendors=_load(path, "vendors", cmap, budget, Vendor),
    )
    if all(t is None for t in (ledger.journal_lines, ledger.invoices, ledger.payments)):
        raise ValueError(f"no table files found in {plain(str(path))}")
    return ledger
