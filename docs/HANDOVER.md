# Handover

## Last state
Import presets exist. `ledgercheck run DATA --from qbo|xero|netsuite|intacct|bc` reads QuickBooks Online, Xero, NetSuite, Sage Intacct and Business Central exports. Branch lanel1/bc-preset, checks pass.

## Done
- Flexible amounts and numeric dates in column maps.
- Preset framework in src/ledgercheck/presets.py, `--from` and `--date-order` flags.
- QuickBooks Online preset, synthetic fixtures, docs/import-formats.md, README example.
- Xero preset (shared reader in presets.py), fixtures, docs entry, README example. Xero headers are not confirmed.
- NetSuite preset (recommended saved search layout), fixtures, docs entry, README example.
- Sage Intacct preset (recommended layout, headers not confirmed), fixtures, docs entry, README example.
- Business Central preset (recommended layout, captions not confirmed, amounts read as positive), fixtures, docs entry, README example.

## Open, in order
1. Optional xlsx extra (openpyxl) for all presets.
2. Money first report order, client profile, branded report, README first screen, guide and FAQ, release 0.2.0.

## Next step
Add the xlsx extra: read .xlsx in _open_table when openpyxl is installed.
