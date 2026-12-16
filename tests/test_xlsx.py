import csv
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

from ledgercheck import cli
from ledgercheck.presets import (
    read_bc,
    read_intacct,
    read_netsuite,
    read_qbo,
    read_xero,
)

openpyxl = pytest.importorskip("openpyxl")

EXPORTS = Path(__file__).parent / "fixtures" / "exports"
CASES = [
    ("qbo", read_qbo, "us"),
    ("xero", read_xero, "day_first"),
    ("netsuite", read_netsuite, "us"),
    ("intacct", read_intacct, "us"),
    ("bc", read_bc, "us"),
]
QBO_HEAD = ["Date", "Transaction Type", "Num", "Account", "Debit", "Credit"]


def to_xlsx(source: Path, target: Path) -> None:
    target.mkdir(exist_ok=True)
    for file in source.glob("*.csv"):
        book = openpyxl.Workbook()
        sheet = book.active
        with file.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.reader(f):
                sheet.append(row)
        book.save(target / file.with_suffix(".xlsx").name)


def write_journal(folder: Path, rows: list[list[object]]) -> None:
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["Journal", "", "", "", "", ""])
    sheet.append(QBO_HEAD)
    for row in rows:
        sheet.append(row)
    book.save(folder / "Journal.xlsx")


@pytest.mark.parametrize(("system", "reader", "order"), CASES)
def test_xlsx_matches_csv(tmp_path: Path, system: str, reader, order: str) -> None:  # type: ignore[no-untyped-def]
    to_xlsx(EXPORTS / system, tmp_path)
    assert not list(tmp_path.glob("*.csv"))
    assert reader(tmp_path, order) == reader(EXPORTS / system, order)


def test_xlsx_typed_cells(tmp_path: Path) -> None:
    write_journal(
        tmp_path,
        [
            [datetime(2025, 3, 4), "Journal Entry", "7", "Cash", 1234.5, None],
            [None, "", "", "Sales", None, 1234.5],
            [date(2025, 3, 5), "Journal Entry", "8", "Cash", 10, 0.1 + 0.2],
            ["", "", "", "Sales", "", 10],
        ],
    )
    ledger = read_qbo(tmp_path, "us")
    assert ledger.journal_lines is not None
    got = [
        (x.posting_date.isoformat(), x.debit_cents, x.credit_cents)
        for x in ledger.journal_lines
    ]
    assert got == [
        ("2025-03-04", 123450, 0),
        ("2025-03-04", 0, 123450),
        ("2025-03-05", 1000, 30),
        ("2025-03-05", 0, 1000),
    ]
    assert ledger.journal_lines[0].je_id == "Journal Entry 7"


def test_xlsx_error_names_file_row_column_value(tmp_path: Path) -> None:
    write_journal(tmp_path, [["3/4/2025", "Journal Entry", "7", "Cash", "4x0", None]])
    with pytest.raises(
        ValueError, match=r"Journal.xlsx: line 3: column Debit: not an amount.*'4x0'"
    ):
        read_qbo(tmp_path, "us")


def test_csv_wins_when_both_exist(tmp_path: Path) -> None:
    write_journal(tmp_path, [["bad date", "Journal Entry", "7", "Cash", 5, None]])
    (tmp_path / "Journal.csv").write_text(",".join(QBO_HEAD) + "\n", "utf-8")
    ledger = read_qbo(tmp_path, "us")
    assert ledger.journal_lines == ()


def test_xlsx_needs_extra(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_journal(tmp_path, [])
    monkeypatch.setitem(sys.modules, "openpyxl", None)
    with pytest.raises(ValueError, match=r"Journal.xlsx: .*ledgercheck\[xlsx\]"):
        read_qbo(tmp_path, "us")


def test_xlsx_not_a_workbook(tmp_path: Path) -> None:
    (tmp_path / "Journal.xlsx").write_text("Date,Num\n", "utf-8")
    with pytest.raises(ValueError, match="Journal.xlsx: not a valid .xlsx file"):
        read_qbo(tmp_path, "us")


def test_xlsx_symlink_not_read(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    write_journal(real, [])
    folder = tmp_path / "folder"
    folder.mkdir()
    (folder / "Journal.xlsx").symlink_to(real / "Journal.xlsx")
    with pytest.raises(ValueError, match="Journal.xlsx: is a symbolic link"):
        read_qbo(folder, "us")


def test_cli_run_reads_xlsx_folder(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    data = tmp_path / "data"
    to_xlsx(EXPORTS / "qbo", data)
    out = tmp_path / "out"
    assert cli.main(["run", str(data), "--from", "qbo", "--out", str(out)]) == 0
    assert "items to check" in capsys.readouterr().out
    assert "duplicate_exact" in (out / "items_to_check.csv").read_text("utf-8")
