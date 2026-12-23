# Method

How every number in the model is produced. The same rules are written twice, in pandas
([`src/model.py`](../src/model.py)) and as live formulas in the workbook
([`src/build_workbook.py`](../src/build_workbook.py)), and the Reconciliation sheet checks that
the two agree. Rates and caps carry their source in [verification.md](verification.md).

## Population and calendar

| Choice | This model | Why |
|---|---|---|
| Employers | The Italian (Milan), Polish (Kraków), German (Munich) and Spanish (Barcelona) entities of the organisation in hr-people-analytics | Four contribution systems with different bases, ceilings, levies and an Italian severance accrual. |
| Fiscal year | July to June. FY2026 = 1 July 2025 to 30 June 2026; FY2027 = the year after | FY2026 ends on the snapshot date of the source data. |
| Who counts | Anyone on the payroll at some point in FY2026: hired on or before 30 June 2026 and still employed after 30 June 2025 | The roster must hold joiners and leavers, or the budget variance has nothing to explain. |
| On the payroll at a date | hire date ≤ date < exit date | A leaver is off the payroll from the exit date. The workbook uses the same test with `SUMIFS` and an exit date of 31 December 2099 for people still employed. |
| Month | The payroll at each month end | FTE and cost in a month are those of the people on the payroll at its last day. |

## Fully loaded cost per employee

| Step | Rule |
|---|---|
| Base pay | full-time salary × FTE |
| Bonus | base pay × target for the job level, paid at target |
| Gross pay | base pay + bonus |
| Italy: employer social contributions | gross pay × (INPS pension 23.81% + other INPS and INAIL 6.0%) |
| Italy: TFR | base pay ÷ 13.5 |
| Poland: employer social contributions | min(gross pay, cap) × (pension 9.76% + disability 6.50%) + gross pay × (accident 1.67% + Labour Fund 2.45% + FGŚP 0.10% + PPK 1.5% × participation 50%) |
| Poland: cap in euro | 282,600 PLN ÷ 4.2568 |
| Germany: employer social contributions | capped pension and unemployment contributions at the pension ceiling; capped health and care contributions at the health ceiling; insolvency and U2 levies; accident insurance on gross pay |
| Spain: employer social contributions | common contingencies, MEI, unemployment, FOGASA, training and accident contributions up to the maximum contribution base; solidarity contribution in progressive bands above that base |
| Loaded cost | gross pay + employer social contributions + TFR (Italy only) |

A month costs one twelfth of the loaded annual cost of everyone on the payroll at its end.

## FY2026: budget, actual and variance

- **Budget.** Set on 30 June 2025: the FTE on the payroll that day, by entity and department,
  grows in a straight line to the department's planned growth by month 12. Budget cost per FTE is
  the loaded cost per FTE of that opening population.
- **Actual.** The month-end payroll, as above.
- **Variance by department**, on average FTE (Af, Bf) and cost per FTE over the year (Ar, Br):
  - volume = (Af − Bf) × Br
  - rate = (Ar − Br) × Af
  - volume + rate = Af × Ar − Bf × Br = actual cost − budget cost, exactly.
- **Variance by entity.** Entity volume = (entity Af − entity Bf) × entity Br. The mix effect is
  the sum of department volumes minus the entity volume: positive when departments with a
  higher budget cost per FTE ran further ahead of plan. Entity rate is the sum of department
  rates. Volume + mix + rate = the entity variance.

**Why the rate effect is not pay inflation.** The source has one salary per person, so the
model applies it to every month (see [simplifications](#simplifications)). A rate
variance here comes from who was on the payroll: joiners paid less than the people they joined
lower the cost per FTE.

## FY2027: the forecast

Every entity × department cell starts from the payroll at 30 June 2026 (starting FTE S and cost
per FTE R) and runs month by month:

| Quantity | Rule |
|---|---|
| Monthly attrition a | FY2026 leavers' FTE ÷ average month-end FTE in FY2026 ÷ 12 × the scenario's attrition multiplier |
| Leavers(m) | FTE(m − 1) × a |
| Backfills(m) | Leavers(m − T) × replacement ratio, where T is the time to hire (2 months). Before month T + 1, the replacement ratio applies to S × a, the leavers of a steady month. |
| Growth hires(m) | S × planned annual growth × the scenario's growth multiplier ÷ 12 |
| Hires(m) | Backfills + growth hires; zero from the hiring-freeze month |
| FTE(m) | FTE(m − 1) − leavers + hires |
| Cost(m) | FTE(m) × R × FX × (1 + pay review from January 2027) × (1 + collective renewal from its month) ÷ 12 |
| Hiring cost(m) | hires × cost per hire, reported apart from people cost |
| Remediation(m) | from its start month: employee-level marginal loaded cost ÷ 12 × FX |
| FX | 1, except in Poland: the June 2026 EUR/PLN rate ÷ the scenario's rate. Polish pay is set in zloty and every Polish rule (the ZUS cap included) is in PLN, so the euro cost scales exactly |
| Collective renewal | the entity's rise from its month, only in scenarios that switch renewals on: 1.5% in Italy from November 2026, 2.0% in Germany and 1.0% in Spain from January 2027, none in Poland (illustrative) |

The pay-transparency-readiness-kit amounts are treated as annual gross-pay increases and allocated
pro rata to each employee on the FY2027 opening payroll, using current gross pay within the entity. Each employee's gross increase is
converted to a base-pay increase using their target bonus rate; the model then calculates fully loaded
cost before and after the increase using that employee's contribution bases and ceilings. Italy's
incremental TFR is included. This is a transparent allocation proxy because the upstream country-level
remediation totals do not identify which individual employees receive adjustments; it is not a substitute
for a category-level payroll remediation plan. FX is applied after the employee-level calculation.
Remediation is added from month 7 so that gaps are being closed before the first reports are due
in June 2027.

In the workbook, the backfill formula looks up the leavers of month m − T with `INDEX` over
the months to its left only. A range that included the current month would be a circular
reference.

### Scenarios

| Scenario | Attrition | Replacement | Growth | Hiring freeze | Remediation | Renewals | EUR/PLN |
|---|---:|---:|---:|---|---|---|---:|
| Base | × 1.0 | 90% | × 1.0 | none | none | off | 4.2568 |
| Hiring freeze | × 1.0 | 90% | × 0 | from October 2026 | none | off | 4.2568 |
| High attrition | × 1.3 | 90% | × 1.0 | none | none | off | 4.2568 |
| Pay equity first | × 1.0 | 90% | × 1.0 | none | from January 2027 | off | 4.2568 |
| Cost pressure | × 1.0 | 90% | × 1.0 | none | none | on | 4.00 |

The Settings sheet holds the same table: change a cell and the scenario sheets, the Scenarios
summary and the Dashboard follow. The Dashboard shows the scenario picked in Settings.

### Bridge from FY2026 to FY2027

For each scenario and entity, with FY2026 average FTE and cost per FTE (F₀, R₀) and the FY2027
equivalents (F₁, R₁) on payroll only:

- volume = (F₁ − F₀) × R₀
- rate = (R₁ − R₀) × F₁
- FY2026 cost + volume + rate + remediation = FY2027 people cost

The memo splits the base-case rate effect further: the pay review's own cost, computed from the
forecast, and the remainder, which is the lower cost per FTE of the June 2026 workforce.

## How far the forecast can be trusted

`src/backtest.py`, memo section 4.

- **Backtest.** At the end of each FY2026 month from September 2025, the base case's rules run with only what was
  known that day: attrition from the leavers so far (leavers' FTE over average month-end FTE, annualised), the cost
  per FTE of the people on the payroll that day, the FY2026 budget's growth, 90% of leavers replaced after
  TIME_TO_HIRE months. The run is set against the actual months that followed and against two naive forecasts:
  the origin month carried forward, and the budget. Error is the mean absolute percentage error by months ahead.
  Every person keeps one pay rate all year, so the test is about headcount, not pay.
- **Interval, leavers only.** 2,000 simulations per run. Per cell, a leaving rate per person-year is drawn from a
  gamma posterior on the leavers so far (shape leavers + ½, rate person-years: a Jeffreys prior); each month every
  person leaves with probability 1 - e^(-λ/12); backfills and growth follow the rules, in heads, converted with the
  cell's FTE per head and cost per FTE.
- **Interval with hiring pace.** On top, each simulated year hires at a multiple of the rules: e raised to the mean
  of the months-seen-so-far log ratios of actual to rule hires, resampled and centred, times √(months). The rules
  stay the centre; the months seen say how far hiring strays from them.
- **Coverage is reported, not assumed**: the share of runs whose actual remaining cost fell inside the 90% interval.
- **FY2027** gets both intervals from the full FY2026 year, with the pay review in January.

## FY2027 after the closed months: the 4+8 outlook

The budget for FY2027 is the base case, approved in June 2026. By the October close, four months
have happened. Their actuals (month-end FTE, leavers, hires and payroll cost by cell) are
**synthetic**: [`src/ytd.py`](../src/ytd.py) writes them from the June 2026 population with drivers
that depart from the plan on purpose (Customer Service attrition × 1.5, Tech hiring 40% of its
planned growth, pay 1.2% above June in Kraków and 0.4% in Munich) and rounds them as a payroll
extract would. The workbook holds them as values on the Actuals FY27 sheet, and the number of
closed months is counted from there: add a month and the outlook rolls forward.

For each cell, with k closed months:

| Quantity | Rule |
|---|---|
| Months 1 to k | the actuals |
| Monthly attrition a | leavers ÷ FTE, summed over the closed months (the plan's rate when k = 0) |
| Cost per FTE | the last closed month's run-rate: cost(k) × 12 ÷ FTE(k); from the pay review's month × (1 + review), unless already in the run-rate |
| Months k + 1 to 12 | the base case's rules from FTE(k): leavers, backfills of the leavers T months earlier (closed months included), planned growth |

Outlook against budget, by entity, with average FTE and cost per FTE (Fb, Rb budget; Fo, Ro outlook):
volume = (Fo − Fb) × Rb, rate = (Ro − Rb) × Fo, and volume + rate = the variance. With no closed
months the outlook is the base case, which a test checks.

## The headcount plan

The business sets the FTE it wants at 30 June 2027, as a change on 30 June 2026 by department
(Customer Service −3%, Tech +10%, Sales +5%, the rest flat: illustrative). A search opened after the
October close fills a post T months later, so until month p = k + T the plan has the outlook's
hires, already in the pipeline. From month p + 1, the same h hires each month for n = 12 − p months.
With q = 1 − a and F the FTE at month p, FTE after n months is F × qⁿ + h × (1 − qⁿ) ÷ a, so

  h = max(0, (target − F × qⁿ) × a ÷ (1 − qⁿ)), or (target − F) ÷ n with no attrition.

When h is positive the plan lands on the target exactly; when it is zero, the cell would close at
or above its target even without hiring, and the plan says so rather than proposing exits. Cost follows the outlook's cost per FTE; hiring cost is h ×
cost per hire. The workbook writes h as one formula with `POWER`, and the Reconciliation sheet
checks it for every cell.

## Payroll cash, month by month

`src/cash.py`; cfo_memo section 7; `reports/payroll_cash.csv`. The model accrues a twelfth of the year in every
month. Treasury pays on each country's payroll calendar, so the cash view takes the outlook's monthly accrual by
entity (actuals to the closed month, then the re-forecast) and re-times it, item by item.

1. **Split the accrual** into base pay, bonus, employer contributions and TFR, by the shares of the June 2026
   population (`cash.shares`).
2. **Base pay** follows the number of salaries: a normal month pays 12/14 of the accrual in Italy and Spain, and
   the extra salaries add 12/14 each in their months (Italy: July and December; Spain: December and June). The
   twelve months still sum to twelve twelfths. Germany and Poland pay twelve.
3. **Bonus** is paid once, in `BONUS_MONTH` (September), at FY2026's accrued amount; FY2027's bonus is paid after
   the year and is a liability at 30 June 2027.
4. **Contributions** are the entity's employer rate on the pay paid, lagged by `CONTRIBUTION_LAG`: one month in
   Italy, Poland and Spain, none in Germany. July's contributions are June 2026's. Spain computes them on the
   prorated pagas, so they follow the accrual rather than the cash. In Poland a profile re-times them for the
   calendar-year cap: employee by employee, pension and disability contributions stop once cumulative pay since
   January reaches the cap (`cash.pl_cap_profile`).
5. **TFR** in Italy goes monthly to the INPS Treasury Fund or a pension fund, a month later.

What it does not do: taxes and employee contributions withheld from pay are paid to the state 10 to 20 days after
the month and are left out, so the view is the employer's cost, not the whole cash cycle; the fourteenth is paid
on July's headcount, not on the year it accrued over; bonus contributions in Poland ignore the cap. The rules and
their status are W37-W45 in the [verification register](verification.md).

## The January pay review through a merit matrix

`src/pay_review.py`; cfo_memo section 8; `reports/pay_review.csv`. The forecast gives every employee of an entity the
same rise. This section prices the alternative most employers use, on the 3,443 people employed on 30 June 2026.

1. **The matrix.** Each employee's rise is the entity's budget percentage times a multiple set by rating (1 to 5)
   and position in range (compa-ratio bands below 0.90, 0.90-0.97, 0.97-1.03, 1.03-1.10, 1.10 and above); rating 1
   gets nothing. The multiples are illustrative, the shape of a common matrix. Per entity they are scaled so the
   base-pay budget equals the flat review's to the cent: the question is only where the money goes.
2. **Ranges move with the budget.** Range midpoints rise by the entity's percentage, so a flat review leaves every
   compa-ratio where it is and the matrix moves each one by (1 + own rise) / (1 + budget).
3. **Cost.** Every rise is priced employee by employee with `employer_cost.marginal_total`, bonus moving with base
   pay, so contribution ceilings, Spain's solidarity bands and Italy's TFR apply at each person's own pay.
4. **The gender gap.** Within groups of the same entity, level and department, where women's average salary is
   below men's: (men's mean - women's mean) × number of women, summed. The share closed compares the matrix with a
   flat review. This is a diagnostic, not the pay-transparency kit's measure, which prices the remediation
   scenario.
5. **The placebo.** A matrix that pays the bottom of a range more compresses every difference inside it, so it
   narrows a gap even when gender says nothing about pay. Gender is reshuffled at random inside each group 200 times
   (seeds 2028 to 2227, `numpy.random.default_rng`), and the same matrix is applied: the real share closed is read
   against that distribution. The trade-off figure repeats this for a family of matrices that lean harder and
   harder on position in range (100 reshuffles per point).
6. **Pay for performance** is the average rise of ratings 4 and 5 against rating 3.

What it does not do: ranges are taken as they are in the source file, a rise above the range maximum is not
capped or paid as a lump sum, promotions in January are ignored, and the matrix is not carried into the forecast
or the workbook. The rule that the base-pay budget is held per entity is tested in `tests/test_pay_review.py`.

## Checked against public data

`src/public_data.py`, cfo_memo section 9. The company is synthetic; three of the model's choices are set against
what Eurostat measures for the business economy of the same four countries. Snapshots in `data/public/eurostat`,
written by `src/fetch_eurostat.py` and pinned by checksum; the build reads them and never calls the API.

| Check | Model side | Eurostat side | Why this comparison, and its limit |
|---|---|---|---|
| On-costs | Employer contributions and TFR over loaded cost, 30 June 2026 payroll; and the same rules with no ceiling | Share of non-wage costs in total labour cost (`lc_lci_lev`, `D2-D4_MD5_RAT`), latest year | The model prices statutory contributions only, so it should sit below. A gap larger than the ceilings explain is a list of costs to ask payroll about, not an error to tune away |
| Cost levels | Loaded cost per FTE relative to Milan | Total hourly labour cost relative to Italy (`D1_D4_MD5`) | Per FTE and per hour differ where hours differ; national averages mix every occupation, a multinational's mix is not the country's |
| Pay review | The January review (`MERIT`) | Wages and salaries index, average change on a year earlier over the last four published quarters (`lc_lci_r2_q`, `D11`, not seasonally adjusted); HICP for context | Market wage growth includes drift and composition, not only reviews. Matching the market is priced on gross pay with the entity's average on-cost for six months |
| How far last year's market guides next year's | | At every quarter-end from 2001-Q4 with four quarters after it, the next four quarters' average change minus the last four's | Windows overlap, so the 95 runs are not 95 independent tests. The range is taken on the four countries' misses summed in euros, because countries miss together |

What it does not do: the comparison does not recalibrate the model. A real budget takes its on-costs from the
payroll provider and its review budget from a reward survey for the roles it hires; Eurostat says where to look.

## Three engines, one answer

A third engine runs in the browser: the [memo's scenarios](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/fy2027/)
recomputes `forecast()`, `summary()`, `outlook()`, `plan()` and `outlook_summary()` for any choice of levers, and
what one employee costs in four countries (`src/employer_cost.py`). `tests/js/check_engine.mjs` compares it with the
model on 43,035 values (thirteen scenarios, six outlooks and plans with different closed months, targets, time to hire
and pay review months, 68 pay levels around every ceiling) in CI. An
employer's own staff has its own engine, below.

- The pandas model and the workbook are built from the same `config.py`. The workbook holds no
  pasted results except the Python column of the Reconciliation sheet.
- The Reconciliation sheet compares Python and formula values for every entity × department
  × month of the actuals, the budget, the variance, the drivers, each scenario, the Scenarios
  summary, the Dashboard, a sample of employees, each country's total cost, the closed months, the outlook, the
  headcount plan and the outlook against budget: 1704 checks. A value matches within
  1 part in 10⁹. The sheet also counts Polish salaries below the minimum wage (none).
- `openpyxl` writes formulas without results. CI recalculates the whole workbook with
  LibreOffice and [`check_workbook.py`](../src/check_workbook.py) fails on any mismatch and on
  any formula error anywhere. Locally, the test suite builds a sample workbook (two stayers,
  leavers and joiners per department) and calculates it with the pure-Python `formulas`
  package. A test changes one Python value by a millionth and checks the mismatch is caught.
- Excel details that matter: no dynamic arrays, `SUMIFS` with `"<="&date` criteria (dates are
  whole numbers, so the text conversion is exact), and full calculation on load.

The one-page PDF brief is a rendered companion to `deliverables/brief.html`, not a separate
calculation source. Regenerate it with `python tools/render_brief.py`; the renderer enforces a
single A4 page and records the HTML source hash in `deliverables/brief.pdf.sha256`.

## An employer's own budget

The [People budget tool](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/) prices a real staff list person by person, because an employer knows
who gets a raise and whose contract ends; the memo's model works by cells of country and department. The rules are
written once in `src/staff_plan.py` and again in `web/plan.js`; `tests/js/check_plan.mjs` runs both on twenty invented
employers (mixed calendars, part-timers, mid-month dates, freezes, ceilings) and compares every month of every cell.

- **Each month follows its own calendar year.** A budget from July 2026 uses the 2026 ceilings until December and the
  2027 ones after. Where 2027 is not published, 2026 stays (register, W50 to W54). Later years use the latest known.
- **A month costs a twelfth of the yearly cost**, at the pay and the rules of that month, times the share of the
  month's days the person is employed. Contributions are computed on annual pay against annual ceilings.
- **Raises** apply to the people they name, in the order of their months; a new salary set for one person replaces the
  earlier ones. Raises and hires dated on or before the staff list are ignored: they are already in it. People hired
  during the year do not get raises.
- **Unplanned leavers** are a yearly rate, by department if wanted: a twelfth of it each month takes the same share
  off everyone's cost. The share replaced comes back at the same pay after the months to hire. People who leave on a
  known date go in one by one instead.
- **The bridge** adds one step at a time (rules, dates, raises, hires, leavers), so the steps add up exactly; a
  different order would move a little between neighbours.
- **Actuals** replace the forecast for a month only when every department with a cost in it has a figure, and the
  months before it are closed. The open months keep the plan: the tool does not guess that an overrun continues.
- **Recruiting cost** stays apart from payroll, as in the memo.

## Simplifications

Stated here so a reviewer can judge them; each one is where a real budget would use payroll data.

- **One salary for the year.** The source has one salary per person, and the model applies it
  to every month of FY2026. There is no pay history.
- **Bonus at target**, accrued evenly, no performance multiplier. Only the cash view times its payment.
- **TFR on base pay only**, no revaluation of the fund and no transfer to pension funds.
- **The Polish cap is applied to annualised pay.** In payroll it applies to pay in a calendar
  year, and contributions stop in the month the cap is reached. The model spreads them evenly,
  ignores that the fiscal year straddles two calendar years, and caps joiners and leavers on
  their annualised pay rather than on what they earned in the year. The cash view (above) re-times
  the contributions for the calendar-year cap; the accrual does not.
- **The Italian pension ceiling in the People budget tool** is one switch for everyone in Italy, off to begin with:
  the file does not say who was first insured after 1995.
- **Ceilings the model leaves out**, which overstate the cost of high earners a little: the German accident
  insurance is charged on all pay, while each Berufsgenossenschaft caps it at its own maximum annual earnings; the
  Italian IVS contribution has a ceiling for people first insured after 1995, and 0.50 points of it are offset
  against the TFR, neither of which the model applies.
- **One exchange rate a scenario** for the whole year. The Cost pressure scenario prices Polish pay at
  4.00 PLN per euro; a finance team would budget at its own planning rate.
- **Renewals as one rise on the whole payroll**, from one month. A real renewal raises minimums by
  grade, and personal supplements may absorb part of it.
- **The outlook keeps the plan's rules after the closed months**: only attrition and cost per FTE
  are re-based. A finance team would also revisit growth and the time to hire.
- **Not modelled:** overtime, holiday accruals, benefits in kind, severance on exit, reduced
  contributions for particular hires, and contractors.
- **FTE, not positions.** The forecast moves fractional FTE, as a driver-based plan does;
  position control would round them to people.
- **Synthetic company.** The budget, growth plans, pay review, renewals, replacement ratio, cost per
  hire, the closed months of FY2027 and the headcount plan are invented (see the register).

The browser simulator's remediation roster is a synthetic calculation input containing only country, job level, base pay and gross pay. It carries no employee identifiers and is not a production employee dataset.
