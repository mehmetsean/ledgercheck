# FAQ: errors and fixes

ledgercheck stops with one line that starts with `error:` and exits with code 2. The line names the file, and where it can, the line, the column and the value. In the messages below, `<file>`, `<line>`, `<column>`, `<value>` and `<folder>` stand for what your run prints. Nothing is written to the output folder when a run stops on one of these.

## The ten most likely errors

### 1. The folder is wrong

```
error: folder not found: <folder>
```

The DATA path does not exist or is not a folder. Check the spelling and run `ls <folder>`. Pass the folder that holds the files, not one file.

### 2. The file names are wrong

```
error: no table files found in <folder>
error: no <system> files found in <folder>, expected <file names>
```

The first form is the plain run, which reads journal_lines.csv, ap_invoices.csv, ap_payments.csv and vendors.csv. The second form is a `--from` run, where `<system>` is the preset and the expected names follow. Rename your exports to the names shown. The names for each system are in [import-formats.md](import-formats.md). All files are optional, but at least one must be present.

### 3. A column is missing

```
error: <file>: missing required column '<name>'
```

The header row has no column with that exact name. Open the file and check the first row. In a plain run, give a JSON column map with `--column-map` that says which of your columns is which field, or rename the header. In a `--from` run, fix the header in the export, because the preset looks for the names in [import-formats.md](import-formats.md). Names must match in case and spelling.

### 4. A column appears twice

```
error: <file>: column '<name>' appears twice
```

Two columns in the header have the same name. Delete or rename one of them.

### 5. The header row was not found

```
error: <file>: no header row with the columns <names> in the first 30 lines
```

A `--from` run looks for the header in the first 30 lines, because exports often start with title lines. Either the columns are named differently or the header is lower down. Compare the first lines of the file with the table for your system in [import-formats.md](import-formats.md).

### 6. A value is not an amount

```
error: <file>: line <line>: column <column>: not an amount: '<value>'
error: <file>: line <line>: column <column>: not an amount in dollars: '<value>'
error: <file>: line <line>: column <column>: not an integer in cents: '<value>'
```

The first form is the flexible reader, which every `--from` run uses. It accepts `1,234.50`, `$1,234.50`, `USD 1,234.50`, `(1,234.50)` and `1,234.50-`. Text such as `n/a` or `12 EUR` is refused. The other two forms come from the plain run, which is strict: whole cents by default. If your plain export has dollars, set `"amounts": "dollars"` or `"amounts": "flexible"` in the column map. Fix the value on the named line, or remove the row.

### 7. A value is not a date

```
error: <file>: line <line>: column <column>: not a date in the form month/day/year: '<value>'
```

The form in the message is `month/day/year` or `day/month/year` for a `--from` run, and the date format of the column map for a plain run. The usual cause is a day/month/year export read as month/day/year. Add `--date-order day_first`. A date such as `13/02/2025` fails under month/day/year for this reason.

### 8. A row has the wrong number of fields

```
error: <file>: line <line>: has <n> fields, expected <m>
```

The row has more or fewer fields than the header. A comma inside a value that is not in quotes is the usual cause. Fix the line in the file, or export again with quoted text fields.

### 9. The file is not UTF-8 or not valid CSV

```
error: <file>: not valid UTF-8
error: <file>: not valid CSV, <detail>
```

Open the file in a spreadsheet and save it as "CSV UTF-8". For an Excel file, use the `.xlsx` route in the guide instead of saving as CSV.

### 10. The output folder is not empty

```
error: '<out>' is not empty, use --force to replace the output files
error: '<out>' holds files that are not ledgercheck output, first one '<name>'. Use an empty folder
```

`--out` must be a new or empty folder. Add `--force` to replace the files of an earlier run. A folder that also holds other files is refused even with `--force`, so use a fresh folder. An output folder inside the data folder is also refused: `error: '<out>': output folder must not be inside the data`.

## Other messages

These come from the same reader and are less common.

An `.xlsx` file without the extra installed:

```
error: <file>: reading .xlsx files needs the xlsx extra, install it with: pip install 'ledgercheck[xlsx]'
error: <file>: not a valid .xlsx file
```

A file that is too big. The caps are 3,000,000 rows per file, 5,000,000 rows in the folder, 500,000,000 bytes per file and 1,000,000,000 bytes in the folder. Split the export by period and run each part.

```
error: <file>: file is larger than 500000000 bytes
error: <file>: folder has more than 1000000000 bytes
error: <file>: folder has more than 5000000 rows
error: <file>: more than 3000000 lines
```

A value that is too long. Fields are capped at 128 characters and vendor names at 256:

```
error: <file>: line <line>: column <column>: longer than <cap> characters
```

An empty file, or a file that cannot be opened:

```
error: <file>: file is empty
error: <file>: could not read the file (<reason>)
error: <file>: is a symbolic link, not read
```

A file name in a column map that points outside the data folder:

```
error: <table>: file name must not contain a folder
```

## A settings or column map file is refused

The message starts with the name of the JSON file and says which key is wrong, for example `unknown setting` or `not valid JSON`. The keys are listed in the README under Rules.
