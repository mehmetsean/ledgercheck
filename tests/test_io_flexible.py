import json
from datetime import date
from pathlib import Path

import pytest

from helpers import JOURNAL_HEADER, journal_row, write_csv
from ledgercheck import io
from ledgercheck.config import load_column_map
from ledgercheck.models import ColumnMap

FLEX = ColumnMap(amounts="flexible", date_order="us")


def read_debit(tmp_path: Path, value: str, cmap: ColumnMap = FLEX) -> int:
    write_csv(
        tmp_path / "journal_lines.csv", JOURNAL_HEADER, [journal_row(debit=value)]
    )
    ledger = io.read_folder(tmp_path, cmap)
    assert ledger.journal_lines is not None
    return ledger.journal_lines[0].debit_cents


@pytest.mark.parametrize(
    ("text", "cents"),
    [
        ("1,234.50", 123450),
        ("$1,234.50", 123450),
        ("USD 1,234.50", 123450),
        ("usd1234", 123400),
        ("(1,234.50)", -123450),
        ("($1,234.50)", -123450),
        ("1,234.50-", -123450),
        ("-$5", -500),
        ("12.5", 1250),
        ("0.05", 5),
        (" 7.00 ", 700),
        ("", 0),
        ("  ", 0),
    ],
)
def test_flexible_amounts(tmp_path: Path, text: str, cents: int) -> None:
    assert read_debit(tmp_path, text) == cents


@pytest.mark.parametrize(
    "text", ["1,23.00", "12.345", "--5", "(5)-", "(-5)", "1.2.3", "abc", "$", "12,34"]
)
def test_flexible_amounts_reject_bad_text(tmp_path: Path, text: str) -> None:
    write_csv(tmp_path / "journal_lines.csv", JOURNAL_HEADER, [journal_row(debit=text)])
    with pytest.raises(ValueError, match="line 2: column debit_cents: not an amount"):
        io.read_folder(tmp_path, FLEX)


def test_strict_cents_still_refuses_flexible_text(tmp_path: Path) -> None:
    write_csv(
        tmp_path / "journal_lines.csv", JOURNAL_HEADER, [journal_row(debit="$5.00")]
    )
    with pytest.raises(ValueError, match="not an integer in cents"):
        io.read_folder(tmp_path)


def read_day(tmp_path: Path, text: str, order: str) -> date:
    write_csv(tmp_path / "journal_lines.csv", JOURNAL_HEADER, [journal_row(day=text)])
    ledger = io.read_folder(tmp_path, ColumnMap(date_order=order))
    assert ledger.journal_lines is not None
    return ledger.journal_lines[0].posting_date


def test_us_and_day_first_dates(tmp_path: Path) -> None:
    assert read_day(tmp_path, "3/5/2025", "us") == date(2025, 3, 5)
    assert read_day(tmp_path, "3/5/2025", "day_first") == date(2025, 5, 3)
    assert read_day(tmp_path, "13.01.2025", "day_first") == date(2025, 1, 13)
    assert read_day(tmp_path, "2025-03-05", "us") == date(2025, 3, 5)
    assert read_day(tmp_path, " 12-31-2025 ", "us") == date(2025, 12, 31)


@pytest.mark.parametrize(
    ("text", "order", "form"),
    [
        ("13/01/2025", "us", "month/day/year"),
        ("31/02/2025", "day_first", "day/month/year"),
        ("3/5/25", "us", "month/day/year"),
        ("3/5-2025", "us", "month/day/year"),
        ("March 5", "day_first", "day/month/year"),
    ],
)
def test_bad_numeric_dates_name_the_value(
    tmp_path: Path, text: str, order: str, form: str
) -> None:
    write_csv(tmp_path / "journal_lines.csv", JOURNAL_HEADER, [journal_row(day=text)])
    with pytest.raises(ValueError) as e:
        io.read_folder(tmp_path, ColumnMap(date_order=order))
    message = str(e.value)
    assert "journal_lines.csv: line 2: column posting_date" in message
    assert form in message
    assert ascii(text) in message


def test_column_map_file_keys(tmp_path: Path) -> None:
    path = tmp_path / "map.json"
    path.write_text(json.dumps({"amounts": "flexible", "date_order": "day_first"}))
    cmap = load_column_map(path)
    assert cmap.amounts == "flexible"
    assert cmap.date_order == "day_first"


@pytest.mark.parametrize("data", [{"amounts": "euros"}, {"date_order": "month_first"}])
def test_column_map_file_bad_keys(tmp_path: Path, data: dict[str, str]) -> None:
    path = tmp_path / "map.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="map.json"):
        load_column_map(path)
