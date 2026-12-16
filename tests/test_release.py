"""Version 0.2.0: version and run date in reports, --version, data handling."""

import re
import tomllib
from pathlib import Path

import pytest

import ledgercheck
from ledgercheck import report
from ledgercheck.cli import main
from test_report_html import result

ROOT = Path(__file__).parent.parent


def test_version_is_the_same_everywhere() -> None:
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    assert meta["project"]["version"] == ledgercheck.__version__ == "0.2.0"
    assert "0.2.0" in (ROOT / "CHANGELOG.md").read_text("utf-8")
    assert "version 0.2.0" in (ROOT / "README.md").read_text("utf-8")


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        main(["--version"])
    assert stop.value.code == 0
    assert capsys.readouterr().out.strip() == "ledgercheck 0.2.0"


def test_footer_has_version_and_run_date() -> None:
    mark = "ledgercheck 0.2.0, run 2026-12-16"
    text = report.page(result([]), "2026-12-16")
    assert f"<footer>{mark}." in text
    assert f'content:"{mark}.' in text
    assert "@@STAMP@@" not in text
    assert mark in report.markdown(result([]), "2026-12-16")


def test_run_date_follows_source_date_epoch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1797379200")
    assert report.run_date() == "2026-12-16"
    monkeypatch.delenv("SOURCE_DATE_EPOCH")
    assert re.fullmatch(r"\d{4}-\d\d-\d\d", report.run_date())


def test_data_handling_note_exists() -> None:
    text = (ROOT / "DATA-HANDLING.md").read_text("utf-8")
    for needle in ("items_to_check.csv", "analysis.html", "no network", "Pyodide"):
        assert needle in text
    assert "DATA-HANDLING.md" in (ROOT / "README.md").read_text("utf-8")
