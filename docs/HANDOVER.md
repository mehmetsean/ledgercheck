# Handover

## Last state
analysis.html is rebuilt in the report look: header band, one-page summary first, then the sections. The README first screen is done, and docs/guide.md, docs/faq.md and the README Compared with section are written. Branch lanel1/guide-faq, checks pass.

## Done
- Import presets for QuickBooks Online, Xero, NetSuite, Sage Intacct, Business Central, with an optional xlsx extra.
- Money first report order.
- Client profile: PROFILES in models.py, rare_skip_prefixes setting, `--profile` flag, evaluation and README numbers block show both profiles, browser demo defaults to client with a switch.
- README first screen, guide, FAQ (every io.py message, tested in tests/test_docs.py) and a sourced Compared with section. Sources were read on 2026-12-16. The APEX Analytix firstStrike pages could not be read, so the README says not confirmed. Xero, NetSuite, Business Central and QuickBooks Online duplicate checks are also not confirmed.
- Branded report: summary page (period, rows read, items to check, money at stake, top five), print CSS with page margin boxes for header and footer, tables scroll inside their own box. tests/test_report_html.py and tests_browser/test_report_page.py (390 px, 1366 px, A4 and Letter PDF).

## Open, in order
1. Release 0.2.0 (L1.7): add version and run date to the report footer (the footer has the disclaimer and the site only for now).

## Notes
- The licence notice in the report holds a LinkedIn URL as plain text. It is the only outside URL besides https://tuzunko.com. The test allows exactly these two.
- Run the browser tests with LEDGERCHECK_CHROME set to a Chromium binary if playwright's own browser is missing: `pytest tests_browser/test_report_page.py --no-cov`.

## Next step
L1.7: release 0.2.0 (DATA-HANDLING.md, CHANGELOG, version, footer version and run date, demo page, python -m build).
