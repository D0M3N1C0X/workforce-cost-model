# Payroll cash calendar

Built with treasury when the budget is approved, updated with each re-forecast. The P&L accrues a twelfth of the
year a month; the bank pays on each country's calendar. The model's version is memo section 7 and
`reports/payroll_cash.csv`.

## Rules per entity (confirm with the payroll provider)

| Entity | Salaries a year, and extra months | Pay date | Employer contributions due | Withheld tax and employee contributions due | Other monthly items |
|---|---|---|---|---|---|
| Italy | 13 or 14 per CCNL (December; July) | | F24 by the 16th of the next month | F24 by the 16th of the next month | TFR to INPS Treasury Fund or pension fund (50+ employees; check the current threshold) |
| Poland | 12 | | ZUS by the 15th of the next month | PIT advances by the 20th of the next month; employee ZUS with the employer's | PPK by the 15th of the next month; annual cap stops pension and disability contributions |
| Germany | 12 (Christmas and holiday pay per contract) | | Third-last banking day of the same month | Lohnsteuer by the 10th of the next month | |
| Spain | 14 per convenio (December; June or prorated) | | Month after the pay month | IRPF withholding monthly or quarterly by size | |

Deadlines change and depend on the employer's size and status: each one carries its source and date in the
verification register before it is used.

## Month by month

| Month | P&L accrual | Base pay | Extra salaries | Bonus | Employer contributions | TFR / pension | Payroll cash | Difference | Cumulative |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| July | | | | | | | | | |
| … | | | | | | | | | |
| June | | | | | | | | | |

**Peak month:** ______ (€ _____)  **Largest cumulative gap, cash ahead of the P&L:** € _____ in ______

**Funding agreed with treasury:** ______________________________________
