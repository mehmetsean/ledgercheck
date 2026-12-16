"""The branded analysis.html: summary first, print rules, no outside URLs."""

import re

from ledgercheck import report
from ledgercheck.analyze import AnalysisResult, DuplicateItem
from ledgercheck.models import Flag
from ledgercheck.rules import RULES

LICENSE_URL = "https://www.linkedin.com/in/mstuzunkan"


def item(cents: int, vendor: str = "Acme") -> DuplicateItem:
    return DuplicateItem(
        "duplicate_exact",
        vendor,
        "2025-01-02",
        "2025-01-09",
        "A1",
        "A1",
        cents,
        cents,
        "same invoice",
        f"P{cents}",
    )


def result(dups: list[DuplicateItem], flags: list[Flag] | None = None):
    return AnalysisResult(
        flags=flags or [],
        counts={r: 0 for r in RULES},
        skips={},
        benford=[],
        table_rows={"journal_lines": 1200, "ap_invoices": 30, "vendors": None},
        dup_k=1,
        dup_compares=2,
        duplicates=dups,
        first_date="2025-01-01",
        last_date="2025-12-31",
    )


def test_summary_comes_first_with_the_four_numbers() -> None:
    flags = [Flag("weekend_posting", "journal_lines", "u", ("r",), "x")]
    text = report.page(result([item(500_00), item(900_00)], flags))
    first = text.index("<h1>Summary</h1>")
    assert first < text.index("Possible duplicate payments</h2>")
    assert text.index("<main>") < first
    assert "2025-01-01 to 2025-12-31" in text
    assert "1,230" in text
    assert ">1</div>" in text
    assert "1,400.00" in text


def test_top_five_are_the_five_largest() -> None:
    dups = [item(c * 100_00, f"Vendor{c}") for c in (9, 8, 7, 6, 5, 4, 3)]
    text = report.page(result(dups))
    top = text.split("Top five possible duplicate payments")[1].split("</section>")[0]
    for c in (9, 8, 7, 6, 5):
        assert f"Vendor{c}" in top
    assert "Vendor4" not in top and "Vendor3" not in top


def test_no_duplicates_says_so() -> None:
    text = report.page(result([]))
    assert "No possible duplicate payments in this run." in text


def test_each_section_starts_a_print_page_and_wide_tables_scroll() -> None:
    text = report.page(result([item(100_00)]))
    assert "@page" in text and "break-before:page" in text
    assert "thead{display:table-header-group}" in text
    assert text.count("<section") >= 5
    assert text.count('<div class="scroll"><table>') == text.count("</table></div>")
    assert "overflow-x:auto" in text


def test_header_and_footer_follow_the_report_look() -> None:
    text = report.page(result([]))
    assert "#0a1b33" in text and "#2f5bff" in text
    assert '<span class="brand">ledgercheck</span>' in text
    assert "<footer>" in text and report.DISCLAIMER in text
    assert "https://tuzunko.com</footer>" in text


def test_no_outside_url_except_the_site_and_the_license_notice() -> None:
    text = report.page(result([item(100_00)]))
    found = set(re.findall(r"https?://[^\s\"'<>)]+", text))
    assert found == {"https://tuzunko.com", LICENSE_URL}
    for word in ("src=", "href=", "<link", "<script", "@import", "url("):
        assert word not in text
