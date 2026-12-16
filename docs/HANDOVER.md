# Handover

## Last state
Import presets exist. `ledgercheck run DATA --from qbo` reads QuickBooks Online exports (Journal.csv, Bills.csv, BillPayments.csv). Branch lanel1/qbo-preset, checks pass.

## Done
- Flexible amounts and numeric dates in column maps.
- Preset framework in src/ledgercheck/presets.py, `--from` and `--date-order` flags.
- QuickBooks Online preset, synthetic fixtures, docs/import-formats.md, README example.

## Open, in order
1. Xero preset, fixtures, docs entry.
2. NetSuite, Sage Intacct and Business Central presets, fixtures, docs, optional xlsx extra.
3. Money first report order, client profile, branded report, README first screen, guide and FAQ, release 0.2.0.

## Next step
Add the Xero preset to PRESETS in presets.py.
