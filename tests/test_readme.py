"""The figures quoted in the README and in docs/method.md are the ones the model produces."""
from pathlib import Path

import build_memo as B
import build_workbook
import cash
import config as C
import model
import pay_review
import public_data

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
METHOD = (ROOT / "docs" / "method.md").read_text(encoding="utf-8")


def test_readme_quotes_current_figures(out, tmp_path):
    f = B.facts(out)
    ve, base, freeze, high, equity = f["ve"], f["base"], f["freeze"], f["high"], f["equity"]
    r = out["roster"]
    snap = r[model.active(r, model.CLOSING)]
    per_fte = {c: g["loaded_cost"].sum() / g["fte"].sum() for c, g in snap.groupby("country")}
    full_year = sum(model.remediation_cost(r, c) for c in C.ENTITIES)
    cs = cash.summary(cash.monthly(out))
    n_checks = len(build_workbook.build(out, tmp_path / "m.xlsx").checks)
    expected = [
        f"FY2026 closed {B.m(ve['variance'].sum())} ({B.pct(ve['variance'].sum() / ve['budget_cost'].sum())}) "
        f"over budget, at {B.m(base['fy26_cost'])}",
        f"{base['fy26_fte']:,.0f} FTE on average",
        f"added {B.m(ve['volume'].sum())}",
        f"€{per_fte['DE']:,.0f} per FTE in Munich, €{per_fte['IT']:,.0f} in Milan, €{per_fte['ES']:,.0f} in Barcelona "
        f"and €{per_fte['PL']:,.0f} in Kraków",
        f"{f['de_above']} German employees earn above the health and care ceiling",
        f"{f['es_above']} Spanish ones above the maximum base",
        f"{f['above_cap']} Polish ones above the ZUS cap",
        f"FY2027 costs {B.m(base['fy27_cost'])} in the base case ({B.signed(base['fy27_cost'] / base['fy26_cost'] - 1)})",
        f"cuts it to {B.m(freeze['fy27_cost'])}",
        f"{base['closing_fte'] - freeze['closing_fte']:,.0f} fewer FTE",
        f"recruitment cost to {B.m(high['fy27_hiring_cost'], 2)}",
        f"adds {B.m(equity['fy27_remediation'], 2)}** to FY2027 and {B.m(full_year, 2)} a year after",
        f"reconciled on {n_checks} checks",
        f"add {B.m(f['cost']['fy27_cost'] - base['fy27_cost'], 2)}**, to {B.m(f['cost']['fy27_cost'])}",
        f"alone adds {B.m(f['fx_pl'], 2)}",
        f"heading for {B.m(f['os_all']['outlook_payroll'])}, {B.m(f['os_all']['variance'], 2)} over budget",
        f"{f['fte_gap']:,.0f} fewer FTE than planned save {B.m(-f['os_all']['volume'], 2)}",
        f"a higher cost per FTE adds {B.m(f['os_all']['rate'], 2)}",
        f"takes {f['plan_monthly']:,.0f} hires a month from",
        f"adds {B.m(f['os_all']['plan_vs_outlook'], 2)} to the outlook's payroll",
        f"pays {B.m(cs['peak_cash'])}\nagainst {B.m(cs['by_month'].loc[cash.BONUS_MONTH, 'accrual'])} accrued",
        f"cash runs {B.m(cs['max_ahead'])} ahead of the P&L",
    ]
    pr = pay_review.run(r)
    people, ent = pr["population"], pr["by_country"]
    below_after = (ent["below_090_after"] * ent["employees"]).sum() / ent["employees"].sum()
    expected += [
        f"for {B.k(ent['loaded_matrix'].sum() - ent['loaded_flat'].sum())} a year more",
        f"falls from {B.pct((people['compa_ratio'] < pay_review.BELOW).mean())} to {B.pct(below_after)}",
        f"still get {pr['diff_matrix']:.2f} times the rise of a 3",
        f"It closes {B.pct(pr['closed'])} of the gender gap",
        f"the same matrix closes {B.pct(pr['placebo_median'])}",
    ]
    pub = public_data.run()
    pg, jr = pub["pay"], pub["joint"]
    expected += [
        f"{pub['oncosts'].loc['DE', 'gap'] * 100:.1f} points below in Germany",
        f"wages rose {B.pct(pg.loc['PL', 'market'])} in Poland over the last four quarters against a "
        f"{B.pct(pg.loc['PL', 'merit'])} review",
        f"Matching all four markets from January costs {B.ms(jr['to_market'], 2)}, and between {B.ms(jr['low'], 2)} "
        f"and {B.ms(jr['high'], 2)} in nine years out of ten",
    ]
    missing = [e for e in expected if e not in README]
    assert not missing, f"README is out of date: {missing}"
    assert f"{n_checks} checks" in METHOD, "docs/method.md quotes a stale number of checks"


def test_scenario_months_in_the_docs_match_the_settings():
    months = model.month_ends(C.FY2027_START)
    freeze = next(s[4] for s in C.SCENARIOS if s[0] == "Hiring freeze")
    equity = next(s[5] for s in C.SCENARIOS if s[0] == "Pay equity first")
    assert f"from {months[freeze - 1]:%B %Y}" in METHOD
    assert f"from {months[equity - 1]:%B %Y}" in METHOD
    assert f"freeze from {months[freeze - 1]:%B}" in README
    assert f"from {months[equity - 1]:%B %Y} adds" in README
