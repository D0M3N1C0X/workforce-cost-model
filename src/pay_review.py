"""
The January 2027 pay review: the same budget, spent by a merit matrix instead of the same percentage for everyone.

The forecast gives every employee of an entity the same rise (config.MERIT). Most employers spend that budget through
a matrix instead: more for a better rating, more for someone low in their pay range. This module prices that choice on
the June 2026 workforce: the gross budget is held per entity, so the question is only where the money goes and what
it changes.

- Cost: the same gross pay costs the employer more or less depending on who receives it, because contributions stop at
  each country's ceilings. Every rise is priced employee by employee with employer_cost.marginal_total.
- Position in range: how many people sit below 0.90 of their range midpoint, before and after. Ranges move by the
  entity's budget percentage, so the flat review leaves every compa-ratio where it is.
- Pay gaps: within the same entity, level and department, the euro gap between women's and men's average salary,
  where women are paid less. Women sit lower in their ranges in this workforce, so a matrix that favours the bottom
  of the range narrows the gap. But any such matrix compresses pay inside a range and so narrows every difference,
  gender or not: a placebo, with gender reshuffled at random inside each group, says how much of the narrowing is
  that compression alone.
- Pay for performance: the average rise of the top two ratings against the middle one.

Everything is computed here in pandas and checked in tests/test_pay_review.py; the workbook does not carry it.
"""
import numpy as np
import pandas as pd

import config as C
import employer_cost as E
import model

RATINGS = [1, 2, 3, 4, 5]
# Compa-ratio bands, lower edges, and the matrix: multiples of the entity's budget percentage by rating (columns)
# and position in range (rows). Illustrative, the shape of a common merit matrix; the levels are calibrated away.
BANDS = [0.0, 0.90, 0.97, 1.03, 1.10]
BAND_LABELS = ["below 0.90", "0.90-0.97", "0.97-1.03", "1.03-1.10", "1.10 and above"]
MATRIX = [
    [0.0, 0.8, 1.4, 1.8, 2.2],
    [0.0, 0.6, 1.2, 1.5, 1.9],
    [0.0, 0.4, 1.0, 1.3, 1.6],
    [0.0, 0.2, 0.7, 1.0, 1.3],
    [0.0, 0.0, 0.4, 0.7, 1.0],
]
BELOW = 0.90                 # the compa-ratio under which a salary is counted as low in its range
PLACEBO = 200                # gender reshuffled inside each group, seeds PLACEBO_SEED + 1 ...
PLACEBO_SEED = 2027
CURVE = [0, 2, 4, 6, 8, 10, 12]   # tilts towards the bottom of the range, for the trade-off figure
CURVE_PLACEBO = 100          # reshuffles per point of the curve
MONTHS_IN_FY2027 = C.MONTHS - C.MERIT_MONTH + 1   # January to June 2027


def population(r: pd.DataFrame | None = None) -> pd.DataFrame:
    """The FY2027 opening workforce with what a pay review needs: gender, rating and position in range."""
    r = model.roster() if r is None else r
    p = r[model.active(r, model.CLOSING)].copy()
    src = pd.read_csv(C.SOURCE_EMPLOYEES, usecols=["employee_id", "gender", "performance_rating", "compa_ratio",
                                                   "salary_band_mid_eur"])
    p = p.merge(src, on="employee_id", how="left", validate="one_to_one")
    p["group"] = p["country"] + "|" + p["job_level"] + "|" + p["department"]
    p["band"] = np.searchsorted(BANDS, p["compa_ratio"].to_numpy(), side="right") - 1
    return p.reset_index(drop=True)


def raises(p: pd.DataFrame, matrix: list[list[float]] | None) -> pd.Series:
    """Each employee's rise. Without a matrix, the entity's budget percentage for all; with one, the matrix cell scaled
    per entity so the base-pay budget is the flat review's to the cent."""
    flat = p["country"].map(C.MERIT)
    if matrix is None:
        return flat
    cell = pd.Series(np.asarray(matrix)[p["band"].to_numpy(), p["performance_rating"].to_numpy() - 1], index=p.index)
    out = pd.Series(0.0, index=p.index)
    for _, g in p.groupby("country"):
        budget = (g["base"] * flat[g.index]).sum()
        spend = (g["base"] * cell[g.index]).sum()
        out[g.index] = cell[g.index] * budget / spend
    return out


def loaded(p: pd.DataFrame, rise: pd.Series) -> pd.Series:
    """Annual employer cost of each rise, with every ceiling: bonus moves with base pay."""
    return pd.Series([E.marginal_total(c, g, g * (1 + x), b, b * (1 + x))
                      for c, g, b, x in zip(p["country"], p["gross"], p["base"], rise, strict=True)], index=p.index)


def gap_eur(salary: pd.Series, female: pd.Series, group: pd.Series) -> float:
    """Sum over groups where women are paid less on average: (men's mean - women's mean) x number of women."""
    df = pd.DataFrame({"s": salary, "f": female, "g": group})
    m = df.groupby(["g", "f"])["s"].agg(["mean", "size"]).unstack("f")
    m = m.dropna()
    diff = (m[("mean", False)] - m[("mean", True)]).clip(lower=0)
    return float((diff * m[("size", True)]).sum())


def gap_by_country(p: pd.DataFrame, salary: pd.Series, female: pd.Series) -> pd.Series:
    return pd.Series({c: gap_eur(salary[g.index], female[g.index], g["group"]) for c, g in p.groupby("country")})


def closed_share(p: pd.DataFrame, rise: pd.Series, female: pd.Series) -> float:
    """Share of the euro gap after a flat review that this review closes instead."""
    flat = gap_eur(p["salary"] * (1 + p["country"].map(C.MERIT)), female, p["group"])
    new = gap_eur(p["salary"] * (1 + rise), female, p["group"])
    return 1 - new / flat


def placebo(p: pd.DataFrame, rise: pd.Series, n: int = PLACEBO) -> list[float]:
    """Gender reshuffled inside each entity, level and department n times: how much a matrix closes when gender
    carries no information about position in range."""
    female = (p["gender"] == "F").to_numpy()
    groups = p["group"].to_numpy()
    idx = {g: np.flatnonzero(groups == g) for g in np.unique(groups)}
    out = []
    for k in range(1, n + 1):
        rng = np.random.default_rng(PLACEBO_SEED + k)
        f = female.copy()
        for ix in idx.values():
            f[ix] = rng.permutation(f[ix])
        out.append(closed_share(p, rise, pd.Series(f, index=p.index)))
    return out


def tilt(p: pd.DataFrame, rise: pd.Series) -> float:
    """Average rise below 0.90 of the midpoint against 1.10 and above: how hard the review leans on position."""
    return float(rise[p["band"] == 0].mean() / rise[p["band"] == len(BANDS) - 1].mean())


def differentiation(p: pd.DataFrame, rise: pd.Series) -> float:
    """Average rise for ratings 4 and 5 against rating 3."""
    top = rise[p["performance_rating"] >= 4].mean()
    mid = rise[p["performance_rating"] == 3].mean()
    return float(top / mid)


def compa_only() -> list[list[float]]:
    """The matrix with every rating paid alike (rating 1 still gets nothing): position in range only."""
    return [[0.0] + [sum(row[1:]) / 4] * 4 for row in MATRIX]


def rating_only() -> list[list[float]]:
    """The matrix with every position in range paid alike: rating only."""
    cols = [sum(MATRIX[b][j] for b in range(len(BANDS))) / len(BANDS) for j in range(len(RATINGS))]
    return [list(cols) for _ in BANDS]


def tilted(k: float) -> list[list[float]]:
    """The matrix's rating columns, tilted towards the bottom of the range by exp(-k x (band centre - 1)): k = 0 is
    rating only, larger k favours the bottom of the range more."""
    centres = [0.85, 0.935, 1.0, 1.065, 1.15]
    cols = rating_only()[0]
    return [[v * float(np.exp(-k * (m - 1))) for v in cols] for m in centres]


def run(r: pd.DataFrame | None = None) -> dict:
    p = population(r)
    female = p["gender"] == "F"
    flat = raises(p, None)
    mat = raises(p, MATRIX)
    out = {"population": p}
    rows = []
    for c, g in p.groupby("country"):
        ix = g.index
        lf, lm = loaded(g, flat[ix]), loaded(g, mat[ix])
        below0 = (g["compa_ratio"] < BELOW).mean()
        below1 = (g["compa_ratio"] * (1 + mat[ix]) / (1 + flat[ix]) < BELOW).mean()
        gap0 = gap_eur(g["salary"] * (1 + flat[ix]), female[ix], g["group"])
        gap1 = gap_eur(g["salary"] * (1 + mat[ix]), female[ix], g["group"])
        rows.append({"country": c, "employees": len(g), "budget_pct": C.MERIT[c],
                     "base_budget": float((g["base"] * flat[ix]).sum()),
                     "loaded_flat": float(lf.sum()), "loaded_matrix": float(lm.sum()),
                     "loaded_diff_fy27": float((lm.sum() - lf.sum()) * MONTHS_IN_FY2027 / 12),
                     "below_090_before": float(below0), "below_090_after": float(below1),
                     "gap_flat": gap0, "gap_matrix": gap1,
                     "zero_rise": int((mat[ix] == 0).sum()),
                     "max_rise": float(mat[ix].max())})
    by = pd.DataFrame(rows).set_index("country").loc[list(C.ENTITIES)]
    out["by_country"] = by
    out["closed"] = closed_share(p, mat, female)
    out["closed_compa_only"] = closed_share(p, raises(p, compa_only()), female)
    out["closed_rating_only"] = closed_share(p, raises(p, rating_only()), female)
    pl = placebo(p, mat)
    out["placebo_median"] = float(np.median(pl))
    out["placebo_p95"] = float(np.quantile(pl, 0.95))
    out["diff_matrix"] = differentiation(p, mat)
    out["diff_compa_only"] = differentiation(p, raises(p, compa_only()))
    out["diff_rating_only"] = differentiation(p, raises(p, rating_only()))
    out["women_rise"] = float(mat[female].mean())
    out["men_rise"] = float(mat[~female].mean())
    out["tilt_matrix"] = tilt(p, mat)
    curve = []
    for k in CURVE:
        x = raises(p, tilted(k))
        curve.append({"k": k, "tilt": tilt(p, x), "differentiation": differentiation(p, x),
                      "closed": closed_share(p, x, female), "placebo": float(np.median(placebo(p, x, CURVE_PLACEBO)))})
    out["curve"] = pd.DataFrame(curve)
    return out


if __name__ == "__main__":
    import time
    t = time.perf_counter()
    o = run()
    pd.set_option("display.width", 200)
    print(o["by_country"].round(3))
    for k in ["closed", "closed_compa_only", "closed_rating_only", "placebo_median", "placebo_p95", "diff_matrix",
              "diff_compa_only", "diff_rating_only", "women_rise", "men_rise"]:
        print(k, round(o[k], 4))
    print(o["curve"].round(3))
    print(f"{time.perf_counter() - t:.1f}s")
