"""The January pay review through a merit matrix: same budget, priced with every ceiling, read against a placebo."""
import pandas as pd
import pytest

import build_memo as B
import config as C
import employer_cost as E
import pay_review as P


@pytest.fixture(scope="module")
def pr(out):
    return P.run(out["roster"])


def test_matrix_spends_the_flat_budget_per_entity(pr):
    p = pr["population"]
    flat, mat = P.raises(p, None), P.raises(p, P.MATRIX)
    for c in C.ENTITIES:
        ix = p.index[p["country"] == c]
        assert (p.loc[ix, "base"] * mat[ix]).sum() == pytest.approx((p.loc[ix, "base"] * flat[ix]).sum(), abs=0.01)


def test_rating_one_gets_nothing_and_the_matrix_is_monotone(pr):
    p = pr["population"]
    mat = P.raises(p, P.MATRIX)
    assert (mat[p["performance_rating"] == 1] == 0).all()
    for row in P.MATRIX:
        assert row == sorted(row)
    for j in range(len(P.RATINGS)):
        col = [row[j] for row in P.MATRIX]
        assert col == sorted(col, reverse=True)


def test_everyone_employed_on_30_june_is_reviewed_once(pr, out):
    p = pr["population"]
    assert p["employee_id"].is_unique
    assert p["gender"].notna().all() and p["performance_rating"].between(1, 5).all()
    assert len(p) == int(out["roster"]["employee_id"].isin(p["employee_id"]).sum())


def test_loaded_cost_applies_the_ceilings():
    # a Munich salary above both ceilings: the rise pays only the uncapped items
    p = pd.DataFrame({"country": ["DE"], "gross": [150_000.0], "base": [150_000.0]})
    got = P.loaded(p, pd.Series([0.03]))[0]
    assert got == pytest.approx(4_500 * (1 + C.DE_ACCIDENT))
    assert got == pytest.approx(E.marginal_total("DE", 150_000, 154_500, 150_000, 154_500))


def test_gap_measure_on_a_small_case():
    s = pd.Series([100.0, 90.0, 80.0, 50.0, 60.0])
    f = pd.Series([False, True, True, False, True])
    g = pd.Series(["a", "a", "a", "b", "b"])
    # group a: men 100, women 85 -> 15 x 2; group b: women paid more -> 0
    assert P.gap_eur(s, f, g) == pytest.approx(30.0)


def test_a_flat_review_closes_nothing(pr):
    p = pr["population"]
    assert P.closed_share(p, P.raises(p, None), p["gender"] == "F") == pytest.approx(0.0, abs=1e-12)


def test_the_placebo_is_reproducible(pr):
    p = pr["population"]
    mat = P.raises(p, P.MATRIX)
    assert P.placebo(p, mat, 3) == P.placebo(p, mat, 3)


def test_the_memo_quotes_the_results(pr):
    memo = (C.REPORTS / "cfo_memo.md").read_text(encoding="utf-8")
    pb = pr["by_country"]
    assert f"**{B.pct(pr['closed'])} closed.**" in memo
    assert f"closes {B.pct(pr['placebo_median'])} of the gap that chance leaves" in memo
    assert f"costs {B.k(pb['loaded_matrix'].sum() - pb['loaded_flat'].sum())} a year more" in memo
    saved = pd.read_csv(C.REPORTS / "pay_review.csv", index_col="country")
    assert saved["gap_matrix"].sum() == pytest.approx(pb["gap_matrix"].sum(), abs=1)
