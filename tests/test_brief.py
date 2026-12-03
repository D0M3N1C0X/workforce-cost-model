"""The one-page brief: rendered from the current HTML, one page, rebuilt byte for byte, and quoting the memo."""
import hashlib
import re

import build_brief
import build_memo as B
import cash
import config as C

DELIV = C.ROOT / "deliverables"


def test_pdf_was_rendered_from_the_current_brief():
    recorded = (DELIV / "brief.pdf.sha256").read_text().split()[0]
    assert recorded == hashlib.sha256((DELIV / "brief.html").read_bytes()).hexdigest(), (
        "deliverables/brief.html changed: run python tools/render_brief.py")


def test_pdf_is_one_page():
    pdf = (DELIV / "brief.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page(?!s)", pdf)) == 1


def test_brief_is_rebuilt_byte_for_byte(out):
    before = (DELIV / "brief.html").read_text(encoding="utf-8")
    try:
        assert build_brief.build(out) == before
    finally:
        (DELIV / "brief.html").write_text(before, encoding="utf-8")


def test_brief_carries_the_memo_figures(out):
    page = (DELIV / "brief.html").read_text(encoding="utf-8")
    memo = (C.REPORTS / "cfo_memo.md").read_text(encoding="utf-8")
    f = B.facts(out)
    cs = cash.summary(cash.monthly(out))
    for x in (f["base"]["fy27_cost"], f["equity"]["fy27_cost"], f["base"]["fy26_cost"], cs["peak_cash"],
              cs["max_ahead"], f["os_all"]["outlook_payroll"]):
        figure = B.m(x)
        assert figure in page and figure in memo, figure
