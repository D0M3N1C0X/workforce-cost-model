"""
The model against public data: what Eurostat measures for the whole business economy of the same four countries,
set against what the model computes for the synthetic company.

1. **Employer on-costs.** The share of non-wage costs in total labour cost (Eurostat's labour cost levels, the
   business economy without public administration) against the share the model's rules give the company's payroll.
   The model prices statutory contributions only; Eurostat also counts what employers pay on top (sick pay they
   carry themselves, occupational pensions, training, other costs), so the model should sit at or below Eurostat,
   never above, and a large shortfall is a list of costs to ask payroll about.
2. **Country cost levels.** Hourly labour cost relative to Italy against the company's loaded cost per FTE relative
   to Milan. A multinational's pay scale is usually flatter than the national averages, and this one is.
3. **Pay growth.** The company's January pay review against wage growth in each economy over the last four quarters
   (the wages and salaries labour cost index) and inflation (HICP). Then the question a budget meeting should ask:
   how far does next year's market pay growth stray from last year's? Over every quarter since 2001 the last four
   quarters' growth is carried forward and set against the four quarters that followed; the spread of those misses
   is what keeping pace with the market could cost, or save, in FY2027.

Reads only the snapshots in data/public/eurostat (written by src/fetch_eurostat.py), checked against their pinned
checksums. Stdlib JSON-stat reader; pandas for the company side, as in the rest of the model.
"""
import hashlib
import json
from statistics import median

import pandas as pd

import config as C
import model as M

LEVEL_YEAR = "2025"           # latest year of the labour cost levels
HICP_YEAR = "2025"            # latest full year of consumer prices
BACKTEST_FROM = "2001-Q4"     # first quarter-end with four quarters of history in every country
HALF_YEAR = 0.5               # the pay review applies from January, half of FY2027


def verify() -> None:
    for name, digest in C.PUBLIC_SHA256.items():
        got = hashlib.sha256((C.EUROSTAT / f"{name}.json").read_bytes()).hexdigest()
        if got != digest:
            raise SystemExit(f"{name}.json does not match the pinned checksum: refresh config.PUBLIC_SHA256")


def read(name: str) -> dict[tuple[str, ...], float]:
    """A JSON-stat 2.0 snapshot as {(category of each dimension, in order): value}; flags are read by `flags`."""
    d = json.loads((C.EUROSTAT / f"{name}.json").read_text(encoding="utf-8"))
    return _cells(d, d["value"])


def flags(name: str) -> dict[tuple[str, ...], str]:
    d = json.loads((C.EUROSTAT / f"{name}.json").read_text(encoding="utf-8"))
    return _cells(d, d.get("status", {}))


def _cells(d: dict, values: dict) -> dict:
    ids, sizes = d["id"], d["size"]
    labels = []
    for dim in ids:
        index = d["dimension"][dim]["category"]["index"]
        order = sorted(index, key=index.get) if isinstance(index, dict) else list(index)
        labels.append(order)
    out = {}
    for key, value in values.items():
        k, coords = int(key), []
        for size in reversed(sizes):
            coords.append(k % size)
            k //= size
        coords.reverse()
        out[tuple(labels[i][c] for i, c in enumerate(coords))] = value
    return out


def _series(cells: dict, geo: str, **fixed) -> dict[str, float]:
    """The time series of one country from cells keyed (..., geo, time), other dimensions as given."""
    out = {}
    for key, v in cells.items():
        if key[-2] == geo and all(val in key for val in fixed.values()):
            out[key[-1]] = v
    return dict(sorted(out.items()))


def company_snapshot() -> pd.DataFrame:
    """Per entity, the payroll on 30 June 2026: gross pay, on-costs, loaded cost, FTE, and on-costs with no ceiling."""
    r = M.roster()
    a = r[M.active(r, M.CLOSING)]
    g = a.groupby("country")[["gross", "employer_social", "tfr", "loaded_cost", "fte"]].sum()
    g["nonwage_share"] = (g["employer_social"] + g["tfr"]) / g["loaded_cost"]
    # the same rules with no contribution ceiling: what the ceilings take off the share
    g["nonwage_share_uncapped"] = [1 - 1 / M.loaded_factor(c) for c in g.index]
    g["cost_per_fte"] = g["loaded_cost"] / g["fte"]
    return g.loc[list(C.ENTITIES)]


def oncosts(snap: pd.DataFrame) -> pd.DataFrame:
    lev = read("lc_lci_lev")
    rows = []
    for c in C.ENTITIES:
        rows.append({"country": c, "model": snap.loc[c, "nonwage_share"],
                     "model_uncapped": snap.loc[c, "nonwage_share_uncapped"],
                     "eurostat": _series(lev, c, s="D2-D4_MD5_RAT")[LEVEL_YEAR] / 100})
    t = pd.DataFrame(rows).set_index("country")
    t["gap"] = t["eurostat"] - t["model"]
    return t


def levels(snap: pd.DataFrame) -> pd.DataFrame:
    lev = read("lc_lci_lev")
    hourly = {c: _series(lev, c, s="D1_D4_MD5")[LEVEL_YEAR] for c in C.ENTITIES}
    t = pd.DataFrame({"hourly": hourly, "cost_per_fte": snap["cost_per_fte"]})
    t["eurostat_vs_it"] = t["hourly"] / t.loc["IT", "hourly"]
    t["model_vs_it"] = t["cost_per_fte"] / t.loc["IT", "cost_per_fte"]
    return t


def wage_growth(country: str) -> dict[str, float]:
    """Quarterly wages-and-salaries growth on a year earlier, in %, from the first quarter Eurostat has."""
    return _series(read("lc_lci_r2_q"), country)


def last_four(series: dict[str, float]) -> tuple[float, str, str]:
    q = list(series)[-4:]
    return sum(series[x] for x in q) / 4, q[0], q[-1]


def misses(series: dict[str, float]) -> dict[str, float]:
    """At every quarter-end with four quarters before and after it: the next four quarters' average growth minus the
    last four's, in points. Only what was published for those quarters is used, never a later quarter."""
    q = list(series)
    out = {}
    for i in range(3, len(q) - 4):
        if q[i] < BACKTEST_FROM:
            continue
        before = sum(series[x] for x in q[i - 3:i + 1]) / 4
        after = sum(series[x] for x in q[i + 1:i + 5]) / 4
        out[q[i]] = after - before
    return out


def _quantile(xs: list[float], p: float) -> float:
    s = sorted(xs)
    pos = p * (len(s) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def pay_growth(snap: pd.DataFrame) -> pd.DataFrame:
    hicp = read("prc_hicp_aind")
    rows = []
    for c in C.ENTITIES:
        s = wage_growth(c)
        market, first, last = last_four(s)
        mm = list(misses(s).values())
        payroll = snap.loc[c, "gross"]
        oncost = snap.loc[c, "loaded_cost"] / snap.loc[c, "gross"]
        to_market = (market / 100 - C.MERIT[c]) * payroll * oncost * HALF_YEAR
        rows.append({"country": c, "merit": C.MERIT[c], "market": market / 100, "first": first, "last": last,
                     "hicp": _series(hicp, c)[HICP_YEAR] / 100,
                     "miss_median_abs": median(abs(x) for x in mm) / 100,
                     "miss_p05": _quantile(mm, 0.05) / 100, "miss_p95": _quantile(mm, 0.95) / 100,
                     "n": len(mm), "to_market": to_market,
                     "range_low": to_market + _quantile(mm, 0.05) / 100 * payroll * oncost * HALF_YEAR,
                     "range_high": to_market + _quantile(mm, 0.95) / 100 * payroll * oncost * HALF_YEAR})
    return pd.DataFrame(rows).set_index("country")


def joint_range(snap: pd.DataFrame, pay: pd.DataFrame) -> dict:
    """The four entities together: at each quarter-end, what that quarter's misses would have cost on this payroll
    in FY2027. Countries miss together (2022 everywhere), so the range is taken on the sum, not added up by country."""
    per = {c: misses(wage_growth(c)) for c in C.ENTITIES}
    common = sorted(set.intersection(*(set(v) for v in per.values())))
    euro = {c: snap.loc[c, "loaded_cost"] * HALF_YEAR / 100 for c in C.ENTITIES}     # € per point of growth
    totals = [sum(per[c][q] * euro[c] for c in C.ENTITIES) for q in common]
    base = pay["to_market"].sum()
    worst = common[max(range(len(common)), key=lambda i: totals[i])]
    best = common[min(range(len(common)), key=lambda i: totals[i])]
    return {"to_market": base, "low": base + _quantile(totals, 0.05), "high": base + _quantile(totals, 0.95),
            "n": len(common), "first": common[0], "last": common[-1], "worst": worst, "best": best,
            "worst_cost": base + max(totals), "best_cost": base + min(totals)}


def provisional(name: str) -> list[str]:
    """Periods flagged provisional ('p') or estimated ('e') in a snapshot, for the memo's footnote."""
    return sorted({k[-1] for k, f in flags(name).items() if f in ("p", "e")})


def run() -> dict:
    verify()
    snap = company_snapshot()
    pay = pay_growth(snap)
    return {"oncosts": oncosts(snap), "levels": levels(snap), "pay": pay, "joint": joint_range(snap, pay),
            "provisional_q": provisional("lc_lci_r2_q"),
            "sources": (C.EUROSTAT / "SOURCES.tsv").read_text(encoding="utf-8")}


if __name__ == "__main__":
    out = run()
    pd.set_option("display.width", 200)
    for k in ("oncosts", "levels", "pay"):
        print(out[k].round(4), "\n")
    print(out["joint"])
    print("provisional:", out["provisional_q"][-6:])
