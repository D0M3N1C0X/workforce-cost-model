"""The payroll cash view moves cost between months, never creates or loses it beyond the timing it states."""
import numpy as np
import pandas as pd
import pytest

import cash
import config as C


@pytest.fixture(scope="module")
def t(out):
    return cash.monthly(out)


def test_extra_salaries_move_pay_within_the_year():
    for c in C.ENTITIES:
        p = cash.base_profile(c)
        assert p.sum() == pytest.approx(12)
    it = cash.base_profile("IT")
    assert it[0] == it[5] == pytest.approx(24 / 14)            # July and December
    assert it[1] == pytest.approx(12 / 14)
    assert (cash.base_profile("DE") == 1).all()


def test_polish_cap_shifts_contributions_from_autumn_to_january(out):
    p = cash.pl_cap_profile(out["roster"])
    assert p.sum() == pytest.approx(12)
    assert p[5] < 1 < p[6]                                      # December below the accrual, January above
    assert (np.diff(p[:6]) <= 1e-12).all()                      # falling as more earners reach the cap


def test_cash_and_accrual_differ_only_by_timing(t):
    s = cash.summary(t)
    assert abs(s["cash_total"] / s["accrual_total"] - 1) < 0.01
    assert (t["cash"] - t[["base_cash", "bonus_cash", "contributions_cash", "tfr_cash"]].sum(axis=1)).abs().max() \
        < 1e-6
    assert set(t.loc[t["bonus_cash"] > 0, "month"]) == {cash.BONUS_MONTH}
    assert (t.loc[t["country"] != "IT", "tfr_cash"] == 0).all()


def test_accrual_is_the_outlook(out, t):
    o = out["outlook"].groupby(["country", "month"])["cost"].sum()
    got = t.set_index(["country", "month"])["accrual"]
    assert (got - o.reindex(got.index)).abs().max() < 1e-6


def test_csv_matches_the_model(t):
    f = pd.read_csv(C.REPORTS / "payroll_cash.csv")
    assert len(f) == len(t)
    assert (f["cash"] - t["cash"].round(2)).abs().max() < 0.01
