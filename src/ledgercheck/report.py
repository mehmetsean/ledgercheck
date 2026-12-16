"""Write the four output files."""

import csv
import html
import io
import os
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

from . import __version__
from .analyze import AnalysisResult, DuplicateItem
from .benford import BenfordResult
from .measured import RATE_HEAD, load_measured, rate_rows, setup_lines
from .rules import RULES, money

NOTICE = (
    "All rights reserved. You may view the code and run it to evaluate it. "
    "Commercial use needs a paid license from Mehmet Tuzunkan: "
    "https://www.linkedin.com/in/mstuzunkan"
)
DISCLAIMER = (
    "Decision support only, not legal, tax, accounting or assurance advice. "
    "No guarantee of compliance, and no guarantee that all errors or duplicate "
    "payments are found. False positives and misses are expected; the measured "
    "rates are shown."
)
FLAG_NOTE = (
    "Every line is an item to check. It is not a finding of fraud or error. "
    "A rare_poster line only says that a user id posts rarely."
)
SITE = "https://tuzunko.com"


def run_date() -> str:
    """Today, or the day in SOURCE_DATE_EPOCH so a rebuild gives the same bytes."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH", "")
    if epoch.isdigit():
        return datetime.fromtimestamp(int(epoch), UTC).date().isoformat()
    return date.today().isoformat()


def stamp(day: str) -> str:
    return f"ledgercheck {__version__}, run {day}"


FILES = ("items_to_check.csv", "analysis.md", "analysis.html", "README.txt")
CSV_HEADER = ["rule", "table", "unit_id", "row_ids", "reason"]
RISKY_START = ("=", "+", "-", "@", "\t", "\r", "\n")

README = f"""\
ledgercheck output (an analysis)

Files in this folder:
- items_to_check.csv: one row per item to check, with the rule and the reason
- analysis.md and analysis.html: counts per rule, skipped rules, Benford table
- README.txt: this file

{FLAG_NOTE}

{DISCLAIMER}

{NOTICE}
"""


def safe_cell(text: str) -> str:
    """Neutralize spreadsheet formulas and show control characters as text."""
    risky = text.lstrip(" ").startswith(RISKY_START)
    clean = "".join(
        f"\\x{ord(c):02x}" if ord(c) < 0x20 or ord(c) == 0x7F else c for c in text
    )
    return "'" + clean if risky else clean


def csv_text(result: AnalysisResult) -> str:
    rows = [
        [f.rule, f.table, f.unit_id, " ".join(f.row_ids), f.reason]
        for f in result.flags
    ]
    return _to_csv([CSV_HEADER] + rows)


def _to_csv(rows: list[list[str]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(rows[0])
    for row in rows[1:]:
        writer.writerow([safe_cell(c) for c in row])
    return buffer.getvalue()


DUP_RULES = ("duplicate_exact", "duplicate_fuzzy")
DUP_HEAD = [
    "Amount",
    "Vendor",
    "Earlier paid",
    "Later paid",
    "Earlier invoice",
    "Later invoice",
    "Earlier amount",
    "Rule",
    "Reason",
]
DUP_RIGHT = (0, 6)
RULE_HEAD = ["Rule", "Items", "Amount touched", "Note"]
RULE_NOTE = (
    "Amount touched is the debit total of the lines listed, or the invoice amount, "
    "so one entry can count in several rules. entry_number_gap has no amount."
)


def _rule_rows(result: AnalysisResult) -> list[tuple[str, str, str, str]]:
    rows = []
    for rule in RULES:
        if rule == "benford_first_digit" or rule in DUP_RULES:
            continue
        if rule in result.skips:
            rows.append((rule, "SKIP", "", result.skips[rule]))
            continue
        cents = result.rule_cents.get(rule)
        amount = "" if cents is None else money(cents)
        rows.append((rule, str(result.counts[rule]), amount, ""))
    return rows


def _dup_rows(items: list[DuplicateItem]) -> list[list[str]]:
    return [
        [
            money(x.amount_cents),
            x.vendor,
            x.earlier_date,
            x.later_date,
            x.earlier_invoice,
            x.later_invoice,
            money(x.earlier_cents),
            x.rule,
            x.reason,
        ]
        for x in items
    ]


def _dup_skips(result: AnalysisResult) -> list[str]:
    return [f"SKIP {r}: {result.skips[r]}" for r in DUP_RULES if r in result.skips]


def _dup_total(result: AnalysisResult) -> str:
    total = sum(x.amount_cents for x in result.duplicates)
    count = len(result.duplicates)
    return (
        f"{count} possible duplicate payments, {money(total)} at stake "
        "(the amount of each later payment). Largest amounts first."
    )


def md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _dup_markdown(result: AnalysisResult) -> list[str]:
    out = ["## Possible duplicate payments", ""]
    skips = _dup_skips(result)
    if len(skips) == len(DUP_RULES):
        return out + [*skips, ""]
    out += [_dup_total(result), ""] + [*skips, ""] * bool(skips)
    if not result.duplicates:
        return out
    out += ["| " + " | ".join(DUP_HEAD) + " |"]
    out += ["| " + " | ".join("---" for _ in DUP_HEAD) + " |"]
    for row in _dup_rows(result.duplicates):
        out.append("| " + " | ".join(md_cell(c) for c in row) + " |")
    return out + [""]


def _dup_html(result: AnalysisResult) -> list[str]:
    out = ["<h2>Possible duplicate payments</h2>"]
    skips = _dup_skips(result)
    if len(skips) == len(DUP_RULES):
        return out + [f"<p>{h(x)}</p>" for x in skips]
    out += [f"<p>{h(_dup_total(result))}</p>"]
    out += [f"<p>{h(x)}</p>" for x in skips]
    if result.duplicates:
        rows = _dup_rows(result.duplicates)
        out.append(html_table(DUP_HEAD, rows, DUP_RIGHT))
    return out


def _input_lines(result: AnalysisResult) -> list[str]:
    out = []
    for table, count in result.table_rows.items():
        text = "not in the input" if count is None else f"{count} rows"
        out.append(f"{table}: {text}")
    if result.table_rows.get("journal_lines") is not None:
        out.append(
            "journal entry ids with no trailing digits, skipped by "
            f"entry_number_gap: {result.unnumbered_ids}"
        )
        out.append(f"journal entry ids that share a number: {result.shared_numbers}")
    return out


def _digit_rows(b: BenfordResult) -> list[tuple[str, str, str, str]]:
    rows = []
    for i in range(9):
        share = b.counts[i] / b.n if b.n else 0.0
        rows.append(
            (
                str(i + 1),
                str(b.counts[i]),
                f"{share:.4f}",
                f"{b.expected_shares[i]:.4f}",
            )
        )
    return rows


def benford_head(b: BenfordResult) -> str:
    return f"{b.field}: status {b.status} ({b.reason})"


def _benford_tail(b: BenfordResult) -> str:
    return (
        f"Mean absolute deviation {b.mad:.4f} ({b.mad_label}). "
        f"Chi-square {b.chi_square:.2f} with 8 degrees of freedom, "
        f"p-value {b.p_value:.4f}. {b.note}"
    )


def _dup_line(result: AnalysisResult) -> str:
    return (
        f"duplicate_fuzzy search: k = {result.dup_k} (most same-amount payments "
        f"in one window), {result.dup_compares} pair compares."
    )


def _measured_markdown() -> list[str]:
    doc = load_measured()
    out = ["## Measured on synthetic data", ""]
    if doc is None:
        return out + ["No measured rates are shipped with this copy.", ""]
    for text in setup_lines(doc):
        out += [text, ""]
    out += ["| " + " | ".join(RATE_HEAD) + " |"]
    out += ["| " + " | ".join("---" for _ in RATE_HEAD) + " |"]
    out += ["| " + " | ".join(row) + " |" for row in rate_rows(doc)]
    return out + [""]


def _measured_html() -> list[str]:
    doc = load_measured()
    out = ["<h2>Measured on synthetic data</h2>"]
    if doc is None:
        return out + ["<p>No measured rates are shipped with this copy.</p>"]
    out += [f"<p>{h(text)}</p>" for text in setup_lines(doc)]
    return out + [scroll_table(RATE_HEAD, rate_rows(doc))]


def markdown(result: AnalysisResult, day: str | None = None) -> str:
    out = ["# ledgercheck analysis", "", NOTICE, "", DISCLAIMER, "", FLAG_NOTE, ""]
    out += _dup_markdown(result)
    out += ["## Other rules", "", RULE_NOTE, ""]
    out += ["| " + " | ".join(RULE_HEAD) + " |"]
    out += ["| " + " | ".join("---" for _ in RULE_HEAD) + " |"]
    out += ["| " + " | ".join(md_cell(c) for c in r) + " |" for r in _rule_rows(result)]
    out += ["", _dup_line(result), ""]
    out += ["## Input", ""] + [f"- {line}" for line in _input_lines(result)] + [""]
    out += _measured_markdown()
    out += ["## Benford first digit", ""]
    if not result.benford:
        out += [
            "SKIP: no amount field in the input. Add an amount column and run again.",
            "",
        ]
    for b in result.benford:
        out += [benford_head(b), ""]
        out += ["| Digit | Count | Share | Expected |", "| --- | --- | --- | --- |"]
        out += [f"| {a} | {c} | {s} | {e} |" for a, c, s, e in _digit_rows(b)]
        out += ["", _benford_tail(b), ""]
    out += ["The items are listed in items_to_check.csv.", ""]
    out += ["---", "", f"{stamp(day or run_date())}. {SITE}", ""]
    return "\n".join(out)


def h(text: str) -> str:
    return html.escape(text, quote=True)


def html_table(
    head: list[str], rows: Sequence[Sequence[str]], right: Sequence[int] = ()
) -> str:
    def cell(tag: str, i: int, text: str) -> str:
        style = ' class="num"' if i in right else ""
        return f"<{tag}{style}>{h(text)}</{tag}>"

    out = ["<table>"]
    out.append("<tr>" + "".join(cell("th", i, c) for i, c in enumerate(head)) + "</tr>")
    for row in rows:
        out.append(
            "<tr>" + "".join(cell("td", i, c) for i, c in enumerate(row)) + "</tr>"
        )
    out.append("</table>")
    return "\n".join(out)


STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#0d1a2b;
font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
line-height:1.5;overflow-wrap:anywhere}
.band{background:#0a1b33;color:#fff;padding:.9rem 1rem}
.band-in{max-width:62rem;margin:0 auto;display:flex;justify-content:space-between;
gap:1rem;flex-wrap:wrap}
.brand{font-family:"Source Serif 4",Georgia,serif;font-size:1.25rem;font-weight:700}
.title{opacity:.85}
main{max-width:62rem;margin:0 auto;padding:0 1rem}
h1,h2{font-family:"Source Serif 4",Georgia,serif;color:#0a1b33;line-height:1.25}
h1{font-size:1.7rem;margin:1.5rem 0 .75rem}
h2{font-size:1.3rem;margin:0 0 .75rem;border-bottom:2px solid #2f5bff;
padding-bottom:.3rem}
section{margin:2rem 0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));
gap:.75rem;margin:0 0 1.5rem}
.stat{background:#f3f6fa;border:1px solid #dbe2ec;border-radius:6px;
padding:.6rem .8rem}
.stat .k{color:#5b6b80;font-size:.8rem}
.stat .v{font-size:1.25rem;font-weight:700;font-variant-numeric:tabular-nums}
.stat.money .v{color:#e5484d}
.muted{color:#5b6b80}
.notes{background:#f3f6fa;border:1px solid #dbe2ec;border-radius:6px;
padding:.4rem .9rem;font-size:.9rem}
.scroll{overflow-x:auto;max-width:100%;border:1px solid #dbe2ec;border-radius:6px;
margin:.5rem 0 1rem}
table{border-collapse:collapse;width:100%;font-size:.9rem;overflow-wrap:normal}
th,td{border-bottom:1px solid #dbe2ec;padding:.35rem .6rem;text-align:left;
vertical-align:top}
th{background:#f3f6fa;color:#0d1a2b;white-space:nowrap}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
footer{max-width:62rem;margin:2rem auto 0;padding:1rem;border-top:1px solid #dbe2ec;
color:#5b6b80;font-size:.8rem}
@media print{
@page{margin:24mm 14mm 20mm;-webkit-print-color-adjust:exact;print-color-adjust:exact;
@top-left{content:"ledgercheck";color:#0a1b33;font:700 11pt Georgia,serif;
vertical-align:middle}
@top-right{content:"Analysis of journal entries and payables";color:#5b6b80;
font:8pt Arial,sans-serif;vertical-align:middle}
@bottom-left{
content:"@@STAMP@@. Items to check, not findings. https://tuzunko.com";
color:#5b6b80;font:7pt Arial,sans-serif}
@bottom-right{content:"Page " counter(page) " of " counter(pages);color:#5b6b80;
font:7pt Arial,sans-serif}}
body{font-size:10pt}
.band,footer{display:none}
main{max-width:none;padding:0}
h1{margin-top:0}
section{margin:0;break-before:page}
section.first{break-before:auto}
.scroll{overflow:visible;border:0}
table{font-size:8pt}
th,td{padding:.2rem .35rem}
td:not(:last-child){white-space:nowrap}
th,.stat,.notes{-webkit-print-color-adjust:exact;print-color-adjust:exact}
thead{display:table-header-group}
tr{break-inside:avoid}
h2,h1{break-after:avoid}
}
"""


def scroll_table(
    head: list[str], rows: Sequence[Sequence[str]], right: Sequence[int] = ()
) -> str:
    """A table inside its own scroll box, with a header row that repeats in print."""

    def cell(tag: str, i: int, text: str) -> str:
        style = ' class="num"' if i in right else ""
        return f"<{tag}{style}>{h(text)}</{tag}>"

    top = "<tr>" + "".join(cell("th", i, c) for i, c in enumerate(head)) + "</tr>"
    body = [
        "<tr>" + "".join(cell("td", i, c) for i, c in enumerate(row)) + "</tr>"
        for row in rows
    ]
    return (
        '<div class="scroll"><table>\n'
        f"<thead>{top}</thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody>\n"
        "</table></div>"
    )


def _period(result: AnalysisResult) -> str:
    if not result.first_date:
        return "not in the input"
    return f"{result.first_date} to {result.last_date}"


def _stat(label: str, value: str, extra: str = "") -> str:
    return (
        f'<div class="stat{extra}"><div class="k">{h(label)}</div>'
        f'<div class="v">{h(value)}</div></div>'
    )


def _summary_html(result: AnalysisResult) -> list[str]:
    rows_read = sum(n for n in result.table_rows.values() if n)
    total = sum(x.amount_cents for x in result.duplicates)
    count = len(result.duplicates)
    stats = [
        _stat("Period", _period(result)),
        _stat("Rows read", f"{rows_read:,}"),
        _stat("Items to check", f"{len(result.flags):,}"),
        _stat("Possible duplicate payments at stake", money(total), " money"),
    ]
    out = [
        '<section class="first">',
        "<h1>Summary</h1>",
        '<div class="stats">' + "".join(stats) + "</div>",
        "<h2>Top five possible duplicate payments</h2>",
    ]
    if count:
        head = ["Amount", "Vendor", "Later paid", "Later invoice", "Rule"]
        rows = [
            [money(x.amount_cents), x.vendor, x.later_date, x.later_invoice, x.rule]
            for x in result.duplicates[:5]
        ]
        out.append(scroll_table(head, rows, (0,)))
        out.append(
            f'<p class="muted">{count} possible duplicate payments in all, '
            "ranked by the amount of the later payment. The full list is in the "
            "next section.</p>"
        )
    else:
        out.append("<p>No possible duplicate payments in this run.</p>")
    notes = [NOTICE, DISCLAIMER, FLAG_NOTE]
    out.append(
        '<div class="notes">' + "".join(f"<p>{h(x)}</p>" for x in notes) + "</div>"
    )
    return out + ["</section>"]


def _dup_section(result: AnalysisResult) -> list[str]:
    out = ["<section>", "<h2>Possible duplicate payments</h2>"]
    skips = _dup_skips(result)
    if len(skips) == len(DUP_RULES):
        return out + [f"<p>{h(x)}</p>" for x in skips] + ["</section>"]
    out += [f"<p>{h(_dup_total(result))}</p>"]
    out += [f"<p>{h(x)}</p>" for x in skips]
    if result.duplicates:
        rows = _dup_rows(result.duplicates)
        out.append(scroll_table(DUP_HEAD, rows, DUP_RIGHT))
    return out + ["</section>"]


def page(result: AnalysisResult, day: str | None = None) -> str:
    body = [
        *_summary_html(result),
        *_dup_section(result),
        "<section>",
        "<h2>Other rules</h2>",
        f"<p>{h(RULE_NOTE)}</p>",
        scroll_table(RULE_HEAD, _rule_rows(result), (1, 2)),
        f"<p>{h(_dup_line(result))}</p>",
        "<h2>Input</h2>",
        "<ul>" + "".join(f"<li>{h(x)}</li>" for x in _input_lines(result)) + "</ul>",
        "</section>",
        "<section>",
        *_measured_html(),
        "</section>",
        "<section>",
        "<h2>Benford first digit</h2>",
    ]
    if not result.benford:
        body.append(
            "<p>SKIP: no amount field in the input. "
            "Add an amount column and run again.</p>"
        )
    for b in result.benford:
        body.append(f"<p>{h(benford_head(b))}</p>")
        head = ["Digit", "Count", "Share", "Expected"]
        body.append(scroll_table(head, _digit_rows(b), (0, 1, 2, 3)))
        body.append(f"<p>{h(_benford_tail(b))}</p>")
    body.append("<p>The items are listed in items_to_check.csv.</p>")
    body.append("</section>")
    top = (
        '<header class="band"><div class="band-in">'
        '<span class="brand">ledgercheck</span>'
        '<span class="title">Analysis of journal entries and payables</span>'
        "</div></header>"
    )
    mark = stamp(day or run_date())
    style = STYLE.replace("@@STAMP@@", mark)
    foot = f"<footer>{h(mark)}. {h(DISCLAIMER)} {SITE}</footer>"
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        "<title>ledgercheck analysis</title>\n"
        f"<style>{style}</style>\n</head>\n<body>\n"
        + top
        + "\n<main>\n"
        + "\n".join(body)
        + "\n</main>\n"
        + foot
        + "\n</body>\n</html>\n"
    )


def check_existing(out: Path, force: bool, names: tuple[str, ...] = FILES) -> None:
    if out.exists() and not out.is_dir():
        raise ValueError(f"{ascii(str(out))} is a file, not a folder")
    found = sorted(p.name for p in out.iterdir()) if out.is_dir() else []
    if not found:
        return
    if not force:
        raise ValueError(
            f"{ascii(str(out))} is not empty, use --force to replace the output files"
        )
    other = [n for n in found if n not in names]
    if other:
        raise ValueError(
            f"{ascii(str(out))} holds files that are not ledgercheck output, "
            f"first one {ascii(other[0][:40])}. Use an empty folder"
        )


def check_out_folder(out: Path, data: Path, force: bool = False) -> None:
    """Refuse a bad output folder before any data is read."""
    out_path, data_path = out.resolve(), data.resolve()
    if out_path == data_path or data_path in out_path.parents:
        raise ValueError(
            f"{ascii(str(out))}: output folder must not be inside the data"
        )
    check_existing(out, force)


def prepare(out: Path, force: bool, names: tuple[str, ...] = FILES) -> None:
    check_existing(out, force, names)
    out.mkdir(parents=True, exist_ok=True)


def write(out: Path, name: str, text: str) -> None:
    temp = out / f".{name}.tmp"
    try:
        with temp.open("w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(temp, out / name)
    finally:
        if temp.exists():
            temp.unlink()


def write_report(out: Path, result: AnalysisResult, force: bool = False) -> None:
    prepare(out, force)
    write(out, "items_to_check.csv", csv_text(result))
    day = run_date()
    write(out, "analysis.md", markdown(result, day))
    write(out, "analysis.html", page(result, day))
    write(out, "README.txt", README)
