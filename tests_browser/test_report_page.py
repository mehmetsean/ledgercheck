"""Browser test for analysis.html at phone and desktop width, and its PDF.

Run: pytest tests_browser/test_report_page.py --no-cov
"""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "examples" / "ledgercheck-seed42-12m" / "analysis.html"


@pytest.fixture(scope="module")
def page() -> Iterator[Any]:
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as p:
        chrome = os.environ.get("LEDGERCHECK_CHROME") or None
        browser = p.chromium.launch(executable_path=chrome)
        pg = browser.new_page()
        pg.goto(REPORT.as_uri())
        yield pg
        browser.close()


@pytest.mark.parametrize("width", [390, 1366])
def test_page_has_no_horizontal_scroll(page: Any, width: int) -> None:
    page.set_viewport_size({"width": width, "height": 900})
    extra = page.evaluate(
        "document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )
    assert extra <= 0


def test_wide_table_scrolls_inside_its_own_box(page: Any) -> None:
    page.set_viewport_size({"width": 390, "height": 900})
    wide = page.evaluate(
        "[...document.querySelectorAll('.scroll')]"
        ".some(b => b.scrollWidth > b.clientWidth)"
    )
    assert wide


@pytest.mark.parametrize("paper", ["A4", "Letter"])
def test_pdf_has_several_pages(page: Any, paper: str) -> None:
    pdf = page.pdf(format=paper, prefer_css_page_size=False)
    assert pdf.startswith(b"%PDF")
    assert pdf.count(b"/Type /Page\n") + pdf.count(b"/Type /Page ") >= 4
