"""Run every rule on one ledger and collect the results."""

from collections import Counter
from dataclasses import dataclass, field

from .benford import BenfordResult, benford_first_digit
from .duplicates import find_duplicates
from .models import Flag, Ledger, Settings
from .rules import (
    RULES,
    group_entries,
    run_rules,
    shared_number_count,
    skip_reasons,
    unnumbered_count,
)

DUPLICATE_RULES = ("duplicate_exact", "duplicate_fuzzy")


@dataclass(frozen=True)
class DuplicateItem:
    """One possible duplicate payment. amount_cents is the later payment."""

    rule: str
    vendor: str
    earlier_date: str
    later_date: str
    earlier_invoice: str
    later_invoice: str
    earlier_cents: int
    amount_cents: int
    reason: str
    later_id: str


@dataclass(frozen=True)
class AnalysisResult:
    flags: list[Flag]
    counts: dict[str, int]
    skips: dict[str, str]
    benford: list[BenfordResult]
    table_rows: dict[str, int | None]
    dup_k: int
    dup_compares: int
    unnumbered_ids: int = 0
    shared_numbers: int = 0
    duplicates: list[DuplicateItem] = field(default_factory=list)
    rule_cents: dict[str, int | None] = field(default_factory=dict)
    first_date: str = ""
    last_date: str = ""


def _duplicate_items(ledger: Ledger, flags: list[Flag]) -> list[DuplicateItem]:
    payments = {p.payment_id: p for p in ledger.payments or ()}
    numbers = {i.invoice_id: i.invoice_number for i in ledger.invoices or ()}
    names = {v.vendor_id: v.vendor_name for v in ledger.vendors or ()}
    out = []
    for f in flags:
        if f.rule not in DUPLICATE_RULES or len(f.row_ids) < 2:
            continue
        later, earlier = payments[f.row_ids[0]], payments[f.row_ids[1]]
        vendor = names.get(later.vendor_id) or later.vendor_id
        out.append(
            DuplicateItem(
                f.rule,
                vendor,
                earlier.payment_date.isoformat(),
                later.payment_date.isoformat(),
                numbers.get(earlier.invoice_id, ""),
                numbers.get(later.invoice_id, ""),
                earlier.amount_cents,
                later.amount_cents,
                f.reason,
                later.payment_id,
            )
        )
    return sorted(out, key=lambda x: (-x.amount_cents, x.later_date, x.later_id))


def _rule_cents(ledger: Ledger, flags: list[Flag]) -> dict[str, int | None]:
    """Dollars each rule touches, in cents. None when a rule has no amount."""
    debit = {x.line_id: x.debit_cents for x in ledger.journal_lines or ()}
    invoice = {x.invoice_id: x.amount_cents for x in ledger.invoices or ()}
    payment = {x.payment_id: x.amount_cents for x in ledger.payments or ()}
    out: dict[str, int | None] = {}
    for rule in RULES:
        if rule == "benford_first_digit":
            continue
        out[rule] = None if rule == "entry_number_gap" else 0
    for f in flags:
        if f.rule == "entry_number_gap":
            continue
        if f.rule in DUPLICATE_RULES:
            out[f.rule] = (out[f.rule] or 0) + payment[f.row_ids[0]]
        elif f.table == "ap_invoices":
            out[f.rule] = (out[f.rule] or 0) + sum(invoice[i] for i in f.row_ids)
        else:
            out[f.rule] = (out[f.rule] or 0) + sum(debit[i] for i in f.row_ids)
    return out


def _benford(ledger: Ledger) -> list[BenfordResult]:
    out = []
    if ledger.invoices is not None:
        values = [x.amount_cents for x in ledger.invoices]
        out.append(benford_first_digit(values, "ap_invoices.amount_cents"))
    if ledger.payments is not None:
        values = [x.amount_cents for x in ledger.payments]
        out.append(benford_first_digit(values, "ap_payments.amount_cents"))
    if ledger.journal_lines is not None:
        values = [x.debit_cents for x in ledger.journal_lines]
        out.append(benford_first_digit(values, "journal_lines.debit_cents"))
    return out


def _date_range(ledger: Ledger) -> tuple[str, str]:
    days = [x.posting_date for x in ledger.journal_lines or ()]
    days += [x.invoice_date for x in ledger.invoices or ()]
    days += [x.payment_date for x in ledger.payments or ()]
    if not days:
        return "", ""
    return min(days).isoformat(), max(days).isoformat()


def analyze(ledger: Ledger, settings: Settings) -> AnalysisResult:
    flags = run_rules(ledger, settings)
    dup = find_duplicates(ledger, settings.duplicates)
    flags = sorted(flags + dup.flags, key=lambda f: (RULES.index(f.rule), f.unit_id))
    counted = Counter(f.rule for f in flags)
    counts = {rule: counted[rule] for rule in RULES if rule != "benford_first_digit"}
    tables = {
        "journal_lines": ledger.journal_lines,
        "ap_invoices": ledger.invoices,
        "ap_payments": ledger.payments,
        "vendors": ledger.vendors,
    }
    unnumbered = shared = 0
    if ledger.journal_lines is not None:
        entries = group_entries(ledger.journal_lines)
        unnumbered = unnumbered_count(entries)
        shared = shared_number_count(entries)
    rows = {name: None if t is None else len(t) for name, t in tables.items()}
    first, last = _date_range(ledger)
    return AnalysisResult(
        flags=flags,
        counts=counts,
        skips=skip_reasons(ledger),
        benford=_benford(ledger),
        table_rows=rows,
        dup_k=dup.k,
        dup_compares=dup.compares,
        unnumbered_ids=unnumbered,
        shared_numbers=shared,
        duplicates=_duplicate_items(ledger, flags),
        rule_cents=_rule_cents(ledger, flags),
        first_date=first,
        last_date=last,
    )
