# Contributing

This repo is all rights reserved (see LICENSE). Outside code contributions are not accepted. Bug reports by issue are fine. Report security problems privately as SECURITY.md says, not in a public issue.

## Reporting a bug

Use the bug report form under Issues. Give the command you ran, what you expected and what happened. Use synthetic data only. Do not paste real company data.

## Checks before a pull request

Every pull request should pass these from the repo root after `pip install -e ".[dev]"`:

```
ruff check .
ruff format --check .
mypy --strict src
pytest
python benchmarks/bench.py --quick
python scripts/make_measured.py --check
python scripts/reproduce_readme.py --check
python scripts/make_examples.py --check
```

CI runs the same steps on Python 3.11, 3.12, 3.13 and 3.14, plus a browser test of the demo page. One change per pull request, with a line in CHANGELOG.md under Unreleased when it changes behavior.
