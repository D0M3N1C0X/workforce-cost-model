"""
The people budget of one employer, person by person and month by month: the reference for the browser tool.

web/plan.js does the same arithmetic on a company's own staff list; src/build_tool.py writes cases computed here and
tests/js/check_plan.mjs recomputes them in CI. Plain dictionaries and no pandas, so the two read line by line.

A year is twelve months from `start`, (year, month), and may cross two calendar years: each month is priced on the
contribution rules of its own calendar year. A month's cost is a twelfth of the yearly cost of the pay in force that
month, weighted by the days the person is employed, so ceilings and bonuses are spread evenly (the budget view, not
the cash view of cash.py).
"""
import calendar
from datetime import date

MONTHS = 12


def month_of(start: tuple[int, int], m: int) -> tuple[int, int]:
    """Calendar year and month of budget month m (1 to 12)."""
    k = start[1] - 1 + m - 1
    return start[0] + k // 12, k % 12 + 1


def rules_for(rules: dict, year: int, overrides: dict) -> dict:
    """The rules in force in a calendar year: the latest published not later than it, then the company's own rates."""
    known = sorted(int(y) for y in rules)
    pick = max([y for y in known if y <= year] or [known[0]])
    return {**rules[str(pick)], **overrides}


def on_costs(country: str, gross: float, base: float, r: dict) -> float:
    """Employer contributions on a year of pay (employer_cost.items, plus Italy's ceiling and a flat rate elsewhere)."""
    if country == "IT":
        ivs = min(gross, r["IT_CAP"]) if r.get("IT_CAP") else gross
        return ivs * r["IT_IVS"] + gross * r["IT_OTHER"] + base / r["TFR_DIVISOR"]
    if country == "PL":
        return (min(gross, r["PL_CAP_PLN"] / r["EUR_PLN"]) * (r["PL_PENSION"] + r["PL_DISABILITY"])
                + gross * (r["PL_ACCIDENT"] + r["PL_LABOUR_FUND"] + r["PL_FGSP"] + r["PL_PPK"] * r["PPK_PARTICIPATION"]))
    if country == "DE":
        rv, kv = min(gross, r["DE_CAP_PENSION"]), min(gross, r["DE_CAP_HEALTH"])
        return (rv * (r["DE_PENSION"] + r["DE_UNEMPLOYMENT"] + r["DE_INSOLVENCY"] + r["DE_U2"])
                + kv * (r["DE_HEALTH"] + r["DE_HEALTH_EXTRA"] + r["DE_CARE"]) + gross * r["DE_ACCIDENT"])
    if country == "ES":
        b, bands, extra = min(gross, r["ES_CAP"]), r["ES_SOLIDARITY"], 0.0
        for k, (floor, rate) in enumerate(bands):
            top = bands[k + 1][0] if k + 1 < len(bands) else float("inf")
            extra += max(0.0, min(gross, top) - floor) * rate
        return b * (r["ES_COMMON"] + r["ES_MEI"] + r["ES_UNEMPLOYMENT"] + r["ES_FOGASA"] + r["ES_TRAINING"]
                    + r["ES_ACCIDENT"]) + extra
    return gross * r["FLAT"][country]


def presence(first: str | None, last: str | None, year: int, month: int) -> tuple[float, int]:
    """Share of the month's days in employment, and 1 if still employed on its last day."""
    days = calendar.monthrange(year, month)[1]
    a, z = date(year, month, 1), date(year, month, days)
    s = max(a, date.fromisoformat(first)) if first else a
    e = min(z, date.fromisoformat(last)) if last else z
    share = max(0, (e - s).days + 1) / days
    return share, int(share > 0 and e == z)


def _matches(raise_: dict, p: dict) -> bool:
    return all(not raise_.get(k) or raise_[k] == p[k] for k in ("country", "department", "level"))


def salary(p: dict, m: int, plan: dict, snapshot: int) -> float:
    """Full-time annual salary in month m. Raises compound in month order; a new salary agreed for one person closes
    its month. What happened by the date of the staff list is already in it."""
    events = [(r["month"], 0, r) for r in plan["raises"] if r["on"] and _matches(r, p)]
    ch = plan["changes"].get(p["id"], {})
    if ch.get("salary") is not None:
        events.append((ch["month"], 1, ch))
    pay = p["base"]
    for month, kind, e in sorted(events, key=lambda x: (x[0], x[1])):
        if snapshot < month <= m:
            pay = e["salary"] if kind else pay * (1 + e["value"]) if e["kind"] == "pct" else pay + e["value"]
    return pay


def turnover(rate: float, t: dict, snapshot: int) -> list[dict]:
    """Share of the people still there each month: a twelfth of the yearly rate leaves, a share comes back after the
    time to hire. Posts already vacant at the date of the staff list are planned hires, not backfills."""
    q, out = 1.0, []
    for m in range(1, MONTHS + 1):
        left = q * rate / 12 if m > snapshot else 0.0
        frozen = 0 < t["freeze"] <= m
        back = out[m - 1 - t["lag"]]["left"] * t["replace"] if m > t["lag"] and not frozen else 0.0
        q = q - left + back
        out.append({"left": left, "back": back, "present": q})
    return out


def run(people: list[dict], plan: dict, year: dict, rules: dict, use: tuple = ("dates", "raises", "hires", "turnover"),
        ) -> dict:
    """Cost, FTE and heads by country, department and month. `use` switches parts of the plan off, for the bridge.

    year: {start: (y, m), snapshot, overrides, cost_per_hire, bonus_follows, price_year (optional, one year's rules)}
    """
    start, snap = tuple(year["start"]), year["snapshot"]
    t = {**plan["turnover"], "freeze": plan["freeze"] if "turnover" in use else 0}
    cells: dict[tuple, list[dict]] = {}
    empty = {"cost": 0.0, "fte": 0.0, "heads": 0.0, "left": 0.0, "hired": 0.0, "recruiting": 0.0}

    def cell(country: str, department: str) -> list[dict]:
        return cells.setdefault((country, department), [dict(empty) for _ in range(MONTHS)])

    quiet = {"raises": [], "changes": {}}
    first_y, first_m = month_of(start, 1)
    shares: dict[str, list[dict]] = {}
    for p in people:
        ch = plan["changes"].get(p["id"], {})
        last = p["end"] if ch.get("end") in (None, "") else None if ch["end"] == "stay" else ch["end"]
        if "dates" not in use:
            there, _ = presence(p["start"], p["end"], first_y, first_m)
            if not there:
                continue
        rate = t["rates"].get(p["department"], t["rate"])
        q = shares.setdefault(p["department"], turnover(rate, t, snap)) if "turnover" in use else None
        for m in range(1, MONTHS + 1):
            y, mm = month_of(start, m)
            share, stays = presence(p["start"], last, y, mm) if "dates" in use else (1.0, 1)
            if not share:
                continue
            pay = salary(p, m, plan if "raises" in use else quiet, snap)
            base = pay * p["fte"]
            bonus = p["bonus"] * pay / p["base"] if year["bonus_follows"] else p["bonus"]
            r = rules_for(rules, year.get("price_year") or y, year["overrides"])
            gross = base + bonus
            here = q[m - 1] if q else {"left": 0.0, "back": 0.0, "present": 1.0}
            c = cell(p["country"], p["department"])[m - 1]
            c["cost"] += (gross + on_costs(p["country"], gross, base, r) + p["other"]) / 12 * share * here["present"]
            c["fte"] += p["fte"] * share * here["present"]
            c["heads"] += stays * here["present"]
            c["left"] += share * here["left"]
            c["hired"] += share * here["back"]
            c["recruiting"] += share * here["back"] * year["cost_per_hire"].get(p["country"], 0)
    for h in plan["hires"] if "hires" in use else []:
        if not h["on"] or h["month"] <= snap or 0 < t["freeze"] <= h["month"]:
            continue
        base = h["base"] * h["fte"]
        gross = base + h["bonus"]
        for m in range(h["month"], MONTHS + 1):
            r = rules_for(rules, year.get("price_year") or month_of(start, m)[0], year["overrides"])
            c = cell(h["country"], h["department"])[m - 1]
            c["cost"] += h["count"] * (gross + on_costs(h["country"], gross, base, r)) / 12
            c["fte"] += h["count"] * h["fte"]
            c["heads"] += h["count"]
            if m == h["month"]:
                c["hired"] += h["count"]
                c["recruiting"] += h["count"] * year["cost_per_hire"].get(h["country"], 0)
    return {"cells": cells}


def total(result: dict, key: str = "cost") -> float:
    return sum(m[key] for months in result["cells"].values() for m in months)


def with_actuals(result: dict, actuals: dict[str, list]) -> dict:
    """The forecast by department with closed months replaced by what was paid. A month is closed when every department
    with a forecast cost in it has a figure, and only if the months before it are closed too."""
    departments = sorted({d for _, d in result["cells"]} | set(actuals))
    rows = {d: [sum(v[m]["cost"] for (_, dep), v in result["cells"].items() if dep == d) for m in range(MONTHS)]
            for d in departments}
    has = {d: [x is not None for x in actuals.get(d, [None] * 12)] for d in departments}
    closed = 0
    while closed < MONTHS and any(has[d][closed] for d in departments) and all(
            has[d][closed] or not rows[d][closed] for d in departments):
        closed += 1
    for d in departments:
        for m in range(closed):
            rows[d][m] = actuals.get(d, [None] * 12)[m] or 0.0
    return {"closed": closed, "rows": rows}


def bridge(people: list[dict], plan: dict, year: dict, rules: dict) -> list[tuple[str, float]]:
    """From today's staff at today's rules to the year's cost, one step at a time; the steps add up exactly."""
    before = month_of(tuple(year["start"]), 1)[0] - (year["start"][1] == 1)
    steps, prev, out = [("start", (), before), ("rules", (), None), ("dates", ("dates",), None),
                        ("raises", ("dates", "raises"), None), ("hires", ("dates", "raises", "hires"), None),
                        ("turnover", ("dates", "raises", "hires", "turnover"), None)], 0.0, []
    for name, use, price in steps:
        x = total(run(people, plan, {**year, "price_year": price}, rules, use))
        out.append((name, x - prev))
        prev = x
    return out
