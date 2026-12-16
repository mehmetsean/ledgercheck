# Handover

## Last state
analysis.html is rebuilt in the report look: header band, one-page summary first, then the sections. Branch lanel1/branded-report, checks pass.

## Done
- Import presets for QuickBooks Online, Xero, NetSuite, Sage Intacct, Business Central, with an optional xlsx extra.
- Money first report order.
- Client profile: PROFILES in models.py, rare_skip_prefixes setting, `--profile` flag, evaluation and README numbers block show both profiles, browser demo defaults to client with a switch.
- Branded report: summary page (period, rows read, items to check, money at stake, top five), print CSS with page margin boxes for header and footer, tables scroll inside their own box. tests/test_report_html.py and tests_browser/test_report_page.py (390 px, 1366 px, A4 and Letter PDF).

## Open, in order
1. README first screen (L1.5).
2. Guide, FAQ and comparison (L1.6).
3. Release 0.2.0 (L1.7): add version and run date to the report footer (the footer has the disclaimer and the site only for now).

## Notes
- The licence notice in the report holds a LinkedIn URL as plain text. It is the only outside URL besides https://tuzunko.com. The test allows exactly these two.
- Run the browser tests with LEDGERCHECK_CHROME set to a Chromium binary if playwright's own browser is missing: `pytest tests_browser/test_report_page.py --no-cov`.

## Next step
L1.5: rewrite the top of README.md (For, Problem, Result, Try it, Buy, Compared with).
