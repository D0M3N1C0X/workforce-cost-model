<a href="https://d0m3n1c0x.github.io/workforce-cost-model/simulator/"><img src="site-assets/cover.svg" alt="What will people cost next year? €192.9M in the base case, somewhere from €184.4M to €207.0M." width="100%"></a>

<p align="center">
  <a href="https://d0m3n1c0x.github.io/workforce-cost-model/simulator/"><b>Budget your own staff</b></a> ·
  <a href="https://d0m3n1c0x.github.io/workforce-cost-model/">Read the CFO memo</a> ·
  <a href="https://github.com/D0M3N1C0X/workforce-cost-model/raw/main/deliverables/workforce_cost_model.xlsx">Excel model</a>
</p>

<p align="center"><sub>Runs on <b>Velatura</b>, the fictional company this portfolio's HR projects share: 4,000 people in Milan, Kraków, Munich and Barcelona, one employee file, one org chart (<a href="https://github.com/D0M3N1C0X/hr-people-analytics/tree/main/data#org---the-organisation-the-portfolio-shares">the register</a>). <a href="https://d0m3n1c0x.github.io/cases/one-organisation.html">Read them as one story</a>.</sub></p>

<p align="center">
  <a href="https://github.com/D0M3N1C0X/workforce-cost-model/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/D0M3N1C0X/workforce-cost-model/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-0071e3">
  <img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-6e6e73">
</p>

<!-- portfolio-status:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
> **Status: synthetic demo.** The employer-cost rules are real and the workbook matches pandas. The payroll is invented, and one year of history is a short test for a forecast. Last checked: 21 December 2026.
<!-- portfolio-status:end -->

## Why this matters

People are most of the cost base, and the budget for them is usually a spreadsheet nobody can audit: an
average salary times a headcount, a percentage for "on-costs", and a variance explained after the fact. This model
answers the questions a finance director actually asks, for an employer in **Milan, Kraków, Munich and
Barcelona**, **as HR and finance
would build it together**: what does one person really cost in each country, why did last year's people budget
overrun, what will next year cost if we freeze hiring, lose more people, sign a renewal or start closing pay gaps, and
once the year is under way, where is it heading and how many people do we have to hire to land on plan?

> **Synthetic company, real rules.** The employees are the organisation analysed in
> [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics); the budget, growth plans, pay review,
> renewals, the July-October 2026 actuals and the headcount plan are invented. Italian, Polish, German and Spanish employer costs follow the 2026 rules, ceiling by ceiling,
> each with its source and status in the [verification register](docs/verification.md). Not payroll or tax advice.

## The answer, for the finance director

| | |
|---|---|
| **FY2026 closed €9.9M (5.6%) over budget, at €185.5M**, for 3,311 FTE on average in four countries. Volume explains it: headcount ahead of plan added €10.3M. | **A fully loaded employee costs €74,887 per FTE in Munich, €59,382 in Milan, €53,371 in Barcelona and €41,727 in Kraków.** Ceilings matter: 226 German employees earn above the health and care ceiling, 64 Spanish ones above the maximum base, 79 Polish ones above the ZUS cap. |
| **FY2027 costs €192.9M in the base case (+4.0%)**: more FTE and the January pay review. | **A hiring freeze from October cuts it to €182.6M**, but the year ends with 411 fewer FTE than the base case: a capacity decision, not a finance one. |
| **Higher attrition barely moves payroll** but lifts recruitment cost to €2.49M. | **Closing pay gaps from January 2027 adds €1.19M** to FY2027 and €2.38M a year after, using the gaps found by [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit). |
| **Collective renewals and a stronger zloty add €4.45M**, to €197.3M; the exchange rate alone adds €3.12M to Polish pay set in zloty. | **After October, FY2027 is heading for €193.1M, €0.18M over budget, for the wrong reasons**: 10 fewer FTE than planned save €0.60M, a higher cost per FTE adds €0.77M, most of it in Kraków. |
| **Landing on the June 2027 headcount plan takes 64 hires a month from January** and adds €1.15M to the outlook's payroll. | **Read FY2027 as a range: €184.4M to €207.0M.** Run month by month through FY2026, the forecast's rules were 0.7% off a month ahead and 4.4% nine months ahead: far better than the budget, barely better than the last month carried forward. Hiring, not leavers, moves this payroll. |
| **A merit matrix spends the same January budget on the right people, for €11k a year more**: the share paid below 0.90 of the range midpoint falls from 15.6% to 12.8%, and ratings 4 and 5 still get 1.36 times the rise of a 3. | **It is not a pay-equity fix.** It closes 11.1% of the gender gap within the same level and department, but with gender reshuffled at random the same matrix closes 9.1%: compression, not remediation. Budget pay equity separately. |
| **Checked against Eurostat, the model's on-costs sit below what employers in each country really pay**: 6.3 points below in Germany, where the company's statutory-only rules miss what German employers pay on their own account. | **Kraków's January review is below its market**: wages rose 6.7% in Poland over the last four quarters against a 5.0% review. Matching all four markets from January costs +€0.51M, and between −€1.33M and +€2.30M in nine years out of ten once next year's market is allowed to differ from last year's. |

**Remediation allocation is a planning proxy:** the country-level gross-pay increase from the pay-transparency kit is allocated pro rata across the FY2027 opening payroll, then priced employee by employee against local contribution ceilings and Italian TFR. It is not an individual corrective-pay list; a real remediation plan must allocate changes to the affected worker categories.

**The bank does not see a twelfth a month.** On each country's payroll calendar (Italy's fourteen salaries, Spain's
pagas extraordinarias, the bonus, contribution deadlines and Poland's calendar-year cap) September 2026 pays €22.0M
against €15.8M accrued, and by December cash runs €7.4M ahead of the P&L. **[One-page brief for the budget
meeting (PDF)](deliverables/brief.pdf)**: five decisions, with the figures behind each.

<img alt="Volume explains the FY2026 overrun" src="reports/figures/02_variance_bridge.svg" width="100%">

## Budget your own staff

Load the staff list (Excel or CSV) and get the year's people budget: every month, every department, with each
country's employer contributions and ceilings. Add raises, hires, leavers and changes to single people, compare up to
four scenarios, approve one as the budget, then enter the actuals and see where the year is heading. The note for
finance (Word), the workbook (Excel) and a file for accounting come out ready. **The staff list never leaves the
browser**, and your work is saved in a file encrypted with your password. It covers Italy, Poland, Germany and Spain
with their rules, and any other country at a rate you enter. English and Italian; free, no account. The staff list can be
[loaded once](https://d0m3n1c0x.github.io/staff/) for every HR tool: it waits on your device, locked with a password.

<p align="center"><a href="https://d0m3n1c0x.github.io/workforce-cost-model/simulator/"><img alt="The People budget tool on the sample company: the cost of the year, the sentence for finance, each month and what moves it." src="site-assets/tool.webp" width="100%"></a></p>

The memo's own scenarios, with the levers a budget meeting argues about and what one employee costs in four countries,
stay on [their page](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/fy2027/).

## What you get

| Deliverable | For | What is in it |
|---|---|---|
| [`workforce_cost_model.xlsx`](deliverables/workforce_cost_model.xlsx) | the finance team | Twenty-one sheets: dashboard with a scenario picker, scenario summary and bridge, the FY2027 outlook against budget, FY2026 variance, actuals and budget, FY2027 drivers, one forecast sheet per scenario, the closed months of FY2027, the outlook and the headcount plan month by month, the backtest of the forecast and the FY2027 range, the employee roster, settings and a reconciliation sheet. **Every figure is a live formula, reconciled on 1704 checks**: change a contribution rate, an attrition multiplier or a hiring-freeze month and the model recalculates. |
| [People budget tool](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/) | HR and finance, on their own staff list | Staff list in, budget out: checks the file, prices every person with the contributions of the year each month falls in, plans raises, hires, leavers and single people, compares four scenarios, follows actuals against the approved budget, writes the note (Word), the workbook (Excel) and the accounting file. **The file never leaves the computer.** English and Italian. |
| [The memo's scenarios](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/fy2027/) | the budget meeting on the sample company | Levers for leavers, backfills, growth, a hiring freeze, the pay review, renewals, the zloty and closing pay gaps; the outlook and the hires a headcount target takes; what one employee costs in four countries, item by item. |
| [`cfo_memo.md`](reports/cfo_memo.md) | the finance director | Answer first: where the FY2026 budget went, what an employee costs in each country, FY2027 under five scenarios, how far the forecast can be trusted, the outlook after October against budget, the headcount plan, payroll cash month by month, the January pay review through a merit matrix, ten recommendations, method and limits. |
| [One-page brief](deliverables/brief.pdf) | the budget meeting | Five decisions on one A4 page: the budget as a range, position control, pay drift, the plan's searches, the cash calendar; built from the model, so it cannot disagree with the memo. |
| [`docs/playbook.md`](docs/playbook.md) · [`templates/`](templates/) | FP&A, HR controller, HR business partner | The people-cost year month by month, how to read each result, the CFO's questions, pitfalls; four forms in English and Italian. |
| [`docs/method.md`](docs/method.md) · [`docs/verification.md`](docs/verification.md) | reviewers | Every formula and simplification; the source and status of every rate and cap. |

## For the people who will use it

| You are | Start with | Then |
|---|---|---|
| CFO or finance director | the [brief](deliverables/brief.pdf) | the [memo](reports/cfo_memo.md), answer first |
| FP&A lead | the [playbook](docs/playbook.md): the year, month by month | the [workbook](deliverables/workforce_cost_model.xlsx) and the [re-forecast pack](templates/en/monthly-reforecast-pack.md) |
| Treasury | memo section 7 and [`payroll_cash.csv`](reports/payroll_cash.csv) | the [payroll cash calendar](templates/en/payroll-cash-calendar.md) |
| HR controller or payroll | the [verification register](docs/verification.md): every rate, its source, status and date | replace the illustrative rates with the payroll provider's |
| HR business partner | the [People budget tool](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/) on your own staff list | the [position request](templates/en/position-control-request.md) |
| Italian-speaking teams | the forms in [templates/it/](templates/it/) | |

## The judgement calls

- **A person's cost is loaded with every employer contribution**, ceiling by ceiling: INPS and TFR in Italy; ZUS with
  its annual 30-times cap, the Labour Fund, FGŚP and PPK in Poland; pension, health and care insurance with their two
  ceilings in Germany; Seguridad Social up to the maximum base, and the solidarity contribution above it, in Spain.
  "Salary plus 30%" is the error this replaces: on-costs run from 21% of gross pay in Kraków and Munich to 37% in Milan.
- **The variance is split into volume, mix and rate**, and the parts add up exactly to the overrun: the finance
  director sees that headcount, not pay, explains last year.
- **Fiscal years run July to June**, so FY2026 ends on the date of the source snapshot, and a month is its month-end
  payroll.
- **The forecast moves FTE, not people**: leavers follow last year's attrition, 90% are replaced after two months,
  planned growth comes on top.
- **Recruitment cost is kept apart from payroll**, so higher attrition shows its real price instead of looking like a
  saving.
- **Closing pay gaps is priced with on-costs**, from the gaps found by the
  [pay transparency kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit), and starts before the first
  reports are due.
- **Polish pay is priced in zloty**: a stronger zloty raises its euro cost, ceilings included, because every Polish
  rule is set in PLN.
- **The outlook rolls forward from what happened**: the closed months' attrition and the last month's cost per FTE,
  not the plan's, and the variance against budget splits into volume and rate like last year's.
- **A headcount target becomes hires a month**: the same number each month once a search opened today can fill a post,
  enough to offset leavers and land on the target, solved in closed form so the workbook can show it as one formula.

Every formula and simplification is in [docs/method.md](docs/method.md).

## Built to be checked

| | |
|---|---|
| **Three engines, one answer** | pandas, the Excel model's live formulas (reconciled on 1704 checks, recalculated in CI by LibreOffice) and the browser (the memo's scenarios checked on 43,035 values, the People budget tool on 38,835) |
| **Every rate sourced** | a [verification register](docs/verification.md) with the source, its status and the date each rate and ceiling was read |
| **A client-ready workbook** | inputs in blue, formulas in black, key assumptions in yellow, one Settings sheet, a scenario picker, no dynamic arrays |
| **Reproducible** | one command rebuilds every output; CI fails if a rebuilt file differs from the committed one |

<details>
<summary><b>For engineers: how it fits together, how to run it</b></summary>

```mermaid
flowchart LR
    A[hr-people-analytics<br/>employees.csv] --> R[model.py<br/>roster + loaded cost]
    S[config.py<br/>2026 rates, budget, scenarios] --> R
    K[pay-transparency-readiness-kit<br/>remediation cost] --> S
    R --> V[FY2026<br/>actuals, budget, variance]
    R --> F[FY2027<br/>forecast x 5 scenarios]
    Y[ytd.py<br/>closed months, synthetic] --> O[FY2027 outlook<br/>+ headcount plan]
    R --> O
    V & F & O --> X[Excel model<br/>live formulas]
    V & F & O --> M[CFO memo + figures]
    O --> P[cash.py<br/>payroll cash]
    P --> M
    M --> B[one-page brief]
    X --> C{check_workbook.py<br/>formulas = pandas?}
```

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py        # a few seconds
pip install -r requirements-dev.txt
pytest                       # includes a sample workbook calculated in pure Python
node tests/js/check_engine.mjs   # the memo's scenarios against the model
node tests/js/check_plan.mjs     # the People budget tool against src/staff_plan.py
node tests/js/check_staff.mjs    # reading staff lists and actuals
npm ci && npx playwright install chromium && npm run test:e2e   # the tool in a real browser
```

The reconciliation check, the LibreOffice recalculation and the byte-stable workbook come from
[excel-twin](https://github.com/D0M3N1C0X/excel-twin), a small library shared by the portfolio.

```
├── data/source/employees.csv    the organisation from hr-people-analytics (checksum pinned)
├── src/
│   ├── config.py                every rate, cap and assumption, with its source
│   ├── model.py                 roster, actuals, budget, variance, forecast, bridge, outlook, plan
│   ├── staff_plan.py            an employer's own budget, person by person
│   ├── build_tool.py            the tool's rules, sample company and test cases
│   ├── ytd.py                   the closed months of FY2027 (synthetic)
│   ├── backtest.py              the forecast run as if before the months it forecasts, and its interval
│   ├── build_workbook.py        the Excel model and its reconciliation sheet
│   ├── check_workbook.py        proves the formulas reproduce pandas
│   ├── recalc_libreoffice.py    recalculates the workbook headless, for CI
│   ├── build_memo.py            the memo and its figures
│   ├── cash.py                  payroll cash month by month, on each country's calendar
│   ├── build_brief.py           the one-page brief
│   ├── charts.py                six SVG charts in the portfolio identity, light and dark
│   ├── report_html.py           the memo as one HTML page
│   ├── deterministic.py         byte-stable Office files
│   └── run_all.py               the whole pipeline
├── deliverables/                the workbook and the one-page brief
├── reports/                     the memo, its HTML page, figures and payroll_cash.csv
├── web/                         the People budget tool; fy2027/ holds the memo's scenarios
├── docs/                        method, playbook and verification register
├── templates/                   four forms, English and Italian
├── tools/render_brief.py        renders the brief to one A4 page (needs Playwright)
└── tests/
```

</details>

<!-- portfolio-map:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
## Part of one system

<a href="https://d0m3n1c0x.github.io/map/#map-workforce-cost-model"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://d0m3n1c0x.github.io/map/img/workforce-cost-model-dark.svg">
  <img alt="Map of the portfolio with workforce-cost-model highlighted: takes from hr-people-analytics, pay-transparency-readiness-kit, excel-twin; gives to equal-value-pay-ranges, controlli-cedolini, strategic-workforce-plan, recruiting-funnel-analytics." src="https://d0m3n1c0x.github.io/map/img/workforce-cost-model-light.svg" width="100%">
</picture></a>

**On its own:** A people budget for Italy, Poland, Germany and Spain: what an employee really costs, last year's variance and next year's scenarios, with a CFO memo and a tool that budgets an employer's own staff list.
**In the system:** It prices what the others decide: the kit's remediation, the plan's hires and the cost of a hire in recruiting.

| | |
|---|---|
| **Takes from** | [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) (employee file) · [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit) (pay categories and remediation) · [excel-twin](https://github.com/D0M3N1C0X/excel-twin) (the check that every Excel figure matches Python) |
| **Gives to** | [equal-value-pay-ranges](https://github.com/D0M3N1C0X/equal-value-pay-ranges) (merit budgets and on-costs) · [controlli-cedolini](https://github.com/D0M3N1C0X/controlli-cedolini) (employer cost rules) · [strategic-workforce-plan](https://github.com/D0M3N1C0X/strategic-workforce-plan) (costs) · [recruiting-funnel-analytics](https://github.com/D0M3N1C0X/recruiting-funnel-analytics) (cost per hire) |

[See the whole map →](https://d0m3n1c0x.github.io/map/) · every arrow checked against the code
<!-- portfolio-map:end -->

## About

Built by **Domenico Perroni**: HR advisory for the Italian market, people analytics and reward, based in Kraków.
[GitHub](https://github.com/D0M3N1C0X) · [LinkedIn](https://www.linkedin.com/in/domenico-perroni) · [Portfolio](https://d0m3n1c0x.github.io/)

MIT licensed. Reuse anything here.
