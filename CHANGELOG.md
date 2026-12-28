# Changelog

What changed in each release. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- **The company at a glance** on [the shared staff list's page](https://d0m3n1c0x.github.io/staff/) takes its cost of the year from this tool:
  `web/summary.js` reads the list and sets the defaults for both, and a browser test checks that the two say the same.
- **One staff list for every HR tool**: load it here or on [its own page](https://d0m3n1c0x.github.io/staff/), keep it on the device locked
  with a password, and the budget, workforce plan and pay gap tools find it. It is deleted after 90 days.

### Changed

- **Files are read by the same code in every HR tool** ([design/](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/design)): figures, dates, women and men, countries. CI
  checks that the copy here is the original.

### Fixed

- `0.8` in a file with decimal commas was read as 8, and `1539.70` as 153,970. Each column is now read on its own marks.
- Dates with the month in words, packed (`20260301`) or with a time are read.

## [3.0.0] - 2026-12-23

A major version because the simulator's address now opens a different tool.

### Added

- **People budget tool** at the simulator's address: an employer loads its own staff list (Excel or CSV) and gets the
  year's budget, month by month and by department. Seven sections: data, people, plan, budget, actuals, scenarios,
  documents. Raises by country, department or level; hires; leavers; single people; hiring freeze; spending limit; four
  scenarios; an approved budget; actuals and year-end outlook; a Word note, an Excel workbook and an accounting file.
  Encrypted working file, works offline, English and Italian, light and dark.
- `src/staff_plan.py`, the reference for its arithmetic, and `web/plan.js`, checked against it on 38,835 values. Each
  budget month uses the rules of its own calendar year; the 2027 ones are in the register (W50 to W54).
- Browser tests of the tool in CI.

### Changed

- The scenario simulator moved to `simulator/fy2027/` and runs on the sample company only; old links with `#costo`,
  `#piano` or `#scenari` go there. Its starting values for a client's staff are gone with it.
- `template_roster.csv` has level, hire date, contract end and other costs.

### Fixed

- CSV files saved by Excel in Windows encoding keep their accents.
- The README quoted 1,696 workbook checks in one place and 1,704 in another: they are 1,704.

## [2.2.0] - 2026-12-21

### Added

- **For contributors and first-time readers**: a status line in the README that says how far the project has been
  tested, [CONTRIBUTING.md](CONTRIBUTING.md), issue forms and a pull request template.
- **Checked against public data** (memo section 9, `src/public_data.py`, `src/fetch_eurostat.py`,
  `data/public/eurostat/`): the model set against Eurostat for the same four economies. On-costs sit below the
  measured non-wage share everywhere, by 0.9 to 3.2 points except Germany (6.3, of which ceilings explain 1.3): a
  question for the German payroll provider. The company's pay scale is flatter than the four economies (Kraków
  0.70 of Milan per FTE against 0.60 per hour). Kraków's January review (5.0%) is below Polish wage growth over
  the last four quarters (6.7%); matching all four markets costs €0.51M in FY2027, and −€1.33M to +€2.30M in
  nine years out of ten once next year's market may differ from last year's (backtest on every quarter-end from
  2001-Q4). Snapshots pinned by checksum, the build never calls the API. Recommendation 11; the memo's
  recommendations and limits become sections 10 and 11.

- **The January pay review through a merit matrix** (memo section 8, `src/pay_review.py`,
  `reports/pay_review.csv`, figure 7): the same base-pay budget per entity spent by rating and position in range
  instead of one percentage for all, priced employee by employee with every ceiling. It costs €11k a year more,
  brings the share paid below 0.90 of midpoint from 15.6% to 12.8% and keeps ratings 4-5 at 1.36 times a 3. It
  closes 11.1% of the within-group gender gap, but a placebo with gender reshuffled 200 times closes 9.1% (95th
  percentile 12.8%): compression, not remediation. Method section, playbook row, question and pitfall,
  recommendation 10; the memo's recommendations and limits become sections 9 and 10.
- **Payroll cash, month by month** (memo section 7, `src/cash.py`, `reports/payroll_cash.csv`): the outlook's
  accrual re-timed on each country's payroll calendar. Italy's thirteenth and fourteenth (CCNL Terziario), Spain's
  two pagas extraordinarias, the bonus paid once in September, contributions a month later in Italy, Poland and
  Spain and the same month in Germany, Milan's TFR to the INPS Treasury Fund, and Poland's calendar-year cap
  applied employee by employee. September 2026 pays €22.0M against €15.8M accrued; by December cash runs €7.4M
  ahead of the P&L. Register rows W37-W45, each with its status; recommendation 9.
- **2027 rates rechecked on 3 December 2026** (W46-W50): Polish minimum wage 4,950 PLN, German pension 18.6% and
  average additional health contribution 2.9% unchanged, the care reform bill pending; Spain's and Italy's 2027
  figures not yet published. Listed, not applied.
- **For the people who use it:** [docs/playbook.md](docs/playbook.md), the people-cost year for FP&A and HR
  (calendar, reading the results, the CFO's questions, pitfalls); a method section for the cash view; four forms
  in English and Italian in [templates/](templates/) (assumptions sign-off, monthly re-forecast pack, position
  request, payroll cash calendar); and a [one-page brief](deliverables/brief.pdf) for the budget meeting, built
  from the model and checked by tests to fit one A4 page.

- **The 2027 contribution ceilings, measured.** Germany's (€106,200 pension, €76,500 health; Bundesrat Drucksache
  576/26) and Poland's (300,990 PLN; Monitor Polski 2026 poz. 1098) are read at the source and kept in
  `config.CAPS_2027`. The forecast still prices all of FY2027 on the 2026 rules; `model.ceilings_2027` computes what
  the new ceilings would add, and the memo's limits say it: about €91k in Munich and €24k in Kraków from January to
  June 2027, 0.06% of the base case. Spain's 2027 base máxima is not yet published. Register rows W05b, W22b.

- **A Backtest sheet in the workbook**: the forecast run at each FY2026 month end, with actual, last month carried
  forward and budget live from Actuals FY26 and Budget FY26, the errors and the coverage counts as formulas, and
  the FY2027 range. Reconciliation checks: 1,649 → 1,696, all matching after a LibreOffice recalculation. New
  cover and a simulator loop that now shows the outlook and plan view and the cost of one employee too.

- **The forecast put to the test** (memo section 4, `src/backtest.py`): the base case's rules run at every FY2026
  month-end from September 2025 with only what was known then, against what happened, the month carried forward
  and the budget. 0.7% off a month ahead and 4.4% nine months ahead, against 6.2-7.0% for the budget but barely
  better than the month carried forward (0.8% and 4.9%): hiring, not leavers, moves this payroll. An interval
  from leavers alone covered 1 of 9 runs; adding the hiring pace seen so far, 6 of 9. FY2027: €192.9M, 90% range
  €184.4M to €207.0M.

### Changed

- Memo sections renumbered: Recommendations is now 8, Method and limits 9.

## [2.1.0] - 2026-11-08

### Added

- **Two new levers: collective renewals and the zloty.** Each entity has a renewal (rise and first month) that
  scenarios switch on; Polish pay, set in zloty, follows each scenario's EUR/PLN rate. A fifth scenario, *Cost
  pressure*, combines both: FY2027 €197.3M, €4.45M above the base case, €3.12M of it from the exchange rate.
- **The 4+8 outlook.** Four closed months of FY2027 (synthetic, written by `src/ytd.py`) and a re-forecast from
  their attrition and run-rate, against the budget: €193.1M, €0.18M over, with €0.60M less from volume and €0.77M
  more from cost per FTE. New sheets *Actuals FY27*, *Outlook FY27* and *Outlook vs budget*; the number of closed
  months is counted from the data, so adding a month rolls the outlook forward.
- **The headcount plan.** A June 2027 target by department becomes the same hires each month once a search opened
  now can fill a post, solved in closed form: 64 hires a month from January, €1.15M on top of the outlook. New
  sheet *Plan FY27*.
- Simulator: renewal and exchange-rate levers, the *Cost pressure* preset, and an *Outlook and hiring plan* view with
  editable targets, for the sample company and for a client's own staff. The JavaScript engine gains `outlook()`,
  `plan()` and `outlookSummary()`, checked against the model on 43,152 values (was 18,919).
- CFO memo: the outlook against budget with a fifth chart, the headcount plan, two recommendations.

### Changed

- The workbook has 20 sheets and 1649 reconciliation checks (was 14 and 1086).

## [2.0.0] - 2026-11-06

### Added

- **Munich and Barcelona join the model.** The organisation's German and Spanish entities, already in the source data,
  are now priced and forecast like Milan and Kraków: German pension, unemployment, health and care insurance with
  their two ceilings, levies and accident insurance; Spanish Seguridad Social up to the maximum base and the
  solidarity contribution above it. FY2026 is now €185.5M for 3,311 FTE, FY2027 €192.9M in the base case.
- Settings sheet sections for Germany and Spain; one Roster formula per country, with the ceilings and the Spanish
  solidarity bands; totals by country and counts of employees above each ceiling on the Reconciliation sheet
  (1086 checks, was 570).
- German and Spanish pay-gap costs from pay-transparency-readiness-kit (W15), pay review 3% and cost per hire.

### Changed

- The Dashboard, the CFO memo and the charts cover all four entities. The simulator is checked on 18,919 values
  (was 9,679).

## [1.2.1] - 2026-10-23

### Fixed

- Simulator: semicolon CSV files with dot decimals are read correctly (design base 1.1.0) and "80%" works as a
  full-time share; growth cannot go below zero, which produced negative hires; a scenario with the same levers as
  the one on screen is no longer shown twice, and a different one with a name already used gets a number; moving a
  lever no longer rounds the pay-gap amounts; countries missing from a saved scenario take the default pay review;
  a file with no FTE says so; the view is kept in the address; "one hire" in the singular.
- README: the hiring freeze ends with 278 fewer FTE than the base case (the simulator compares with today: 277).
- method.md names the three engines and the ceilings the model leaves out.

## [1.2.0] - 2026-10-23

### Added

- **[Scenario simulator](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/)** in the browser: levers for
  leavers, backfills, growth, a hiring freeze, the pay review and closing pay gaps; FY2027 month by month, the
  bridge and the sentence for the CFO; scenarios saved and compared side by side; an Excel download and a print
  view. It runs on the sample company or on a client's own staff list (Excel or CSV), which never leaves the
  computer. English and Italian.
- **What one employee costs** in Italy, Poland, Germany and Spain, item by item (`src/employer_cost.py`). German and
  Spanish 2026 rates and ceilings, with their sources, are entries W22-W32 of the
  [verification register](docs/verification.md).
- `web/engine.js` is a twin of `forecast()`, `summary()` and `employer_cost`, checked against the model on 9,679
  values in CI (`tests/js/check_engine.mjs`).

## [1.1.0] - 2026-10-09

### Changed

- Reconciliation, recalculation and byte-stable files through [excel-twin](https://github.com/D0M3N1C0X/excel-twin).

## [1.0.0] - 2026-09-30

First complete release: the Excel model, the CFO memo and the pipeline that reconciles them.

[3.0.0]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v3.0.0
[2.2.0]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v2.2.0
[1.2.1]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v1.2.1
[1.2.0]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v1.2.0
[1.1.0]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v1.1.0
[1.0.0]: https://github.com/D0M3N1C0X/workforce-cost-model/releases/tag/v1.0.0
