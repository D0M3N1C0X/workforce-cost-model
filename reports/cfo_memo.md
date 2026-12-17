# FY2027 people cost: Italy, Poland, Germany and Spain

**Scope:** IT · Milan, PL · Kraków, DE · Munich and ES · Barcelona, 3,311 FTE on average in FY2026
**Model:** fully loaded cost per employee, FY2026 budget against actual, FY2027 month by month under five scenarios, the outlook after October and a headcount plan, in a live Excel model reconciled with pandas
**Data:** synthetic, the organisation analysed in [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics); rates and caps for 2026 from the sources in [docs/verification.md](../docs/verification.md)

> Fiscal years run July to June. The budget, growth plans, pay review, renewals, cost per hire, the July-October 2026 actuals and the headcount plan are invented for the demonstration; the employer-cost rules are real and dated.

## The answer

- **FY2026 closed €9.9M (5.6%) over budget, at €185.5M.** Headcount ran ahead of plan: volume added €10.3M, the department mix €0.09M, while cheaper joiners saved €0.50M.
- **FY2027 costs €192.9M in the base case (+4.0%).** More FTE add €4.6M: the year opens with the headcount FY2026 closed on, and Customer Service, Tech and Sales keep growing. Cost per FTE adds €2.8M, where the January pay review (2.5% in Italy, 5.0% in Poland, 3.0% in Germany and 3.0% in Spain) adds €3.2M and the lower cost per FTE of the June 2026 workforce takes back €0.3M.
- **Read it as a range: €184.4M to €207.0M.** Run month by month through FY2026, the same rules were 0.7% off a month ahead and 4.4% nine months ahead, far closer than the budget but barely better than carrying the last month forward: hiring, not leavers, moves this payroll (section 4).
- **A hiring freeze from October would cut FY2027 to €182.6M** (−1.6%), but the year would close with 411 fewer FTE than the base case: a capacity decision, not a finance one.
- **Higher attrition barely moves payroll but costs in hiring.** With attrition 30% higher (5.0 points), vacancies offset the backfills, while recruitment rises to €2.49M (€0.52M more).
- **Starting to close pay gaps in January 2027, before the first pay-transparency reports are due, adds €1.19M to FY2027** and €2.38M in every full year after, loaded with employer costs. The gaps come from [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit).
- **Collective renewals and a stronger zloty would add €4.45M**, to €197.3M: renewals of 1.5% in Italy from November, 2.0% in Germany from January and 1.0% in Spain from January, and 4.00 zloty to the euro instead of 4.2568, which alone adds €3.12M to Polish pay set in zloty.
- **After October, FY2027 is heading for €193.1M, €0.18M over budget, for the wrong reasons.** 10 fewer FTE than planned on average save €0.60M; a higher cost per FTE adds €0.77M, 74% of it in Kraków. More leavers also lift recruitment to €2.28M (€0.31M over budget).
- **Landing on the June 2027 headcount plan, 3,433 FTE, takes 64 hires a month from January** and adds €1.15M to the outlook's payroll: searches for those posts have to open now.
- **The bank does not see a twelfth a month.** Sep 2026 pays €22.0M (bonus), December €18.5M (Italy's tredicesima, Spain's paga extra) against €16.1M accrued on average; by Dec 2026 cash runs €7.4M ahead of the P&L (section 7).

## 1. FY2026: where the budget went

![Budget and actual FTE](figures/01_fte_budget_actual.svg)

![Variance bridge](figures/02_variance_bridge.svg)

| Employer | Budget | Actual | Volume | Mix | Rate | Variance |
|---|---:|---:|---:|---:|---:|---:|
| IT · Milan | €57.7M | €60.8M | €3.51M | €0.06M | −€0.51M | €3.06M (5.3%) |
| PL · Kraków | €43.6M | €46.3M | €2.79M | €0.12M | −€0.17M | €2.74M (6.3%) |
| DE · Munich | €49.6M | €52.6M | €2.84M | −€0.06M | €0.17M | €2.94M (5.9%) |
| ES · Barcelona | €24.6M | €25.8M | €1.19M | −€0.03M | €0.01M | €1.17M (4.8%) |

*Volume: FTE above plan at budget cost per FTE. Mix: departments with higher cost per FTE grew more. Rate: actual against budget cost per FTE, at actual FTE.*

The five largest overruns by department:

| Employer | Department | Budget FTE | Actual FTE | Variance | of which volume |
|---|---|---:|---:|---:|---:|
| IT · Milan | Operations | 226 | 245 | €1,019k | €1,127k |
| DE · Munich | Operations | 159 | 173 | €955k | €1,004k |
| PL · Kraków | Tech | 164 | 180 | €735k | €873k |
| PL · Kraków | Operations | 262 | 283 | €631k | €824k |
| IT · Milan | Sales | 112 | 119 | €626k | €390k |

All 24 departments ran above planned FTE. The largest overruns were in Operations (IT · Milan), Operations (DE · Munich) and Tech (PL · Kraków), where extra headcount met a high cost per FTE.

## 2. What a fully loaded employee costs

| Employer | Cost per FTE, June 2026 | Employer social contributions | TFR | Contribution rules |
|---|---:|---:|---:|---|
| IT · Milan | €59,382 | 29.8% of gross pay | 7.0% of gross pay | INPS pension 23.81%, other INPS and INAIL 6.0% (illustrative), TFR at base pay / 13.5 |
| PL · Kraków | €41,727 | 20.7% of gross pay | - | ZUS pension 9.76% and disability 6.50% up to the annual cap; accident 1.67%, Labour Fund 2.45%, FGŚP 0.10%, PPK 1.5% on 50% of pay |
| DE · Munich | €74,887 | 20.8% of gross pay | - | pension and unemployment 10.6% up to €101,400; health, additional contribution and care 10.55% up to €69,750; levies 0.59%, accident 1.08% (illustrative) |
| ES · Barcelona | €53,371 | 29.8% of gross pay | - | common contingencies and MEI 24.35%, unemployment, FOGASA and training 6.3%, AT/EP 1.5%, up to €61,214; solidarity contribution above it |

*Gross pay is base pay at contracted FTE plus target bonus. In Poland, 79 of 1,362 employees earn above the 2026 cap of 282,600 PLN (€66,388 at 4.2568 PLN per euro), so their pension and disability contributions stop part-way through the year. Ceilings bite harder elsewhere: 226 of 842 German employees earn above the health and care ceiling, and 64 of 569 Spanish ones above the maximum base, where the solidarity contribution takes over at a much lower rate.*

## 3. FY2027 under five scenarios

![Scenario costs](figures/03_scenario_costs.svg)

| Scenario | People cost | Change vs FY2026 | Average FTE | Closing FTE | Hires | Hiring cost | Remediation |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | €192.9M | +4.0% | 3,389 | 3,391 | 563 | €1.97M | - |
| Hiring freeze | €182.6M | −1.6% | 3,207 | 2,980 | 126 | €0.44M | - |
| High attrition | €192.4M | +3.7% | 3,380 | 3,375 | 713 | €2.49M | - |
| Pay equity first | €194.1M | +4.6% | 3,389 | 3,391 | 563 | €1.97M | €1.19M |
| Cost pressure | €197.3M | +6.4% | 3,389 | 3,391 | 563 | €1.97M | - |

*People cost = payroll plus pay-equity remediation; hiring cost is shown apart. Scenario settings: Base - attrition x1.0, replacement 90%, growth x1.0; Hiring freeze - attrition x1.0, replacement 90%, growth x0.0, freeze from month 4; High attrition - attrition x1.3, replacement 90%, growth x1.0; Pay equity first - attrition x1.0, replacement 90%, growth x1.0, remediation from month 7; Cost pressure - attrition x1.0, replacement 90%, growth x1.0, collective renewals, 4.00 PLN per euro.*

![FTE paths](figures/04_fte_paths.svg)

FY2026 attrition was 16.9% in Italy, 18.2% in Poland, 14.1% in Germany and 15.6% in Spain. The forecast backfills 90% of leavers after 2 months, so each extra point of attrition adds about €105k of recruitment cost at the assumed cost per hire.

## 4. How far the forecast can be trusted

A forecast is only worth what it would have got right. So the base case's rules were run at the end of every month of FY2026 from September 2025, with only what was known that day: the leavers so far, the cost per FTE of the people then on the payroll, the growth in the budget then in force. Each run is set against the months that followed, and against two forecasts anyone could make: the last month carried forward, and the budget.

![Forecast errors by months ahead](figures/06_forecast_errors.svg)

- **The rules are 0.7% off one month ahead and 4.4% off 9 months ahead.** The budget is 6.2% to 7.0% off at every distance: it was set for a company that was not going to grow as fast as this one did.
- **They beat the last month carried forward, but only just** (0.8% and 4.9%). Leavers and backfills are not what moves this payroll: hiring is.
- **7 of 9 runs came in under what happened**, all of them from origins before April: the company hired for months at about twice what its rules expect, then slowed. A forecast that only replaces leavers cannot see that coming.
- **An interval that only counts who leaves is false comfort.** Simulating every person's chance of leaving, with the uncertainty on the rate itself, gives intervals of a few tenths of a percent; the months that followed fell inside 1 of 9. Adding how far hiring strayed from the rules in the months seen so far brings it to 6 of 9, with every miss on the long runs, where a hiring surplus has months to build up.
- **So FY2027 is €192.9M, and a fair 90% range is €184.4M to €207.0M**, wider above than below: hiring can overshoot the rules by more than it can fall short of them. Counting leavers alone would say €192.4M to €193.3M: too narrow to budget on, as the backtest shows. Even the wider range missed the longest runs, so read it as a floor on the uncertainty, not a ceiling.

*Backtest: the base case's rules (attrition from the leavers so far, annualised; 90% of leavers replaced after 2 months; budget growth) from each month-end to June 2026; actuals are the source organisation's own months, with every person on the same pay rate all year. Interval: 2,000 simulations per run; each month every person leaves with the cell's probability, drawn from a gamma posterior on the leavers so far; with hiring pace, each simulated year hires at a multiple of the rules drawn from the spread of actual against rule hires in the months seen so far. Code: src/backtest.py.*

## 5. FY2027 after October: outlook against budget

![Outlook against budget](figures/05_outlook_bridge.svg)

| Employer | Budget | July-October: actual against budget | Outlook | Variance | Volume | Rate | Hiring cost, outlook (against budget) |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | €62.3M | −€0.04M | €62.1M | −€0.19M (−0.3%) | −€0.19M | −€0.01M | €0.81M (+€0.11M) |
| PL · Kraków | €48.7M | +€0.16M | €49.1M | +€0.42M (+0.9%) | −€0.15M | +€0.57M | €0.59M (+€0.08M) |
| DE · Munich | €55.5M | +€0.04M | €55.5M | +€0.04M (+0.1%) | −€0.17M | +€0.21M | €0.62M (+€0.10M) |
| ES · Barcelona | €26.4M | −€0.02M | €26.4M | −€0.09M (−0.3%) | −€0.09M | €0.00M | €0.25M (+€0.02M) |

*Budget: the base case approved in June 2026. Outlook: actuals to October, then the base case's rules from where the year has got to, with the closed months' attrition and the last month's cost per FTE (4+8). The 4 closed months are synthetic: Customer Service losing 50% more people than in FY2026, Tech hiring 40% of its planned growth, pay in Kraków drifting 1.2% above June. The variance splits like FY2026's: volume at budget cost per FTE, rate at outlook FTE.*

## 6. The headcount plan

| Employer | Target, June 2027 | Outlook, June 2027 | Plan hires a month | Hires in FY2027 | Hiring cost | Payroll against outlook |
|---|---:|---:|---:|---:|---:|---:|
| IT · Milan | 1,049 | 1,031 | 20.0 | 221 | €0.88M | +€0.38M |
| PL · Kraków | 1,153 | 1,131 | 23.6 | 260 | €0.65M | +€0.34M |
| DE · Munich | 737 | 727 | 12.1 | 134 | €0.67M | +€0.28M |
| ES · Barcelona | 494 | 486 | 8.4 | 92 | €0.28M | +€0.15M |

*Targets against June 2026: Customer Service −3%, Tech +10% and Sales +5%, the rest flat (illustrative). Searches opened after the October close fill posts 2 months later; until then the outlook's backfills arrive. From then, the same hires each month: (target - FTE × q^n) × a / (1 - q^n), with a the monthly attrition, q = 1 - a and n the months left. The largest asks: Customer Service in Poland, 8.3 a month, Customer Service in Italy, 6.7 a month and Customer Service in Germany, 5.5 a month.*

## 7. Payroll cash, month by month

The P&L accrues a twelfth of the year in every month; the bank pays on each country's payroll calendar. FY2027 pays €192.5M against €193.1M accrued, but not evenly: **Sep 2026 pays €22.0M, €6.2M more than it accrues**, and by Dec 2026 cash has run €7.4M ahead of the P&L, a gap the second half of the year gives back. Over the year cash is €0.56M below the accrual: FY2027's bonus, paid after it closes, is larger than FY2026's, and June 2027's contributions leave in July.

| Month | P&L accrual | Payroll cash | Difference | Cumulative |
|---|---:|---:|---:|---:|
| Jul 2026 (closed) | €15.8M | €17.2M | +€1.37M | +€1.37M |
| Aug 2026 (closed) | €15.8M | €15.1M | −€0.76M | +€0.62M |
| Sep 2026 (closed) | €15.8M | €22.0M | +€6.15M | +€6.77M |
| Oct 2026 (closed) | €15.8M | €15.5M | −€0.32M | +€6.46M |
| Nov 2026 | €15.8M | €14.1M | −€1.71M | +€4.75M |
| Dec 2026 | €15.8M | €18.5M | +€2.67M | +€7.42M |
| Jan 2027 | €16.3M | €15.5M | −€0.87M | +€6.55M |
| Feb 2027 | €16.4M | €14.7M | −€1.70M | +€4.84M |
| Mar 2027 | €16.4M | €14.7M | −€1.70M | +€3.14M |
| Apr 2027 | €16.4M | €14.7M | −€1.70M | +€1.44M |
| May 2027 | €16.4M | €14.7M | −€1.70M | −€0.26M |
| Jun 2027 | €16.4M | €16.0M | −€0.30M | −€0.56M |
| **FY2027** | **€193.1M** | **€192.5M** | **−€0.56M** |  |

*Why the months differ. Sep 2026: FY2026's bonus, paid once after the year closes (illustrative month), with its contributions the same month in Germany and the next elsewhere. Dec 2026: Italy's tredicesima and Spain's Christmas paga extraordinaria. Jul 2026: Italy's quattordicesima, and June's Italian and Polish contributions. Jun 2027: Spain's second paga. The months between pay a fourteenth of annual base in Milan and Barcelona and no bonus anywhere, so cash runs below the accrual. In Kraków, pension and disability contributions stop once a high earner's pay reaches the annual cap (79 people above it), so autumn pays less and January more. Contributions are paid by the 16th of the following month in Italy (F24), the 15th in Poland (ZUS), the third-last banking day of the same month in Germany, and the following month in Spain; Milan's TFR goes monthly to the INPS Treasury Fund or the employee's pension fund. Taxes and employee contributions withheld from pay leave later still and are not in these figures. Rules, sources and status in [docs/verification.md](../docs/verification.md); the figures by entity in [payroll_cash.csv](payroll_cash.csv).*

## 8. The January 2027 pay review: a matrix, priced

The forecast gives everyone in an entity the same rise. Spent through a merit matrix instead (more for a better rating, more for a salary low in its range, nothing for a rating of 1) **the same base-pay budget, €4.79M, costs €11k a year more** once every ceiling is applied: the money moves towards lower salaries, which pay contributions in full. It reaches the people it is meant for: **the share paid below 0.90 of their range midpoint falls from 15.6% to 12.8%**, while ratings 4 and 5 still get 1.36 times the rise of a 3 (1.39 for a matrix on rating alone).

**It is not a pay-equity remediation.** Women sit lower in their ranges in this workforce, so they get 3.77% on average against 3.49% for men, and the gap inside the same entity, level and department falls from €1.64M after a flat review to €1.46M: **11.1% closed.** But a matrix that pays the bottom of a range more compresses every difference inside it. With gender reshuffled at random inside each group, 200 times, the same matrix closes 9.1% of the gap that chance leaves (95th percentile 12.8%): the real figure sits inside the range compression alone produces. Ratings do neither harm nor good here (a matrix on rating alone closes 0.6%). Leaning harder on position does not change the picture: with the bottom of the range getting 20 times the top, 28% is closed against 24% by chance.

![The pay review's trade-off](figures/07_pay_review.svg)

| Employer | Budget | No rise (rating 1) | Highest rise | Below 0.90, now | After the matrix | Gender gap, flat review | With the matrix | Loaded cost against flat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IT · Milan | 2.5% | 61 | 5.9% | 16.5% | 14.4% | €0.45M | €0.43M | +€0.4k |
| PL · Kraków | 5.0% | 59 | 11.8% | 15.3% | 11.5% | €0.40M | €0.30M | +€6.0k |
| DE · Munich | 3.0% | 39 | 7.0% | 15.0% | 12.8% | €0.54M | €0.51M | +€2.6k |
| ES · Barcelona | 3.0% | 27 | 7.1% | 15.2% | 12.6% | €0.25M | €0.23M | +€2.5k |

*The matrix multiplies each entity's budget percentage by rating (1 to 5) and position in range (compa-ratio bands below 0.90, 0.90-0.97, 0.97-1.03, 1.03-1.10, 1.10 and above), then is scaled so each entity spends exactly the flat review's base-pay budget; ranges move by that percentage, so a flat review leaves every compa-ratio where it is. The gender gap is the sum, over groups of the same entity, level and department where women are paid less on average, of the difference in average salary times the number of women; it is not the pay-transparency kit's measure, which prices the remediation scenario. Loaded cost is priced employee by employee with every ceiling; the rise applies from January 2027, half of FY2027. Computed in pandas (`src/pay_review.py`, `reports/pay_review.csv`), not in the workbook.*

## 9. Checked against public data

The company is synthetic; the four economies it works in are not. Eurostat measures what employers in each country actually pay, so three of the model's choices can be set against it: the on-costs on top of pay, the cost gap between the four cities, and the January pay review. Business economy without public administration, 2025 levels; snapshots of `lc_lci_lev`, `lc_lci_r2_q`, `prc_hicp_aind` in [data/public/eurostat](../data/public/eurostat), pinned by checksum.

**On-costs: the model sits below Eurostat everywhere, as it should, and far below only in Germany.** The model prices statutory contributions; Eurostat also counts the costs employers carry on their own account (sick pay they pay themselves, occupational pensions, training, other costs). The gap is 1.2 points in Italy, 0.9 points in Poland and 3.2 points in Spain; in Germany it is 6.3, and the contribution ceilings explain only 1.3 of it. The rest is a question for the German payroll provider before the budget is signed: what the company pays beyond the statutory contributions.

| Employer | Non-wage share, model | Model without ceilings | Eurostat 2025 | Gap, points |
|---|---:|---:|---:|---:|
| IT · Milan | 26.9% | 27.1% | 28.1% | 1.2 |
| PL · Kraków | 17.1% | 17.5% | 18.0% | 0.9 |
| DE · Munich | 17.2% | 18.6% | 23.5% | 6.3 |
| ES · Barcelona | 23.0% | 24.3% | 26.2% | 3.2 |

**Cost levels: this company's pay scale is flatter than the four economies.** Against Milan, a Munich FTE costs 1.26 times as much in the model and an hour of work 1.41 times as much in Germany; Kraków is at 0.70 against 0.60, Barcelona at 0.90 against 0.82. That is what a multinational usually looks like, paying above the local average where the average is low, but it is the first thing to check on a real payroll: per FTE and per hour are not the same unit when hours differ between countries.

**Pay review: Kraków's January budget is below its market.** Wages and salaries rose 2.2% in Italy, 6.7% in Poland, 3.4% in Germany and 3.8% in Spain from 2025-Q3 to 2026-Q2 on a year earlier, against reviews of 2.5%, 5.0%, 3.0% and 3.0% (inflation in 2025: 1.7%, 3.3%, 2.3% and 2.7%). Matching each market from January would cost −€92.2k in Italy, +€391.3k in Poland, +€102.3k in Germany and +€107.3k in Spain, +€508.6k in all, most of it in Kraków: the pay drift the outlook already sees there (section 5) is the market pulling.

**And last year's market is a rough guide to next year's.** Carried forward at every quarter-end from 2001-Q4 to 2025-Q2 (95 runs, overlapping) and set against the four quarters that followed, it missed by a median of 0.9 points in Italy, 1.2 points in Poland, 0.9 points in Germany and 1.2 points in Spain. Priced on this payroll from January, the four together, keeping pace with the market costs −€1.33M to +€2.30M in FY2027 in nine years out of ten, and +€2.89M at worst (a forecast made at the end of 2021-Q4, before 2022's wage catch-up). It is small next to the hiring range of section 4, which is why the interval there holds pay still: hiring, not pay, decides where FY2027 lands.

*Eurostat tables `lc_lci_lev` (hourly labour cost and the non-wage share, `B-S_X_O`), `lc_lci_r2_q` (wages and salaries index, `B-S`, change on the same quarter a year earlier, not seasonally adjusted; 2026-Q2 provisional) and `prc_hicp_aind` (HICP, all items). The model's non-wage share is employer contributions and TFR over loaded cost for the 30 June 2026 payroll; bonus counts as pay in both. Matching the market prices the difference between the market's growth and the review on gross pay with the entity's average on-cost, for six months; the range adds each quarter-end's miss, summed across the four countries before taking the 5th and 95th percentiles. `src/public_data.py`, refreshed by `src/fetch_eurostat.py`.*

## 10. Recommendations

1. **Set the FY2027 budget at the base case plus pay-equity remediation, €194.1M.** The first pay-transparency reports cover 2026 pay and are due in June 2027; gaps that are neither justified nor closed within six months lead to a joint pay assessment.
2. **Control headcount by position, month by month.** The FY2026 overrun was volume, and actual FTE was already more than 2% above plan by August 2025.
3. **Treat a hiring freeze as an operating decision.** It saves money only by ending the year 411 FTE short.
4. **Price attrition in the budget.** Recruitment cost rises with every leaver, even when payroll does not.
5. **Replace the illustrative rates with the payroll provider's:** other INPS contributions and INAIL, the Polish accident rate, PPK participation, the German insurer's additional contribution and accident rate, the Spanish AT/EP tariff, and cost per hire.
6. **Re-forecast every month from the run-rate.** After October the year is close to budget only because vacancies hide a rising cost per FTE; Kraków's pay drift needs an answer before the January review.
7. **Open the plan's searches now.** A post opened after the October close is filled in January at the earliest.
8. **Budget a range, not a point: €184.4M to €207.0M for FY2027.** Hiring pace, not attrition, decides where in it the year lands; review it with the monthly re-forecast.
9. **Fund the cash, not the accrual.** Treasury should plan for €22.0M in Sep 2026 and up to €7.4M paid ahead of the P&L by Dec 2026; a monthly cash forecast built from a twelfth of the budget misses both.
10. **Run the January 2027 review through a matrix, and budget pay equity separately.** The matrix reaches salaries low in their range for €11k a year more, but closes no more of the gender gap than compression would: the remediation scenario stays in the budget.
11. **Ask the German payroll provider what is paid beyond statutory contributions, and price Kraków's review against its market.** Munich's on-costs sit 6.3 points below what German employers pay; matching Kraków's market from January costs €391k.

## 11. Method and limits

- **Two engines, one answer.** Every figure is computed in pandas and again by live formulas in [the workbook](../deliverables/workforce_cost_model.xlsx); its Reconciliation sheet checks each pair, and CI recalculates the workbook with LibreOffice.
- **Month-end population.** FTE and cost are counted on the payroll at each month end, from hire and exit dates.
- **Simplifications, stated.** Salaries as at 30 June 2026 apply to every month; bonus is paid at target; TFR accrues on base pay; one cap and one exchange rate apply to the whole year; overtime, leave and benefits in kind are not modelled. Full list in [docs/method.md](../docs/method.md).
- **Closed months are synthetic.** The July-October actuals are written by `src/ytd.py` from the June 2026 population with drivers that depart from the plan on purpose; they show the method, not a fact.
- **2027 ceilings not yet in the forecast.** Germany's and Poland's ceilings for 2027 are published (€106,200 and €76,500 a year in Germany, 300,990 PLN in Poland); applied from January 2027 they would add about €91k in Munich and €24k in Kraków to FY2027, 0.06% of the base case. Spain's 2027 ceiling is not yet published; Italy's rates have no ceiling in this model.
- **Not payroll or tax advice.** Rates and caps carry their source and status in [docs/verification.md](../docs/verification.md).

