# Handover

## Last state
Import presets exist. `ledgercheck run DATA --from qbo|xero` reads QuickBooks Online and Xero exports. Branch lanel1/xero-preset, checks pass.

## Done
- Flexible amounts and numeric dates in column maps.
- Preset framework in src/ledgercheck/presets.py, `--from` and `--date-order` flags.
- QuickBooks Online preset, synthetic fixtures, docs/import-formats.md, README example.
- Xero preset (shared reader in presets.py), fixtures, docs entry, README example. Xero headers are not confirmed.

## Open, in order
1. NetSuite, Sage Intacct and Business Central presets, fixtures, docs, optional xlsx extra.
2. Money first report order, client profile, branded report, README first screen, guide and FAQ, release 0.2.0.

## Next step
Add NetSuite, Sage Intacct and Business Central with _read in presets.py, then the xlsx extra.
