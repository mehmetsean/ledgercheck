# Handover

## Last state
Client profile exists. `ledgercheck run DATA --profile client` (or `"profile": "client"` in settings) uses the client settings. Branch lanel1/client-profile, checks pass.

## Done
- Import presets for QuickBooks Online, Xero, NetSuite, Sage Intacct, Business Central, with an optional xlsx extra.
- Money first report order.
- Client profile: PROFILES in models.py, rare_skip_prefixes setting, `--profile` flag, evaluation and README numbers block show both profiles, browser demo defaults to client with a switch.

## Open, in order
1. Branded report and PDF (L1.4).
2. README first screen (L1.5).
3. Guide, FAQ and comparison (L1.6).
4. Release 0.2.0 (L1.7).

## Next step
L1.4: rebuild analysis.html in the report look with a one-page summary and print CSS. The browser check (tests_browser) was not run in this block.
