"""
Writes what the budget tool needs (web/tool.json, web/sample_staff.csv, the two templates) and the cases its
JavaScript is checked against (tests/fixtures/plan_vectors.json), each computed by staff_plan.py.
"""
import json
import random

import pandas as pd

import config as C
import model
import staff_plan as P

WEB = C.ROOT / "web"
VECTORS = C.ROOT / "tests" / "fixtures" / "plan_vectors.json"
# The rates that depend on the employer, not on the law: the tool asks for them, starting from these.
OWN_RATES = {"IT": ["IT_IVS", "IT_OTHER"], "PL": ["PL_ACCIDENT", "PPK_PARTICIPATION"],
             "DE": ["DE_HEALTH_EXTRA", "DE_U2", "DE_ACCIDENT"], "ES": ["ES_UNEMPLOYMENT", "ES_ACCIDENT"]}
FREEZE_MONTH = 5     # the sample's second scenario: no hires after the closed months


def rules() -> dict:
    keep = ("TFR_DIVISOR", "EUR_PLN", "PPK_PARTICIPATION")
    base = {k: getattr(C, k) for k in sorted(dir(C)) if k in keep or
            (k[:3] in ("IT_", "PL_", "DE_", "ES_") and k not in ("IT_MASSIMALE", "PL_MIN_WAGE_PLN"))}
    return {"2026": base, "2027": {**base, **C.CHANGES_2027}}


def sample_staff(r: pd.DataFrame) -> pd.DataFrame:
    """Velatura's staff at 30 June 2026, as an employer would export it: pseudonymous ids, no other personal data."""
    s = r[model.active(r, model.CLOSING)]
    return pd.DataFrame({"employee_id": s["employee_id"], "country": s["country"], "department": s["department"],
                         "level": s["job_level"], "hire_date": s["hire_date"].dt.strftime("%Y-%m-%d"), "fte": s["fte"],
                         "base_salary": s["salary"], "bonus": s["bonus"].round(2)})


def sample_plan(out: dict) -> dict:
    """The model's FY2027 assumptions as a list of decisions: the growth plan as hires in September, the January pay
    review by country, last year's attrition by department."""
    staff = sample_staff(out["roster"])
    hires = []
    for (country, dept), g in staff.groupby(["country", "department"]):
        n = round(C.FORECAST_GROWTH[dept] * g["fte"].sum())
        if n:
            hires.append({"on": True, "country": country, "department": dept, "role": "", "count": n, "fte": 1.0,
                          "base": round(g["base_salary"].mean() / 100) * 100, "bonus": 0, "month": 3})
    a = out["attrition"].merge(out["actuals"].groupby(["country", "department"])["fte"].mean().rename("f").reset_index())
    rates = {d: round((g["rate"] * g["f"]).sum() / g["f"].sum(), 3) for d, g in a.groupby("department")}
    whole = round((a["rate"] * a["f"]).sum() / a["f"].sum(), 3)
    raises = [{"on": True, "country": c, "department": "", "level": "", "kind": "pct", "value": v,
               "month": C.MERIT_MONTH} for c, v in C.MERIT.items()]
    return {"raises": raises, "hires": hires, "changes": {}, "freeze": 0,
            "turnover": {"rate": whole, "rates": rates, "replace": C.SCENARIOS[0][2], "lag": C.TIME_TO_HIRE}}


def tool(out: dict) -> dict:
    ytd = out["ytd"].groupby(["department", "month"])["cost"].sum()
    return {"rules": rules(), "it_cap": C.IT_MASSIMALE, "own_rates": OWN_RATES, "client": C.CLIENT_DEFAULTS,
            "sample": {"start": [C.FY2027_START.year, C.FY2027_START.month], "plan": sample_plan(out),
                       "freeze": FREEZE_MONTH,
                       "actuals": {d: [round(float(ytd[(d, m)]), 2) if m <= C.YTD_MONTHS else None
                                       for m in range(1, C.MONTHS + 1)] for d in C.DEPARTMENTS}}}


def _case(rng: random.Random, people: list[dict]) -> dict:
    """A random employer: dates, contracts, raises, hires, turnover, own rates and a country with a flat rate."""
    start = rng.choice([[2026, 1], [2026, 7], [2027, 1], [2027, 4], [2028, 1]])
    snap = rng.choice([0, 0, 3, 7])
    staff = []
    for p in rng.sample(people, 60):
        q = dict(p, other=rng.choice([0, 0, 1200.5]), start=None, end=None)
        y, m = P.month_of(tuple(start), rng.randint(1, 12))
        if rng.random() < 0.15:
            q["start"] = f"{y}-{m:02d}-{rng.randint(1, 28):02d}"
        elif rng.random() < 0.2:
            q["end"] = f"{y}-{m:02d}-{rng.choice([1, 15, 28]):02d}"
        if rng.random() < 0.1:
            q["country"] = "FR"
        q["base"] *= rng.choice([1, 1, 1, 2.5, 5])
        staff.append(q)
    raises = [{"on": rng.random() < 0.9, "country": rng.choice(["", "", "IT", "PL"]),
               "department": rng.choice(["", "", "Tech", "Sales"]), "level": rng.choice(["", "", "L3"]),
               "kind": k, "value": v, "month": rng.randint(1, 12)}
              for k, v in [("pct", 0.03), ("pct", 0.015), ("eur", 900)]]
    hires = [{"on": rng.random() < 0.9, "country": rng.choice(["IT", "PL", "DE", "ES", "FR"]),
              "department": rng.choice(["Tech", "Legal"]), "role": "x", "count": rng.randint(1, 4),
              "fte": rng.choice([1.0, 0.5]), "base": rng.choice([28_000, 75_000, 160_000]), "bonus": rng.choice([0, 4000]),
              "month": rng.randint(1, 12)} for _ in range(4)]
    changes = {}
    for p in rng.sample(staff, 6):
        y, m = P.month_of(tuple(start), rng.randint(1, 12))
        changes[p["id"]] = rng.choice([{"salary": p["base"] * 1.12, "month": rng.randint(1, 12)},
                                       {"end": f"{y}-{m:02d}-20"}, {"end": "stay"},
                                       {"salary": 50_000, "month": 5, "end": f"{y}-{m:02d}-28"}])
    plan = {"raises": raises, "hires": hires, "changes": changes, "freeze": rng.choice([0, 0, 1, 6]),
            "turnover": {"rate": rng.choice([0.0, 0.12, 0.3]), "rates": rng.choice([{}, {"Tech": 0.25, "HR": 0.0}]),
                         "replace": rng.choice([0.0, 0.7, 1.0]), "lag": rng.choice([1, 2, 5])}}
    year = {"start": start, "snapshot": snap, "bonus_follows": rng.random() < 0.7,
            "cost_per_hire": {"IT": 4000, "PL": 2500},
            "overrides": {"FLAT": {"FR": 0.42}, **rng.choice([{}, {"IT_OTHER": 0.081, "IT_CAP": C.IT_MASSIMALE},
                                                             {"EUR_PLN": 4.1, "DE_ACCIDENT": 0.02}])}}
    actuals = rng.choice([{}, {d: [1000.5 * (m + 1) if m < 3 else None for m in range(12)]
                               for d in [*C.DEPARTMENTS, "Legal"]}])
    return {"people": staff, "plan": plan, "year": year, "actuals": actuals}


def _solve(case: dict) -> dict:
    res = P.run(case["people"], case["plan"], case["year"], rules())
    fields = ["cost", "fte", "heads", "left", "hired", "recruiting"]
    return {"cells": [[c, d, [[m[f] for f in fields] for m in months]] for (c, d), months in res["cells"].items()],
            "outlook": P.with_actuals(res, case["actuals"]),
            "bridge": P.bridge(case["people"], case["plan"], case["year"], rules())}


def write_vectors(out: dict, n: int = 20, seed: int = 27) -> int:
    rng = random.Random(seed)
    r = out["roster"]
    people = [{"id": x.employee_id, "country": x.country, "department": x.department, "level": x.job_level,
               "fte": x.fte, "base": float(x.salary), "bonus": round(x.bonus, 2)}
              for x in r[model.active(r, model.CLOSING)].itertuples()]
    cases = []
    for _ in range(n):
        c = _case(rng, people)
        cases.append({**c, "expect": _solve(c)})
    VECTORS.write_text(json.dumps({"rules": rules(), "cases": cases}, ensure_ascii=False, separators=(",", ":")) + "\n",
                       encoding="utf-8")
    return n


def write_inputs(out: dict) -> None:
    (WEB / "tool.json").write_text(json.dumps(tool(out), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sample_staff(out["roster"]).to_csv(WEB / "sample_staff.csv", index=False, lineterminator="\n")
    pd.DataFrame([["E001", "IT", "Sales", "L3", "2019-03-01", "", 1.0, 42000, 3000, 1200],
                  ["E002", "IT", "Operations", "L2", "2025-09-15", "2027-06-30", 0.8, 29500, 0, 0],
                  ["E003", "ES", "Finance", "L4", "2021-11-02", "", 1.0, 39000, 1500, 0]],
                 columns=["employee_id", "country", "department", "level", "hire_date", "contract_end", "fte",
                          "base_salary", "bonus", "other_costs"]).to_csv(WEB / "template_roster.csv", index=False,
                                                                         lineterminator="\n")
    pd.DataFrame([["2027-01", "Sales", 61200], ["2027-01", "Operations", 48750.5], ["2027-02", "Sales", 60980],
                  ["2027-02", "Operations", 49010]], columns=["month", "department", "cost"]).to_csv(
        WEB / "template_actuals.csv", index=False, lineterminator="\n")


def main(out: dict | None = None) -> None:
    out = out or model.run()
    write_inputs(out)
    print(f"budget tool -> web/tool.json, web/sample_staff.csv; {write_vectors(out)} cases for the JavaScript check")


if __name__ == "__main__":
    main()
