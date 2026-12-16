import json
from dataclasses import replace
from pathlib import Path

import pytest
from synthbiz.generate import Params, generate
from synthbiz.io import write_dataset

from helpers import ledger, line
from ledgercheck.cli import main
from ledgercheck.config import load_settings
from ledgercheck.models import PROFILES, Settings
from ledgercheck.rules import run_rules


@pytest.fixture(scope="module")
def synthetic_folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("profile")
    write_dataset(generate(Params(seed=42, size="small", months=12)), folder)
    return folder


def write(path: Path, data: dict[str, object]) -> Path:
    path.write_text(json.dumps(data), "utf-8")
    return path


def test_research_profile_is_the_plain_default() -> None:
    assert PROFILES["research"] == Settings()


def test_client_profile_values() -> None:
    c = PROFILES["client"]
    assert c.duplicates.sequence_max_step == 2
    assert c.close_window_days == 3
    assert c.duplicates.recurring_min_count == 3
    assert c.round_recurring_min_months == 4
    assert c.rare_skip_prefixes == ("SYSTEM_",)


def test_rare_skip_prefixes_skip_matching_users_only() -> None:
    lines = [line(je=f"JE-{i:03d}", user="common") for i in range(40)]
    lines += [line(je="JE-900", user="SYSTEM_JOB"), line(je="JE-901", user="SYS")]
    loose = Settings(rare_share=0.1)
    skipping = replace(loose, rare_skip_prefixes=("SYSTEM_",))
    base = {f.unit_id for f in run_rules(ledger(lines=lines), loose)}
    cut = {f.unit_id for f in run_rules(ledger(lines=lines), skipping)}
    assert {"JE-900", "JE-901"} <= base
    assert base - cut == {"JE-900"}


def test_settings_file_profile_is_the_base(tmp_path: Path) -> None:
    path = write(tmp_path / "s.json", {"profile": "client"})
    assert load_settings(path) == PROFILES["client"]


def test_cli_profile_is_the_base_and_the_file_overrides(tmp_path: Path) -> None:
    path = write(
        tmp_path / "s.json", {"close_window_days": 5, "duplicates": {"window_days": 7}}
    )
    got = load_settings(path, None, "client")
    assert got.close_window_days == 5
    assert got.duplicates.window_days == 7
    assert got.duplicates.sequence_max_step == 2
    assert got.rare_skip_prefixes == ("SYSTEM_",)


def test_file_keys_win_for_lists(tmp_path: Path) -> None:
    path = write(tmp_path / "s.json", {"profile": "client", "rare_skip_prefixes": []})
    assert load_settings(path).rare_skip_prefixes == ()


def test_profile_errors(tmp_path: Path) -> None:
    bad = write(tmp_path / "bad.json", {"profile": "other"})
    with pytest.raises(
        ValueError, match="bad.json: profile must be research or client"
    ):
        load_settings(bad)
    clash = write(tmp_path / "clash.json", {"profile": "research"})
    with pytest.raises(ValueError, match="profile is research but --profile is client"):
        load_settings(clash, None, "client")
    prefixes = write(tmp_path / "p.json", {"rare_skip_prefixes": "SYSTEM_"})
    with pytest.raises(ValueError, match="rare_skip_prefixes must be a list"):
        load_settings(prefixes)


def lines_in(folder: Path) -> int:
    return (folder / "items_to_check.csv").read_text("utf-8").count("\n")


def test_run_with_profile_client(synthetic_folder: Path, tmp_path: Path) -> None:
    research = tmp_path / "research"
    client = tmp_path / "client"
    assert main(["run", str(synthetic_folder), "--out", str(research)]) == 0
    args = ["run", str(synthetic_folder), "--out", str(client), "--profile", "client"]
    assert main(args) == 0
    assert lines_in(client) < lines_in(research)
