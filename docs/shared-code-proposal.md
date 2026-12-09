# Shared code across the ledger and postings repos

This is a proposal. No code was moved in any repo.

## What was measured

I read the main branch of 13 repos: ledgerlake, ledgercite, ledgerfabric, ledgermart-dbt, ledgerpipe-azure, ledgerpipe-aws, ledgerpower, ledgersnow, ledgerstream, ledgercheck, postings-agent, postings-search and postings-pipeline. I took the text files (code, config, docs) and left out `examples/`, `data/` and files over 400 KB. That gave 1,671 files.

Three checks:

- Byte-identical files, by git blob hash.
- Line similarity with Python `difflib` (`SequenceMatcher.ratio()` on lines). I compared files with the same path in two repos, and also any two files from different repos where at least 40% of their distinct lines were the same. "Same lines" below is the number of lines in matching blocks.
- Python function bodies of 4 lines or more with the same text after stripping whitespace.

Commits read: ledgerlake 53cf523, ledgercite ff7ee5b, ledgerfabric c1c8615, ledgermart-dbt 8f4adef, ledgerpipe-azure 69cd8bb, ledgerpipe-aws 2cea6f9, ledgerpower ffdc50f, ledgersnow a814d5b, ledgerstream 92627c6, ledgercheck 7adb059, postings-agent 65f164b, postings-search aebcff7, postings-pipeline 2d3642d.

## Short answer

Very little code is copied across the whole set. The real copies sit inside three pairs of sister repos. Many repos have a file with the same name and the same job (Makefile, conftest.py, reproduce_readme.py, list_licenses.py), but the code in those files is different.

- Files that are byte-identical in 3 or more repos: only `LICENSE` (13 repos, 30 lines) and empty or one-line `__init__.py` files.
- Byte-identical files in exactly 2 repos: `.github/ISSUE_TEMPLATE/bug_report.yml` (ledgerpipe-aws, ledgerstream, 28 lines), `.github/dependabot.yml` (ledgermart-dbt, postings-pipeline, 10 lines), `build-constraints.txt` (ledgercite, ledgerstream, 7 lines).
- Identical function bodies (4+ lines) found in 2 or more repos: 45. Of these, 36 are between ledgerpipe-aws and ledgerpipe-azure (284 lines), 7 between ledgerlake and ledgerfabric (46 lines), 1 between postings-agent and postings-pipeline (10 lines), and 1 in ledgerlake, ledgerfabric and ledgerpipe-aws (`test_license_fields`, 7 lines).

## Copies inside sister pairs

| Pair | File | Lines | Similarity | Same lines |
|---|---|---|---|---|
| ledgerpipe-aws / ledgerpipe-azure | `schema.py` | 198 / 234 | 0.92 | 198 |
| ledgerpipe-aws / ledgerpipe-azure | `quality.py` | 242 / 306 | 0.81 | 221 |
| ledgerpipe-aws / ledgerpipe-azure | `landing.py` | 70 / 59 | 0.74 | 48 |
| ledgerpipe-aws / ledgerpipe-azure | `planting.py` | 114 / 169 | 0.68 | 96 |
| ledgerpipe-aws / ledgerpipe-azure | `transform.py` | 122 / 201 | 0.54 | 88 |
| ledgerpipe-aws / ledgerpipe-azure | `scripts/tf_guard.py` | 110 / 202 | 0.66 | 103 |
| ledgerpipe-aws / ledgerpipe-azure | `tests/test_tf_guard.py` | 464 / 773 | 0.66 | 410 |
| ledgerpipe-aws / ledgerpipe-azure | `tests/ledger_checks.py` | 50 / 50 | 0.98 | 49 |
| ledgerpipe-aws / ledgerpipe-azure | `tests/test_real_output.py` | 80 / 81 | 0.88 | 71 |
| ledgerpipe-aws / ledgerpipe-azure | `tests/test_schema.py` | 66 / 92 | 0.76 | 60 |
| ledgerpipe-aws / ledgerpipe-azure | 7 gold SQL views | 188 / 188 | 0.88 to 0.98 | 177 |
| ledgerlake / ledgerfabric | `env.py` | 34 / 41 | 0.88 | 33 |
| ledgerlake / ledgerfabric | `tests/test_env.py` | 99 / 120 | 0.84 | 92 |
| ledgerlake / ledgerfabric | `.github/workflows/ci.yml` | 49 / 49 | 0.94 | 46 |
| postings-agent / postings-pipeline | `textcheck.py` | 94 / 226 | 0.51 | 81 |
| postings-agent / postings-pipeline | `.github/workflows/ci.yml` | 43 / 43 | 0.98 | 42 |
| postings-agent / postings-pipeline | `scripts/list_licenses.py` | 56 / 55 | 0.67 | 37 |
| postings-agent / postings-pipeline | `Makefile` | 29 / 36 | 0.65 | 21 |

Where the copies differ, they mostly differ on purpose:

- The gold SQL views are written in two dialects. The AWS views use `CREATE OR REPLACE VIEW` and `date_diff`, the Azure views use `CREATE OR ALTER VIEW`, `EOMONTH` and `DATEDIFF`.
- `env.py` pins different Spark versions: ledgerlake has pyspark 4.0.1 and delta-spark 4.0.0, ledgerfabric has pyspark 4.1.0 and delta-spark 4.1.0 plus three more pins.
- `textcheck.py` has drifted. The postings-pipeline copy checks PNG files chunk by chunk (signature, chunk order, CRC, zlib data). The postings-agent copy only skips files that start with a PNG signature, and it reports files that are not valid UTF-8, while the pipeline copy decodes them with replacement. Both repos track 2 PNG files.

## Same job, different code, across many repos

| What | Repos | Lines | Median pair similarity | Note |
|---|---|---|---|---|
| `LICENSE` | 13 | 30 | 1.00 | Byte-identical |
| `.github/workflows/ci.yml` | 13 | 42 to 90 | 0.51 | `actions/checkout` pinned to the same commit in all 13 |
| `SECURITY.md` | 12 | 5 to 25 | 0.39 | |
| `Makefile` | 10 | 19 to 134 | 0.27 | `setup` and `test` in 10, `lint` and `types` in 9, `demo` in 8 |
| `scripts/reproduce_readme.py` | 10 | 6 to 719 | 0.09 | Only the postings pair is close (0.83, a 6 line wrapper) |
| `tests/conftest.py` | 10 | 4 to 108 | 0.20 | |
| `scripts/list_licenses.py` | 7 | 21 to 76 | 0.24 | |
| `.github/dependabot.yml` | 7 | 10 to 28 | 0.50 | |
| `tests/helpers.py` | 5 | 44 to 114 | 0.18 | |

CI details:

- 10 repos use the same `runs-on` expression that sends private repos to the self-hosted `tuzunko-local` runner. ledgerpower, ledgersnow and ledgercheck use `ubuntu-latest` only.
- `astral-sh/setup-uv` is pinned to the same commit in 8 repos (the comment says `v6` in 3 of them and `v6.8.0` in 5). ledgerpower pins a different commit (`v10.4.0`).

synthbiz is already shared the right way: 9 ledger repos install it as a package pinned by commit, and no repo carries its own copy of the synthbiz source. 7 repos pin `e60de62`, ledgerpower and ledgersnow pin `5ce1ee1`. ledgerpipe-azure installs it from an archive URL, the others with `git+`.

## The dash and hidden character check

This is the one rule that every repo means to apply, and it is written in a different way almost everywhere.

| Repo | Where | What it catches |
|---|---|---|
| ledgerlake | `Makefile` target `dashes` | U+2013, U+2014 |
| ledgerfabric | `Makefile` target `dashes`, `tests/test_dashes.py` | a list of 24 dash-like code points |
| ledgerpower, ledgersnow | `Makefile` target `dashes` | U+2010 to U+2015, U+202A to U+202E, U+2066 to U+2069, U+2212, in file text and file names |
| ledgercite | `tests/test_docs.py` | Unicode category Pd except `-`, U+2212, hidden characters |
| ledgermart-dbt | `tests/test_license.py`, `tests/test_site.py` | U+2013, U+2014 |
| ledgerpipe-azure | `tests/test_docs.py` | category Pd except `-`, hidden characters |
| ledgerpipe-aws | `tests/test_terraform_schema.py` | category Pd above ASCII, only in `infra/` files |
| ledgerstream | `tests/test_repo_files.py` | category Pd except `-`, hidden characters |
| postings-agent, postings-pipeline | `src/*/textcheck.py` | category Pd except `-`, U+2212, hidden characters, a banned word list |
| postings-search | `scripts/check-dashes.mjs` (Node) | U+2012 to U+2015, U+2212, U+2E3A, U+2E3B, zero-width and direction marks, U+FEFF |
| ledgercheck | none found | |

Today no tracked text file in any of the 13 repos holds U+2013, U+2014 or U+2212 (checked with `git grep` on main). So the gap is in what each check would catch next time, not in the files as they are now.

## Options

### 1. A shared Python package

A small package with the text check, the license listing and the README block helper, installed in each repo the same way synthbiz is.

- Gain: one rule, one fix.
- Cost: a new repo to create and keep, and a pin bump in up to 12 Python repos for every change. postings-search is Node and would keep its own script.
- Risk: repos that are meant to be read alone (each is a portfolio piece) get a hidden piece. ledgercheck keeps its runtime on the standard library only (ADR 0002), so here it could only be a dev dependency. Private repos are fine as long as the package repo is public, which is how synthbiz is pulled today.

### 2. A template repository

- Gain: new repos start with the same Makefile targets, CI file, SECURITY.md and text check.
- Cost: low. One repo is marked as a template, which is a settings change only the owner can make.
- Limit: it changes nothing in the 13 repos that already exist.

### 3. A reusable GitHub workflow

- Gain: action pins and the runner line would live in one place.
- Cost and risk: the CI files share only the checkout step, the uv setup and the runner line (median similarity 0.51). The rest is different in each repo, so the shared workflow would need inputs for the runner and the steps. A private repo can only call a workflow from another repo if that repo is public or its Actions access is opened up. One bad change would break 13 CI runs at once. Dependabot already updates the pins in each repo.

### 4. Leave the code where it is, and line up the rules

- Keep the sister pair copies. They target different clouds, SQL dialects and Spark versions, and each repo should still build and read on its own.
- Write down one dash and hidden character rule and bring each repo's own check in line with it, as local code.
- Cost: one small PR per repo, no new dependency, no new repo.
- Risk: the copies can drift again. A short "kept in step with" note in each sister pair makes that easier to see.

## Recommendation

Option 4 now. The numbers do not support a shared package yet: outside the three pairs, the only code that is the same is the license text and empty `__init__.py` files. The big copies are inside pairs and differ for real reasons. The rule that repeats in almost every repo, the dash check, is a short function or a one-line Makefile target in most places, so the problem there is that the rules differ, not that the code is large.

Option 1 is worth another look if the same fix has to be made by hand in several repos again, or if a third repo needs `textcheck.py`. In that case the package should get its own small public repo. It should not go into ledgercheck, which is a product with a standard library only runtime. This proposal sits in ledgercheck only because it is public and has no dash check yet, so it is the first repo the steps below would touch.

## Steps

1. Agree on the rule. Suggested: flag Unicode category Pd except `-`, U+2212, and the categories Cc, Cf, Cs, Co, Zl, Zp except newline and tab, in both file text and file names of tracked files. ledgercite, ledgerpipe-azure, ledgerstream and the two postings repos already check close to this. One open point: the postings repos allow a carriage return, ledgerpipe-azure and ledgerstream do not.
2. Add the check to ledgercheck, which has none.
3. One small PR per repo to bring its check in line (ledgerlake, ledgerfabric, ledgerpower, ledgersnow, ledgermart-dbt, ledgerpipe-aws, postings-search). Each PR adds a test with a few sample characters. ledgerlake and ledgercite have unfinished work, so only test and CI changes go there.
4. Decide whether postings-agent needs the PNG checks that postings-pipeline has, and line up the two `textcheck.py` copies.
5. Add a short "kept in step with" list to the docs of each sister pair (ledgerpipe-aws and ledgerpipe-azure, ledgerlake and ledgerfabric, postings-agent and postings-pipeline).
6. Optional: bring ledgerpower and ledgersnow to the same synthbiz commit as the other 7, if their tests pass on it.
