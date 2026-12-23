"""The pages in web/: the simulator's inputs come from the model, its JavaScript is checked against cases computed here, and the
page keeps its promise that nothing leaves the computer."""
import json
import re

import build_tool
import build_web
import config as C

WEB = C.ROOT / "web"


def test_inputs_come_from_the_model(out):
    assert json.loads((WEB / "fy2027" / "inputs.json").read_text(encoding="utf-8")) == json.loads(
        json.dumps({"cfg": build_web.cfg(), "sample": build_web.sample(out)}))


def test_javascript_cases_are_current(out, tmp_path, monkeypatch):
    committed = build_web.VECTORS.read_text(encoding="utf-8")
    monkeypatch.setattr(build_web, "VECTORS", tmp_path / "v.json")
    build_web.write_vectors(out)
    assert (tmp_path / "v.json").read_text(encoding="utf-8") == committed


def test_settings_are_restored_after_a_case():
    before = dict(C.MERIT), C.TIME_TO_HIRE
    with build_web.settings(MERIT={"IT": 0.0, "PL": 0.0}, TIME_TO_HIRE=6):
        assert C.TIME_TO_HIRE == 6
    assert (dict(C.MERIT), C.TIME_TO_HIRE) == before


def test_the_tools_files_are_current(out, tmp_path, monkeypatch):
    before = {p: p.read_bytes() for p in [*(WEB / n for n in (
        "tool.json", "sample_staff.csv", "template_roster.csv", "template_actuals.csv")), build_tool.VECTORS]}
    build_tool.main(out)
    assert [p.name for p, b in before.items() if p.read_bytes() != b] == []


def _keys(page):
    return set(re.findall(r'data-i18n="(\w+)"', page)) | {
        k for a in re.findall(r'data-i18n-attr="([^"]+)"', page) for k in re.findall(r":(\w+)", a)}


def test_every_text_in_both_languages():
    for page, texts in (("index.html", "text.js"), ("fy2027/index.html", "fy2027/app.js")):
        words = (WEB / texts).read_text(encoding="utf-8")
        keys = _keys((WEB / page).read_text(encoding="utf-8"))
        assert [k for k in sorted(keys) if len(re.findall(rf"\b{k}: \"", words)) < 2] == [], page
    words = (WEB / "text.js").read_text(encoding="utf-8")
    used = {k for p in [WEB / "app.js", *(WEB / "ws").glob("*.js")] for k in re.findall(
        r'\bt\("(\w+)"', p.read_text(encoding="utf-8"))}
    assert [k for k in sorted(used) if len(re.findall(rf"\b{k}: \"", words)) != 2] == []


def test_the_sample_company_is_as_big_as_the_page_says():
    people = len((WEB / "sample_staff.csv").read_text(encoding="utf-8").splitlines()) - 1
    words = (WEB / "text.js").read_text(encoding="utf-8")
    assert f"{people:,} people" in words and f"{people:,}".replace(",", ".") + " persone" in words


def test_the_offline_copy_holds_every_file_of_the_tool():
    listed = set(re.findall(r'"([\w./-]+\.\w+)"', (WEB / "sw.js").read_text(encoding="utf-8")))
    files = {p.relative_to(WEB).as_posix() for p in WEB.rglob("*.*") if p.suffix in (
        ".js", ".css", ".json", ".csv", ".svg", ".woff2", ".webmanifest")}
    assert files - {f for f in files if f.startswith("fy2027/")} - {"sw.js"} <= listed
    assert [f for f in listed if not (WEB / f).exists()] == []


def test_the_page_loads_nothing_from_outside():
    for name in ("index.html", "fy2027/index.html"):
        page = (WEB / name).read_text(encoding="utf-8")
        assert not re.search(r'(src|href)="https?://(?!github\.com/D0M3N1C0X/)', page)
    assert "connect-src 'self'" in (WEB / "index.html").read_text(encoding="utf-8")
    for js in WEB.rglob("*.js"):
        text = js.read_text(encoding="utf-8")
        assert "goatcounter" not in text.lower()
        assert not re.search(r"fetch\(\s*[\"'`]https?:", text), js.name
