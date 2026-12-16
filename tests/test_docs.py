import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAQ = (ROOT / "docs/faq.md").read_text("utf-8")
README = (ROOT / "README.md").read_text("utf-8")


def pieces(node: ast.AST) -> list[str]:
    found = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            found.append(sub.value)
    return found


def io_messages() -> list[str]:
    tree = ast.parse((ROOT / "src/ledgercheck/io.py").read_text("utf-8"))
    nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Raise)]
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == "_fail":
            nodes.append(n)
    out = []
    for node in nodes:
        for text in pieces(node):
            text = text.strip()
            if len(text) >= 4 and any(c.isalpha() for c in text):
                out.append(text)
    return out


def test_every_io_error_message_is_in_the_faq() -> None:
    messages = io_messages()
    assert len(messages) > 10
    missing = [m for m in messages if m not in FAQ]
    assert missing == []


def test_faq_has_ten_numbered_errors() -> None:
    heads = [ln for ln in FAQ.splitlines() if ln.startswith("### ")]
    assert len(heads) == 10


def test_guide_and_faq_are_linked_from_the_readme() -> None:
    assert "docs/guide.md" in README
    assert "docs/faq.md" in README
    assert (ROOT / "docs/guide.md").is_file()


def test_comparison_section_names_dates_and_limits() -> None:
    section = README.split("## Compared with", 1)[1].split("## Who it is for", 1)[0]
    assert "2026-12-16" in section
    assert "not confirmed" in section
    assert "synthetic data only" in section
    for url in ("auditecsolutions.com", "oversight.com", "appzen.com"):
        assert url in section
