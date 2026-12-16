# Handover

## Last state
Import presets exist. `ledgercheck run DATA --from qbo|xero|netsuite` reads QuickBooks Online, Xero and NetSuite exports. Branch lanel1/netsuite-preset, checks pass.

## Done
- Flexible amounts and numeric dates in column maps.
- Preset framework in src/ledgercheck/presets.py, `--from` and `--date-order` flags.
- QuickBooks Online preset, synthetic fixtures, docs/import-formats.md, README example.
- Xero preset (shared reader in presets.py), fixtures, docs entry, README example. Xero headers are not confirmed.
- NetSuite preset (recommended saved search layout), fixtures, docs entry, README example.

## Open, in order
1. Sage Intacct preset, then Business Central preset, then the optional xlsx extra (openpyxl).
2. Money first report order, client profile, branded report, README first screen, guide and FAQ, release 0.2.0.

## Next step
Add Sage Intacct with _read in presets.py, fixtures and a docs entry.
