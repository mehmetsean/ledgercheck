# Duet notes

Short notes on decisions made during unattended review runs. One line each.

- 2026-12-09: Added docs/SUMMARY.md and CONTRIBUTING.md. CONTRIBUTING repeats the README rule that outside code contributions are not accepted, because the LICENSE is all rights reserved.
- 2026-12-09: No README badges added. None of the owner's repos use badges, so this stays the same for consistency.
- 2026-12-09: The pages workflow was only read, not changed, because a change there publishes the site.
- 2026-12-09: Checked from a fresh clone with `python -m venv` and `pip install -e ".[eval]"`: the Quickstart run gives 176 items and the same analysis.md as examples/, the clean ledger run gives 169 items as in the numbers block, and `ledgercheck evaluate data/` works. The local demo build (`scripts/build_site.py`) was not run here because it downloads the Pyodide archive; the CI browser job builds it on every push.
- 2026-12-09: Full local run on Python 3.12.3 (a busy machine): ruff, ruff format, mypy --strict and the four --check scripts passed; pytest had 603 passed and 1 hypothesis DeadlineExceeded in tests/test_sequence.py, a timing failure only. Separate pull requests turn off the hypothesis deadline, add tests for the lines coverage reported as missed, and fix the holiday calendar for year 9999.
