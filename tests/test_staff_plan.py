"""The budget tool's reference (staff_plan.py): hand-worked cases, and the promises its page makes."""
import json

import pytest

import build_tool
import config as C
import employer_cost as E
import model
import staff_plan as P

RULES = build_tool.rules()
YEAR = {"start": [2026, 1], "snapshot": 0, "overrides": {}, "cost_per_hire": {"IT": 4000}, "bonus_follows": True}
STILL = {"rate": 0.0, "rates": {}, "replace": 1.0, "lag": 2}
EMPTY = {"raises": [], "hires": [], "changes": {}, "freeze": 0, "turnover": STILL}
ANNA = {"id": "A", "country": "IT", "department": "Sales", "level": "L3", "fte": 1.0, "base": 40_000.0, "bonus": 2_000.0,
        "other": 600.0, "start": None, "end": None}


def months(result, country="IT", department="Sales", key="cost"):
    return [m[key] for m in result["cells"][(country, department)]]


def test_one_person_for_a_year_costs_what_the_employer_cost_rules_say():
    got = P.total(P.run([ANNA], EMPTY, YEAR, RULES))
    assert got == pytest.approx(E.total("IT", 42_000, 40_000) + 600)


@pytest.mark.parametrize("country", E.COUNTRIES)
def test_on_costs_are_the_model_s(country):
    for gross in (12_000, 65_000, 90_000, 180_000):
        assert P.on_costs(country, gross, gross * 0.9, RULES["2026"]) == pytest.approx(
            sum(E.items(country, gross, gross * 0.9).values()))


def test_a_raise_starts_in_its_month_and_moves_the_bonus():
    plan = {**EMPTY, "raises": [{"on": True, "country": "IT", "department": "", "level": "", "kind": "pct",
                                 "value": 0.10, "month": 7}]}
    m = months(P.run([ANNA], plan, YEAR, RULES))
    assert m[5] == pytest.approx((E.total("IT", 42_000, 40_000) + 600) / 12)
    assert m[6] == pytest.approx((E.total("IT", 46_200, 44_000) + 600) / 12)
    assert P.run([ANNA], {**plan, "raises": [{**plan["raises"][0], "country": "PL"}]}, YEAR, RULES) \
        == P.run([ANNA], EMPTY, YEAR, RULES)


def test_what_the_staff_list_already_contains_is_not_counted_twice():
    raise_ = {"on": True, "country": "", "department": "", "level": "", "kind": "pct", "value": 0.10, "month": 3}
    hire = {"on": True, "country": "IT", "department": "Sales", "role": "", "count": 1, "fte": 1.0, "base": 30_000,
            "bonus": 0, "month": 3}
    plan = {**EMPTY, "raises": [raise_], "hires": [hire]}
    late = {**YEAR, "snapshot": 3}
    assert P.run([ANNA], plan, late, RULES) == P.run([ANNA], EMPTY, late, RULES)


def test_a_new_salary_agreed_for_one_person_is_the_last_word_of_its_month():
    plan = {**EMPTY, "raises": [{"on": True, "country": "", "department": "", "level": "", "kind": "pct", "value": 0.1,
                                 "month": 4}], "changes": {"A": {"salary": 50_000, "month": 4}}}
    assert [P.salary(ANNA, m, plan, 0) for m in (3, 4, 12)] == [40_000, 50_000, 50_000]


def test_days_count_in_the_months_someone_joins_and_leaves():
    assert P.presence("2026-04-16", None, 2026, 4) == (0.5, 1)
    assert P.presence(None, "2026-04-15", 2026, 4) == (0.5, 0)
    assert P.presence(None, "2026-04-30", 2026, 4) == (1.0, 1)
    assert P.presence("2026-05-01", None, 2026, 4) == (0, 0)


def test_leavers_are_replaced_after_the_time_to_hire_and_never_in_a_freeze():
    t = P.turnover(0.12, {"replace": 1.0, "lag": 2, "freeze": 6}, 0)
    assert t[0]["left"] == pytest.approx(0.01) and t[0]["back"] == t[1]["back"] == 0
    assert t[2]["back"] == pytest.approx(t[0]["left"])
    assert [x["back"] for x in t[5:]] == [0] * 7


def test_each_month_follows_the_rules_of_its_calendar_year():
    rich = {**ANNA, "country": "DE", "base": 120_000.0, "bonus": 0.0, "other": 0.0}
    m = months(P.run([rich], EMPTY, {**YEAR, "start": [2026, 7]}, RULES), "DE")
    assert m[0] == pytest.approx(E.total("DE", 120_000) / 12)
    assert m[6] > m[5]      # the ceilings go up in January 2027


def test_a_month_is_closed_only_when_every_department_has_its_figure():
    two = [ANNA, {**ANNA, "id": "B", "department": "Tech"}]
    r = P.run(two, EMPTY, YEAR, RULES)
    none = [None] * 10
    half = P.with_actuals(r, {"Sales": [5000, 5000, *none], "Tech": [4000, None, *none]})
    assert half["closed"] == 1 and half["rows"]["Sales"][0] == 5000 and half["rows"]["Sales"][1] != 5000
    assert P.with_actuals(r, {})["closed"] == 0
    # a department that opens in June has nothing to report before
    late = {"cells": {**r["cells"], ("IT", "Lab"): [{"cost": 0.0 if m < 5 else 900.0} for m in range(12)]}}
    assert P.with_actuals(late, {"Sales": [5000] * 12, "Tech": [4000] * 12})["closed"] == 5


def test_the_sample_starts_from_the_memo_s_payroll(out):
    """The page and the memo price the same people: the opening run-rate matches to the euro."""
    r = out["roster"]
    now = r[model.active(r, model.CLOSING)]["loaded_cost"].sum()
    people = [{"id": x.employee_id, "country": x.country, "department": x.department, "level": x.level, "fte": x.fte,
               "base": x.base_salary, "bonus": x.bonus, "other": 0, "start": None, "end": None}
              for x in build_tool.sample_staff(r).itertuples()]
    sample = build_tool.sample_plan(out)
    start = P.bridge(people, sample, {**YEAR, "start": [2026, 7], "cost_per_hire": C.COST_PER_HIRE}, RULES)
    assert start[0][1] == pytest.approx(now, abs=30)


def test_files_and_cases_are_current(out, tmp_path, monkeypatch):
    assert json.loads((build_tool.WEB / "tool.json").read_text(encoding="utf-8")) == json.loads(json.dumps(build_tool.tool(out)))
    committed = build_tool.VECTORS.read_text(encoding="utf-8")
    monkeypatch.setattr(build_tool, "VECTORS", tmp_path / "v.json")
    build_tool.write_vectors(out)
    assert (tmp_path / "v.json").read_text(encoding="utf-8") == committed
