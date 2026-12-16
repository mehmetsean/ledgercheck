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

QBO = Path(__file__).parent / "fixtures" / "exports" / "qbo"


def copy_qbo(tmp_path: Path) -> Path:
    for f in QBO.glob("*.csv"):
        (tmp_path / f.name).write_text(f.read_text("utf-8"), "utf-8")
    return tmp_path


def test_qbo_journal_entries() -> None:
    ledger = read_qbo(QBO, "us")
    lines = ledger.journal_lines
    assert lines is not None
    assert [x.je_id for x in lines[:2]] == ["Journal Entry 1"] * 2
    assert lines[0].debit_cents == 200000
    assert lines[1].credit_cents == 200000
    assert lines[4].posting_date.isoformat() == "2025-03-08"
    assert len({x.je_id for x in lines}) == 4
    assert lines[-1].je_id == "Bill 2025-03-12 (line 12)"
    assert "no_approver" in ledger.unavailable


def test_qbo_payments_link_to_bills() -> None:
    ledger = read_qbo(QBO, "us")
    assert ledger.invoices is not None
    assert ledger.payments is not None
    assert ledger.vendors is not None
    ids = [p.invoice_id for p in ledger.payments]
    assert ids[0] == "BILL-5"
    assert ids[-1] == ids[-2] == "BILL-7"
    assert [v.vendor_id for v in ledger.vendors] == ["Acme Supply", "Bright Print"]


def test_qbo_run_flags_repeat_payment(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    out = tmp_path / "out"
    code = cli.main(["run", str(QBO), "--from", "qbo", "--out", str(out)])
    assert code == 0
    assert "items to check" in capsys.readouterr().out
    csv_text = (out / "items_to_check.csv").read_text("utf-8")
    assert "duplicate_exact" in csv_text
    assert "weekend_posting" in csv_text
    assert "no_approver" not in csv_text
    assert "SKIP" in (out / "analysis.md").read_text("utf-8")


def test_qbo_day_first(tmp_path: Path) -> None:
    folder = copy_qbo(tmp_path)
    (folder / "Bills.csv").unlink()
    (folder / "BillPayments.csv").unlink()
    path = folder / "Journal.csv"
    text = path.read_text("utf-8")
    for old, new in [("01/15", "15/01"), ("02/15", "15/02"), ("03/08", "08/03")]:
        text = text.replace(old, new)
    path.write_text(text.replace("03/12", "12/03"), "utf-8")
    ledger = read_qbo(folder, "day_first")
    assert ledger.journal_lines is not None
    assert ledger.journal_lines[0].posting_date.isoformat() == "2025-01-15"
    assert ledger.journal_lines[2].posting_date.isoformat() == "2025-02-15"


def test_qbo_bad_date_names_file_row_column_value(tmp_path: Path) -> None:
    folder = copy_qbo(tmp_path)
    path = folder / "Bills.csv"
    path.write_text(path.read_text("utf-8").replace("01/25/2025", "soon"), "utf-8")
    with pytest.raises(ValueError, match=r"Bills.csv: line 6: column Date: .*'soon'"):
        read_qbo(folder, "us")


def test_qbo_bad_amount(tmp_path: Path) -> None:
    folder = copy_qbo(tmp_path)
    path = folder / "Journal.csv"
    path.write_text(path.read_text("utf-8").replace("450.00,", "4x0,", 1), "utf-8")
    with pytest.raises(
        ValueError, match=r"Journal.csv: line 12: column Debit: not an amount"
    ):
        read_qbo(folder, "us")


def test_qbo_missing_header(tmp_path: Path) -> None:
    (tmp_path / "Bills.csv").write_text("Date,Num\n1/1/2025,1\n", "utf-8")
    with pytest.raises(ValueError, match="Bills.csv: no header row with the columns"):
        read_qbo(tmp_path, "us")


def test_qbo_no_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no QuickBooks files found"):
        read_qbo(tmp_path, "us")


def test_first_line_without_date(tmp_path: Path) -> None:
    head = "Date,Transaction Type,Num,Account,Debit,Credit\n"
    (tmp_path / "Journal.csv").write_text(head + ",Journal Entry,1,Cash,5,\n", "utf-8")
    with pytest.raises(ValueError, match="line 2: column Date: no date"):
        read_qbo(tmp_path, "us")


def test_missing_vendor_and_payments_only(tmp_path: Path) -> None:
    head = "Date,Num,Vendor,Amount\n"
    (tmp_path / "BillPayments.csv").write_text(head + "1/2/2025,1,,5\n", "utf-8")
    with pytest.raises(ValueError, match="column Vendor: no vendor name"):
        read_qbo(tmp_path, "us")
    (tmp_path / "BillPayments.csv").write_text(head + "1/2/2025,1,Acme,5\n", "utf-8")
    ledger = read_qbo(tmp_path, "us")
    assert ledger.invoices is None
    assert ledger.payments is not None
    assert ledger.payments[0].invoice_id == ""


def test_cli_flag_rules(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    out = tmp_path / "o"
    assert cli.main(["run", str(QBO), "--out", str(out), "--date-order", "us"]) == 2
    assert "--date-order needs --from" in capsys.readouterr().err
    args = ["run", str(QBO), "--out", str(out), "--from", "qbo"]
    assert cli.main([*args, "--column-map", "x.json"]) == 2
    assert "cannot be combined" in capsys.readouterr().err
    assert (
        cli.main(["run", str(tmp_path / "none"), "--out", str(out), "--from", "qbo"])
        == 2
    )
    assert "folder not found" in capsys.readouterr().err


XERO = Path(__file__).parent / "fixtures" / "exports" / "xero"


def test_xero_reads_day_first_tables() -> None:
    ledger = read_xero(XERO, "day_first")
    assert ledger.journal_lines is not None
    assert ledger.payments is not None
    assert [x.je_id for x in ledger.journal_lines[:2]] == ["Manual Journal MJ-1"] * 2
    assert ledger.journal_lines[0].debit_cents == 200000
    assert ledger.journal_lines[4].posting_date.isoformat() == "2025-03-08"
    assert len({x.je_id for x in ledger.journal_lines}) == 3
    ids = [p.invoice_id for p in ledger.payments]
    assert ids[0] == "BILL-5"
    assert ids[-1] == ids[-2] == "BILL-7"
    assert "no_approver" in ledger.unavailable


def test_xero_run_flags_repeat_payment(tmp_path: Path) -> None:
    out = tmp_path / "out"
    args = ["run", str(XERO), "--from", "xero", "--date-order", "day_first"]
    assert cli.main([*args, "--out", str(out)]) == 0
    csv_text = (out / "items_to_check.csv").read_text("utf-8")
    assert "duplicate_exact" in csv_text
    assert "weekend_posting" in csv_text


def test_xero_us_order_names_file_row_column_value() -> None:
    with pytest.raises(ValueError, match=r"AccountTransactions.csv.*Date.*15/01/2025"):
        read_xero(XERO, "us")


def test_xero_missing_header(tmp_path: Path) -> None:
    (tmp_path / "Payments.csv").write_text("Date,Amount\n01/02/2025,5\n", "utf-8")
    with pytest.raises(ValueError, match="Payments.csv: no header row"):
        read_xero(tmp_path, "us")


def test_xero_no_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no Xero files found"):
        read_xero(tmp_path, "us")


NS = Path(__file__).parent / "fixtures" / "exports" / "netsuite"


def test_netsuite_reads_tables() -> None:
    ledger = read_netsuite(NS, "us")
    assert ledger.journal_lines is not None
    assert ledger.payments is not None
    assert [x.je_id for x in ledger.journal_lines[:2]] == ["Journal JE-1"] * 2
    assert ledger.journal_lines[4].posting_date.isoformat() == "2025-03-08"
    ids = [p.invoice_id for p in ledger.payments]
    assert ids[-1] == ids[-2] == "BILL-4"
    assert "no_approver" in ledger.unavailable


def test_netsuite_run_flags_repeat_payment(tmp_path: Path) -> None:
    out = tmp_path / "out"
    assert cli.main(["run", str(NS), "--from", "netsuite", "--out", str(out)]) == 0
    csv_text = (out / "items_to_check.csv").read_text("utf-8")
    assert "duplicate_exact" in csv_text
    assert "weekend_posting" in csv_text


def test_netsuite_bad_amount_and_no_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no NetSuite files found"):
        read_netsuite(tmp_path, "us")
    head = "Date,Document Number,Name,Amount\n"
    (tmp_path / "Bills.csv").write_text(head + "1/2/2025,B1,Acme,5x\n", "utf-8")
    with pytest.raises(ValueError, match=r"Bills.csv: line 2: column Amount"):
        read_netsuite(tmp_path, "us")


IA = Path(__file__).parent / "fixtures" / "exports" / "intacct"


def test_intacct_reads_tables() -> None:
    ledger = read_intacct(IA, "us")
    assert ledger.journal_lines is not None
    assert ledger.payments is not None
    assert [x.je_id for x in ledger.journal_lines[:2]] == ["GJ JE-1"] * 2
    assert ledger.journal_lines[4].posting_date.isoformat() == "2025-03-08"
    ids = [p.invoice_id for p in ledger.payments]
    assert ids[-1] == ids[-2] == "BILL-4"
    assert "no_approver" in ledger.unavailable


def test_intacct_run_flags_repeat_payment(tmp_path: Path) -> None:
    out = tmp_path / "out"
    assert cli.main(["run", str(IA), "--from", "intacct", "--out", str(out)]) == 0
    csv_text = (out / "items_to_check.csv").read_text("utf-8")
    assert "duplicate_exact" in csv_text
    assert "weekend_posting" in csv_text


def test_intacct_bad_amount_and_no_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no Sage Intacct files found"):
        read_intacct(tmp_path, "us")
    head = "Date,Bill number,Vendor name,Amount\n"
    (tmp_path / "Bills.csv").write_text(head + "01/02/2025,B1,Acme,5x\n", "utf-8")
    with pytest.raises(ValueError, match=r"Bills.csv: line 2: column Amount"):
        read_intacct(tmp_path, "us")


BC = Path(__file__).parent / "fixtures" / "exports" / "bc"


def test_bc_reads_tables() -> None:
    ledger = read_bc(BC, "us")
    assert ledger.journal_lines is not None
    assert ledger.invoices is not None
    assert ledger.payments is not None
    assert [x.je_id for x in ledger.journal_lines[:2]] == ["GJ-1"] * 2
    assert ledger.invoices[0].amount_cents == 150000
    ids = [p.invoice_id for p in ledger.payments]
    assert ids[-1] == ids[-2] == "BILL-4"
    assert "no_approver" in ledger.unavailable


def test_bc_run_flags_repeat_payment(tmp_path: Path) -> None:
    out = tmp_path / "out"
    assert cli.main(["run", str(BC), "--from", "bc", "--out", str(out)]) == 0
    csv_text = (out / "items_to_check.csv").read_text("utf-8")
    assert "duplicate_exact" in csv_text
    assert "weekend_posting" in csv_text


def test_bc_bad_amount_and_no_files(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no Business Central files found"):
        read_bc(tmp_path, "us")
    head = "Posting Date,External Document No.,Vendor Name,Amount\n"
    (tmp_path / "Bills.csv").write_text(head + "01/02/2025,B1,Acme,5x\n", "utf-8")
    with pytest.raises(ValueError, match=r"Bills.csv: line 2: column Amount"):
        read_bc(tmp_path, "us")
