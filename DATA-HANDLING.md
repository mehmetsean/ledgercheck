# Data handling

ledgercheck runs on your own computer. This page says what it reads, what it writes and where the output goes.

## What it reads

- The folder you pass to `ledgercheck run`: CSV files, or .xlsx files if you installed the `xlsx` extra.
- Three tables: journal lines, AP invoices and AP payments. Vendor names are read to match similar vendors.
- The JSON files you pass with `--column-map` and `--settings`.
- The memo column of journal lines is never read.
- The `evaluate` command reads synthetic data from synthbiz and its labels. It is not meant for client files.

## What it writes

Four files, in the folder you pass with `--out`:

- items_to_check.csv: one line per item to check, with the reason.
- analysis.md and analysis.html: the same analysis as a text file and as one page you can print to PDF.
- README.txt: a short note on the other three files.

The reports hold amounts, vendor names, invoice numbers, dates and user ids taken from your files. Treat the output folder like the exports it came from. The footer of each report has the ledgercheck version and the run date.

## Where it goes

- Nothing is sent anywhere. The package makes no network call, uses no AI model and has no telemetry.
- It has no runtime dependencies. The optional `xlsx` extra adds openpyxl, which also reads files from disk only.
- It keeps no copy of your data. The only files it creates are the four above, and it refuses to write into the data folder or into a folder that holds other files unless you pass `--force` for its own output.
- Installing the package with pip downloads it from your package source. That is the only network step, and it happens before you run anything.

## Browser demo

The page at https://mehmetsean.github.io/ledgercheck/ runs the same code in your browser with Pyodide. In "Your files" mode the files you choose are read inside the page and are not uploaded. The page loads Python and two wheels from its own site only, and its Content-Security-Policy blocks requests to other hosts. You can check this in the browser's Network tab. Links you click still open.

## Your part

- Keep the exports and the output on a disk you control.
- Delete the output folder when you no longer need it.
- Do not email the output without removing what you do not want to share.

Questions about the paid diagnostic: https://tuzunko.com/contact/
