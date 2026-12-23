# Playbook: the people-cost year, for finance and HR

For the FP&A lead, the HR controller and the reward or HR business partner who own people cost between budgets.
The [CFO memo](../reports/cfo_memo.md) gives this year's answer; this is the cycle that produces it every year.
Formulas are in [method.md](method.md), the source and status of every rate in [verification.md](verification.md),
the forms in [templates/](../templates/).

## The year (fiscal year July to June)

| When | Step | Owner | Output |
|---|---|---|---|
| March | Collect drivers: growth by department, pay review, renewals, time to hire, cost per hire; each business head [signs](../templates/en/budget-assumptions-signoff.md) the ones they own | FP&A, business heads | Signed assumptions |
| April | Refresh the rates: contributions, ceilings, minimum wages, exchange rate, each with its source and date (verification register) | HR controller, payroll provider | Register updated, unchanged rows re-dated |
| May | Run the five scenarios and the backtest; set the budget as a range, with the base case as its point | FP&A | Budget proposal and range (memo sections 3 and 4) |
| June | Approve the budget by position, not as a pool; build the [payroll cash calendar](../templates/en/payroll-cash-calendar.md) with treasury | CFO, HR director, treasury | Approved budget; cash plan by month |
| Every month | Close, then [re-forecast](../templates/en/monthly-reforecast-pack.md) from the run-rate: attrition and cost per FTE from the closed months | FP&A, HR controller | Outlook against budget, split into volume and rate (memo section 5) |
| Every hire | A [position request](../templates/en/position-control-request.md) with the loaded cost and the month it lands, against the plan | Hiring manager, HR business partner | Approved, deferred or refused, with the reason |
| October-November | New-year ceilings and rates are published (Germany in October, Poland in November): price their effect from January | HR controller | The ceilings' effect stated (memo section 11) |
| November | Pay review: [set the matrix](method.md#the-january-pay-review-through-a-merit-matrix) inside the budget, check who sits below 0.90 of midpoint, and read any gender gap it closes against the placebo before calling it remediation | HR business partner, reward, FP&A | Matrix and budget signed (memo section 8) |
| December, July | The cash peaks: Italy's thirteenth and Spain's Christmas paga in December, Italy's fourteenth in July, the bonus when it is paid | Treasury | Funding in place before the month |

## Reading the results

| Result | What it means | Do |
|---|---|---|
| The overrun is volume, not rate | Headcount ran ahead of plan; pay did what it was budgeted to do | Control positions month by month; a rate-only review will find nothing |
| The forecast beats the budget but barely beats last month carried forward | Leavers are predictable; hiring is not | Budget a range; forecast hiring pace explicitly, not only backfills |
| The outlook is close to budget but cost per FTE is rising | Vacancies are hiding a rate problem | Split every variance into volume and rate; never report only the total |
| A hiring freeze cuts cost | It cuts capacity by the same people | Present it with the year-end FTE it costs, as an operating decision |
| Higher attrition barely moves payroll | Vacancies offset backfills; recruitment cost rises | Price attrition in recruiting cost, not in payroll |
| One month pays millions more than it accrues | Extra salaries, bonus and contribution lags | Fund the cash calendar, not a twelfth of the budget |
| The zloty moves Polish cost by millions | Polish pay is set in zloty | Budget at the group's planning rate and show the sensitivity |

## Questions the CFO will ask

| Question | The answer the model supports |
|---|---|
| "Why did we overspend?" | Volume: the variance split by entity and department (memo section 1). |
| "What will FY2027 cost?" | The base case as the point, the backtest's range around it; the scenarios show what moves it (sections 3 and 4). |
| "Can we trust the forecast?" | It was run monthly through FY2026 with only what was known each day; its error by horizon is reported against two naive alternatives. |
| "Where are we now?" | The outlook after the closed months, against budget, split into volume and rate (section 5). |
| "What do we need in the bank and when?" | The payroll cash calendar, month by month, with the peak months and how far cash runs ahead of the P&L (section 7). |
| "Can the pay review close the gender gap?" | Only a little: a matrix closes about a tenth of it, no more than it closes of any gap by compressing ranges (section 8). Remediation needs its own budget. |
| "What do pay transparency and next year's ceilings cost?" | Remediation is a scenario (Pay equity first); the 2027 ceilings are priced in section 11 and left out of the forecast until applied. |

## Pitfalls

1. **A pool instead of positions.** A central headcount pool hides which department ran ahead.
2. **Budget as a point.** A single figure is wrong by construction; the question is by how much and in which direction.
3. **Totals without the split.** A variance near zero can be two large variances cancelling.
4. **Cash at a twelfth a month.** Fourteen salaries, contribution lags, caps and a once-a-year bonus all move cash by millions.
5. **Rates nobody re-dated.** Ceilings and minimums change every January; a rate without a source and a date is a guess.
6. **Hiring freezes sold as savings.** They are capacity decisions with a cost in delivery.
7. **Ignoring the zloty, or any local currency.** The exchange rate can move a Polish budget more than the pay review.
8. **Treating the illustrative rates as real.** Other INPS contributions, the Polish accident rate, PPK participation, the German insurer's rates and the Spanish AT/EP tariff come from the payroll provider.
9. **A pay review counted as remediation.** A matrix that favours the bottom of the range narrows every gap a little; without a placebo the narrowing looks like an equity result.

## Adapting it to your organisation

- **Your staff.** The [People budget tool](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/) turns your own staff
  list into the year's budget in the browser, without uploading it: raises, hires, leavers, scenarios, then actuals
  against the budget you approved.
- **Your settings.** Drivers and scenarios in `src/config.py`; the payroll calendar (`BONUS_MONTH`, `EXTRA_MONTHS`,
  `CONTRIBUTION_LAG`) in `src/cash.py`.
- **Without code.** The Excel workbook recalculates every figure from the roster and the Settings sheet.
