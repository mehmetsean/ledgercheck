# Handover

## Last state
Version 0.2.0 is ready. Every report footer (analysis.html, the print margin and analysis.md) shows the version and the run date. Branch lanel1/release-020, checks pass, the wheel builds with `uvx --from build pyproject-build --wheel`.

## Done
- Import presets for QuickBooks Online, Xero, NetSuite, Sage Intacct, Business Central, with an optional xlsx extra.
- Money first report order, client profile, branded report with print CSS.
- README first screen, guide, FAQ and a sourced Compared with section. APEX firstStrike and the duplicate checks of QuickBooks Online, Xero, NetSuite and Business Central are not confirmed.
- Release 0.2.0: version in pyproject, `--version`, footer version and run date (SOURCE_DATE_EPOCH sets the date, make_examples.py fixes it), DATA-HANDLING.md, CHANGELOG entry, demo page note and flexible amounts option.

## Open, in order
1. Merge decision and tagging 0.2.0 are Mehmet's.
2. Several lanel1 branches were reported PUSH_FAILED in the integrator log. Not a code problem.

## Notes
- The licence notice in the report holds a LinkedIn URL as plain text. It is the only outside URL besides https://tuzunko.com. The test allows exactly these two.
- Run the browser tests with LEDGERCHECK_CHROME set to a Chromium binary if playwright's own browser is missing: `pytest tests_browser/test_report_page.py --no-cov`.

## Next step
Mehmet decides the merge and the tag. No lane task is left.
