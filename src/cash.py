"""
Payroll cash, month by month: when the people cost in the P&L actually leaves the bank.

The model accrues cost evenly: a twelfth of the fully loaded annual cost in every month. Treasury pays it on the
calendar of each country's payroll, and the two differ by millions in single months:

- **Italy pays fourteen salaries.** The tredicesima in December and the quattordicesima in July (CCNL Commercio e
  Terziario; other contracts differ), so a normal month pays a fourteenth of annual base pay. INPS contributions are
  paid by F24 by the 16th of the following month; the TFR of an employer with the Milan entity's headcount goes
  monthly to the INPS Treasury Fund or to the employee's pension fund, on the same F24.
- **Spain pays two pagas extraordinarias** (Estatuto de los Trabajadores art. 31: one at Christmas, the other when
  the convenio says, here June; a convenio may prorate them, and then cash follows the accrual). Contributions are
  computed on the monthly pay plus a prorated share of the pagas, so they follow the accrual, a month later.
- **Poland pays twelve salaries,** contributions to ZUS by the 15th of the following month. The pension and
  disability contributions stop for the year once an employee's pay reaches the annual cap: for high earners they
  are paid January to autumn and not at all in the last months of the calendar year.
- **Germany pays twelve salaries;** contributions are due on the third-last banking day of the month the work is
  done, so they leave in the same month.

The annual bonus, accrued monthly at target, is paid once, after the year closes (BONUS_MONTH, illustrative): the
FY2027 cash pays FY2026's bonus and the FY2027 bonus becomes a liability at 30 June 2027.

Taxes and employee contributions withheld from pay are paid to the state later still (from the 10th to the 20th
of the following month); this module treats gross pay as paid on payday, so it states the employer's cost, not the
whole cash cycle. Over a year with a stable population cash and accrual match: the module is about timing.
"""
import numpy as np
import pandas as pd

import config as C
import model

BONUS_MONTH = 3                                    # September: FY2026's bonus, paid after the year-end reviews
EXTRA_MONTHS = {"IT": (1, 6), "ES": (6, 12)}       # fiscal months of the extra salaries: IT July and December,
#                                                    ES December and June (per convenio, illustrative)
CONTRIBUTION_LAG = {"IT": 1, "PL": 1, "DE": 0, "ES": 1}   # months between the pay and the contributions' payment


def shares(r: pd.DataFrame) -> pd.DataFrame:
    """Each entity's loaded cost split into base pay, bonus, employer contributions and TFR, from the June 2026
    population: the split the accrual is cut along."""
    a = r[model.active(r, model.CLOSING)]
    s = a.groupby("country")[["base", "bonus", "employer_social", "tfr", "loaded_cost"]].sum()
    out = s[["base", "bonus", "employer_social", "tfr"]].div(s["loaded_cost"], axis=0)
    out["social_rate"] = s["employer_social"] / (s["base"] + s["bonus"])
    return out


def base_profile(country: str) -> np.ndarray:
    """Cash base pay in each fiscal month per euro of monthly accrual: twelve months that sum to twelve."""
    extra = EXTRA_MONTHS.get(country)
    if not extra:
        return np.ones(C.MONTHS)
    p = np.full(C.MONTHS, 12 / 14)
    for m in extra:
        p[m - 1] += 12 / 14
    return p


def pl_cap_profile(r: pd.DataFrame) -> np.ndarray:
    """Polish employer contributions paid in each fiscal month per euro of their monthly accrual. The annual cap on
    pension and disability contributions runs January to December: an employee above it pays them on every month
    until cumulative pay reaches it, then nothing until January. Pay spread evenly over the year."""
    a = r[model.active(r, model.CLOSING) & (r["country"] == "PL")]
    cap = model.pl_cap_eur()
    capped_rate = C.PL_PENSION + C.PL_DISABILITY
    monthly = a["gross"].to_numpy() / 12
    social = a["employer_social"].sum()
    other = social - capped_rate * np.minimum(a["gross"].to_numpy(), cap).sum()
    paid = np.zeros(C.MONTHS)
    for m in range(1, C.MONTHS + 1):
        cal = (m + 5) % 12 + 1                     # fiscal month 1 = July
        before = np.minimum(monthly * (cal - 1), cap)
        upto = np.minimum(monthly * cal, cap)
        paid[m - 1] = capped_rate * (upto - before).sum() + other / 12
    return paid / (social / 12)


def monthly(o: dict) -> pd.DataFrame:
    """FY2027 by entity and month: the P&L accrual of the outlook (actuals to October, then the re-forecast) and
    the payroll cash that pays it, item by item."""
    r, out, act = o["roster"], o["outlook"], o["actuals"]
    sh = shares(r)
    pl_cap = pl_cap_profile(r)
    rows = []
    for c in C.ENTITIES:
        acc = out[out["country"] == c].groupby("month")["cost"].sum().reindex(range(1, C.MONTHS + 1)).to_numpy()
        june26 = act.loc[(act["country"] == c) & (act["month"] == C.MONTHS), "cost"].sum()
        fy26 = act.loc[act["country"] == c, "cost"].sum()
        s = sh.loc[c]
        base_acc, bonus_acc, social_acc, tfr_acc = (acc * s[k] for k in ("base", "bonus", "employer_social", "tfr"))
        base_cash = base_acc * base_profile(c)
        bonus_cash = np.zeros(C.MONTHS)
        bonus_cash[BONUS_MONTH - 1] = fy26 * s["bonus"]
        lag = CONTRIBUTION_LAG[c]
        if c == "ES":                                # contributions on the prorated pagas: the accrual, lagged
            on = base_acc + bonus_cash
            prev = june26 * s["base"]
        else:
            on = base_cash + bonus_cash
            prev = june26 * s["base"] * base_profile(c)[-1]      # June 2026's pay, the same calendar
        social_cash = s["social_rate"] * (np.concatenate([[prev], on[:-1]]) if lag else on)
        if c == "PL":
            social_cash = social_cash * pl_cap
        tfr_cash = np.concatenate([[june26 * s["tfr"]], tfr_acc[:-1]])
        for m in range(1, C.MONTHS + 1):
            i = m - 1
            cash = base_cash[i] + bonus_cash[i] + social_cash[i] + tfr_cash[i]
            rows.append({"country": c, "month": m, "accrual": acc[i], "base_cash": base_cash[i],
                         "bonus_cash": bonus_cash[i], "contributions_cash": social_cash[i], "tfr_cash": tfr_cash[i],
                         "cash": cash, "difference": cash - acc[i]})
    t = pd.DataFrame(rows)
    t["cumulative"] = t.groupby("country")["difference"].cumsum()
    return t


def summary(t: pd.DataFrame) -> dict:
    tot = t.groupby("month")[["accrual", "cash", "difference"]].sum()
    tot["cumulative"] = tot["difference"].cumsum()
    peak = int(tot["cash"].idxmax())
    low = int(tot["cash"].idxmin())
    return {"by_month": tot, "peak_month": peak, "peak_cash": float(tot.loc[peak, "cash"]),
            "peak_over_accrual": float(tot.loc[peak, "difference"]), "low_month": low,
            "low_cash": float(tot.loc[low, "cash"]), "cash_total": float(tot["cash"].sum()),
            "accrual_total": float(tot["accrual"].sum()),
            "max_ahead": float(tot["cumulative"].max()), "max_ahead_month": int(tot["cumulative"].idxmax()),
            "max_behind": float(tot["cumulative"].min()), "max_behind_month": int(tot["cumulative"].idxmin()),
            "by_country": t.groupby("country")[["accrual", "cash"]].sum()}


def write_csv(t: pd.DataFrame) -> None:
    t.round(2).to_csv(C.REPORTS / "payroll_cash.csv", index=False)
