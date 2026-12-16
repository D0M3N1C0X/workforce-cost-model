# Data

The company is synthetic: no real person's pay is in this repository. The only real data are published
national statistics from Eurostat, used to check the model against the four economies it works in.

| File | Made by | What it is |
|---|---|---|
| `source/employees.csv` | copied from [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) at commit `201495b` | The 4,000-employee organisation analysed there, seed 42: the same file, with the same checksum, as in [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit). SHA-256 `3727232…7da79c`, pinned in `src/config.py` and checked on every build. |
| `public/eurostat/lc_lci_lev.json` | `src/fetch_eurostat.py`, 16 December 2026 | Eurostat labour cost levels: hourly labour cost, wages and salaries, non-wage costs and their share of the total, business economy without public administration (`B-S_X_O`), IT, PL, DE, ES and the EU. Real data, published statistics. |
| `public/eurostat/lc_lci_r2_q.json` | same | Eurostat labour cost index, wages and salaries (`D11`), business economy (`B-S`), change on the same quarter of the previous year, not seasonally adjusted, from 1996 or 2001. Real data. |
| `public/eurostat/prc_hicp_aind.json` | same | Eurostat HICP, all items, annual average rate of change. Real data. |
| `public/eurostat/SOURCES.tsv` | same | Each snapshot's address and retrieval date. Checksums are pinned in `PUBLIC_SHA256` in `src/config.py`; the build refuses a snapshot it does not know and never calls the API. |

The model reads eight columns and keeps all four entities:

| Column | Used as |
|---|---|
| `employee_id` | the row key on the Roster sheet |
| `country` | `IT` (Milan), `PL` (Kraków), `DE` (Munich) or `ES` (Barcelona) |
| `department`, `job_level` | the planning cell, and the bonus target |
| `fte` | 1.0 or 0.8 |
| `base_salary_eur` | full-time annual base salary, EUR |
| `hire_date`, `exit_date` | who is on the payroll at each month end; `exit_date` is empty for people still employed |

Everything else the model needs, from contribution rates to the FY2026 budget, is in
[`src/config.py`](../src/config.py), with its source or its status in
[docs/verification.md](../docs/verification.md).
