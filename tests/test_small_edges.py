import json
from datetime import date
from pathlib import Path

import pytest

from ledgercheck import config, dates, io, measured, report
from ledgercheck.config import load_column_map, load_settings
from ledgercheck.models import JournalLine, Settings
from ledgercheck.rules import journal_flags


def write(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "s.json"
    path.write_text(json.dumps(data))
    return path


def test_us_holidays_false_is_read(tmp_path: Path) -> None:
    s = load_settings(write(tmp_path, {"us_holidays": False}))
    assert s.us_holidays is False


def test_us_holidays_false_flags_only_listed_dates(tmp_path: Path) -> None:
    data = {"us_holidays": False, "extra_holidays": ["2025-03-03"]}
    s = load_settings(write(tmp_path, data))
    rest = ("1000", 100, 0, "manual", "u", "a")
    lines = (
        JournalLine("L1", "JE1", date(2025, 12, 25), "2025-12", *rest),
        JournalLine("L2", "JE2", date(2025, 3, 3), "2025-03", *rest),
    )
    flags = [f for f in journal_flags(lines, s) if f.rule == "holiday_posting"]
    assert [f.unit_id for f in flags] == ["JE2"]


def test_settings_file_too_large(tmp_path: Path) -> None:
    path = tmp_path / "s.json"
    path.write_text(" " * (config.MAX_JSON_BYTES + 1) + "{}")
    with pytest.raises(ValueError, match="file is too large"):
        load_settings(path)


def test_column_map_files_must_be_an_object(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="files must be an object"):
        load_column_map(write(tmp_path, {"files": ["a.csv"]}))


def test_last_weekday_in_december() -> None:
    assert dates._last_weekday(2026, 12, 4) == date(2026, 12, 25)


def test_holidays_in_year_one() -> None:
    assert dates.holidays(1)[date(1, 1, 1)] == "New Year's Day"


def test_long_date_in_other_format() -> None:
    with pytest.raises(ValueError, match="not a date"):
        io._parse_date("1" * 41, "%d/%m/%Y", "f.csv", 2, "posting_date")


def test_interval_without_bounds() -> None:
    assert measured.with_interval(0.5, None) == "0.5000"
    assert measured.with_interval(None, [0.1, 0.2]) == "n/a"


class Broken:
    def joinpath(self, name: str) -> "Broken":
        return self

    def read_text(self, encoding: str) -> str:
        raise OSError("gone")


def test_missing_measured_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(measured.resources, "files", lambda name: Broken())
    assert measured.load_measured() is None


def test_report_without_measured_rates(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(report, "load_measured", lambda: None)
    text = "\n".join(report._measured_markdown())
    page = "\n".join(report._measured_html())
    assert "No measured rates are shipped with this copy." in text
    assert "No measured rates are shipped with this copy." in page


def test_default_settings_use_us_holidays() -> None:
    assert Settings().us_holidays is True
