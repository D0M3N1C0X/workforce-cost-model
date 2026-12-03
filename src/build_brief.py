"""
The one-page brief for the budget meeting: deliverables/brief.html, every figure from model.run() through the same
functions the memo uses, so the two cannot disagree.

Five decisions, the caveat each needs, and what the model cannot say. Built for A4; tools/render_brief.py renders
the PDF and refuses to write it if it runs past one page.
"""
import html

import backtest
import build_memo as B
import cash
import config as C
import model

OUT = C.ROOT / "deliverables" / "brief.html"
SITE = "https://d0m3n1c0x.github.io/workforce-cost-model/"
CITY = {"IT": "Milan", "PL": "Kraków", "DE": "Munich", "ES": "Barcelona"}


def _m(x: float, d: int = 1) -> str:
    return B.m(x, d).replace("−", "−")


def _ms(x: float, d: int = 2) -> str:
    return ("+" if round(x / 1e6, d) > 0 else "") + _m(x, d)


def build(o: dict) -> str:
    f = B.facts(o)
    tot, base, equity, freeze, ve, osum, os_all = (f[k] for k in ("tot", "base", "equity", "freeze", "ve", "os",
                                                                   "os_all"))
    iv = backtest.fy2027_interval(o["roster"])
    cs = cash.summary(cash.monthly(o))
    cb = cs["by_month"]
    months = model.month_ends(C.FY2027_START)
    lab = [f"{t:%b %Y}" for t in months]
    closed_to = months[f["k"] - 1]
    var_total = ve["variance"].sum()
    drift = osum["rate"].idxmax()

    scen_rows = "\n".join(
        f"<tr><td>{html.escape(n)}</td><td>{_m(v.fy27_cost)}</td><td>{_ms(v.fy27_cost - base['fy27_cost']) if n != "Base" else "\u2014"}</td>"
        f"<td>{v.closing_fte:,.0f}</td><td>{_m(v.fy27_hiring_cost, 2)}</td></tr>" for n, v in tot.iterrows())
    out_rows = "\n".join(
        f"<tr><td>{CITY[c]}</td><td>{_m(v.budget_payroll)}</td><td>{_m(v.outlook_payroll)}</td>"
        f"<td>{_ms(v.volume)}</td><td>{_ms(v.rate)}</td></tr>" for c, v in osum.iterrows())
    peaks = sorted(cb.index, key=lambda i: -cb.loc[i, "difference"])[:3]
    why = {cash.BONUS_MONTH: "FY2026 bonus", 6: "13th in Italy, paga extra in Spain", 1: "14th in Italy, June's contributions",
           12: "Spain's second paga"}
    cash_rows = "\n".join(
        f"<tr><td class=\"n\">{lab[i - 1]}</td><td>{_m(cb.loc[i, 'cash'])}</td><td>{_ms(cb.loc[i, 'difference'])}</td>"
        f"<td class=\"why\">{why.get(i, '')}</td></tr>" for i in sorted(peaks))

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FY2027 people cost brief</title>
<style>
@page {{ size: A4; margin: 10mm 12mm; }}
:root {{ --ink:#1d1d1f; --soft:#424245; --muted:#6e6e73; --line:#d2d2d7; --wash:#f5f5f7; --accent:#0066cc;
  --flag:#c4000f; --flagwash:#fdeceb; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0 auto; max-width: 186mm; color: var(--ink); background: #fff;
  font: 9pt/1.34 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--ink);
  padding-bottom: 2mm; margin-bottom: 3mm; }}
h1 {{ font-size: 16pt; margin: 0; letter-spacing: -.01em; }}
.meta {{ color: var(--muted); font-size: 8pt; text-align: right; }}
.kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2mm; margin-bottom: 2.4mm; }}
.kpi {{ background: var(--wash); border-radius: 2mm; padding: 2mm 2.5mm; }}
.kpi b {{ display: block; font-size: 13pt; letter-spacing: -.01em; }}
.kpi span {{ color: var(--soft); font-size: 7.6pt; }}
h2 {{ font-size: 10.5pt; margin: 2.6mm 0 1mm; display: flex; gap: 2mm; align-items: baseline; }}
h2 .no {{ background: var(--ink); color: #fff; border-radius: 50%; width: 5mm; height: 5mm; font-size: 8pt;
  display: inline-flex; align-items: center; justify-content: center; flex: none; }}
p {{ margin: 0 0 1.3mm; }}
.do {{ border-left: 3px solid var(--accent); padding-left: 2.5mm; }}
.flag {{ background: var(--flagwash); border-left: 3px solid var(--flag); padding: 1.6mm 2.5mm; border-radius: 0 2mm 2mm 0;
  margin-top: 2.4mm; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: .8mm 0 1.3mm; }}
th, td {{ padding: .5mm 1.2mm; border-bottom: 1px solid var(--line); text-align: right; }}
th:first-child, td:first-child {{ text-align: left; }}
td.n {{ white-space: nowrap; }}
td.why, th.why {{ text-align: left; }}
th {{ color: var(--muted); font-weight: 600; font-size: 7.4pt; }}
.cant {{ background: var(--wash); border-radius: 2mm; padding: 1.6mm 3mm; margin-top: 2.4mm; }}
.cant ul {{ margin: .6mm 0 0; padding-left: 4mm; }}
footer {{ margin-top: 3mm; padding-top: 1.6mm; border-top: 1px solid var(--line); color: var(--muted); font-size: 7.2pt; }}
a {{ color: var(--accent); text-decoration: none; }}
</style>
</head>
<body>
<main>
<header>
  <h1>FY2027 people cost: five decisions</h1>
  <div class="meta">Milan, Kraków, Munich, Barcelona · {round(base["fy26_fte"]):,} FTE<br>Outlook after the {closed_to:%B %Y} close</div>
</header>

<div class="kpis">
  <div class="kpi"><b>{_m(base["fy26_cost"])}</b><span>FY2026 actual, {_m(var_total)} over budget, driven by volume</span></div>
  <div class="kpi"><b>{_m(base["fy27_cost"])}</b><span>FY2027 base case ({B.signed(base["fy27_cost"] / base["fy26_cost"] - 1)})</span></div>
  <div class="kpi"><b>€{iv["pace_low"] / 1e6:.0f}-{iv["pace_high"] / 1e6:.0f}M</b><span>90% range, from a backtest of the same rules</span></div>
  <div class="kpi"><b>{_m(os_all["outlook_payroll"])}</b><span>outlook after {closed_to:%B}, {_ms(os_all["variance"])} against budget</span></div>
  <div class="kpi"><b>{_m(cs["peak_cash"])}</b><span>payroll cash in {lab[cs["peak_month"] - 1]}, against {_m(cb["accrual"].mean())} accrued a month</span></div>
</div>

<h2><span class="no">1</span>Approve the budget as a range, with pay equity in it</h2>
<table>
<thead><tr><th>FY2027 scenario</th><th>People cost</th><th>Against base</th><th>FTE, June 2027</th><th>Recruiting</th></tr></thead>
<tbody>
{scen_rows}
</tbody>
</table>
<p class="do"><b>Decide:</b> {_m(equity["fy27_cost"])}, the base case plus closing pay gaps from January ahead of the
first pay-transparency reports, inside a range of {_m(iv["pace_low"])} to {_m(iv["pace_high"])}. A hiring freeze is
not a saving: it ends the year {base["closing_fte"] - freeze["closing_fte"]:,.0f} FTE short.</p>

<div class="cols">
<section>
<h2><span class="no">2</span>Control positions, not a pool</h2>
<p>FY2026's {_m(var_total)} overrun was volume ({_ms(ve["volume"].sum())}); cheaper joiners saved
{_m(-ve["rate"].sum(), 2)}. A rate review would have found nothing.</p>
<p class="do"><b>Decide:</b> every hire on a position request against the plan, approved by position, month by month.</p>
<h2><span class="no">3</span>Answer {CITY[drift]}'s pay drift before January</h2>
<table>
<thead><tr><th>Payroll</th><th>Budget</th><th>Outlook</th><th>Volume</th><th>Rate</th></tr></thead>
<tbody>
{out_rows}
</tbody>
</table>
<p class="do"><b>Decide:</b> the outlook is near budget only because vacancies hide a rising cost per FTE; set the
January review with that drift counted.</p>
</section>
<section>
<h2><span class="no">4</span>Open the plan's searches now</h2>
<p>Landing on {os_all["plan_target"]:,.0f} FTE in June 2027 takes {f["plan_monthly"]:,.0f} hires a month from
{months[f["plan_first"] - 1]:%B}, and adds {_m(os_all["plan_vs_outlook"], 2)} to the outlook.</p>
<p class="do"><b>Decide:</b> release the searches this month; one opened later lands after {months[f["plan_first"] - 1]:%B}.</p>
<h2><span class="no">5</span>Fund the cash, not the accrual</h2>
<table>
<thead><tr><th>Month</th><th>Payroll cash</th><th>Over accrual</th><th class="why">Why</th></tr></thead>
<tbody>
{cash_rows}
</tbody>
</table>
<p class="do"><b>Decide:</b> treasury funds {_m(cs["max_ahead"])} paid ahead of the P&amp;L by
{lab[cs["max_ahead_month"] - 1]}; the second half gives it back.</p>
</section>
</div>

<div class="flag"><b>The range is a floor on the uncertainty.</b> Run monthly through FY2026, the rules beat the
budget easily but barely beat last month carried forward: hiring, not leavers, moves this payroll. Re-forecast
every month from the run-rate.</div>

<div class="cant"><b>What the model cannot say</b>
<ul>
<li>The real contribution rates of this employer: INAIL, the Polish accident rate, PPK take-up, the German insurer's and the Spanish AT/EP tariff are illustrative until payroll supplies them.</li>
<li>The 2027 ceilings and rates: published ones are priced in the memo, not yet in the forecast; Spain's and Italy's were not published on 3 December 2026.</li>
<li>The whole cash cycle: taxes and employee contributions withheld from pay leave later and are not in the cash view.</li>
</ul></div>

<footer>Synthetic organisation; the employer-cost rules are real and dated. Full CFO memo, Excel model, simulator, method,
playbook and templates: <a href="{SITE}">{SITE.removeprefix("https://")}</a> · github.com/D0M3N1C0X/workforce-cost-model.
Not payroll or tax advice.</footer>
</main>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    return page


if __name__ == "__main__":
    build(model.run())
