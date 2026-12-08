"""
Builds deliverables/workforce_cost_model.xlsx: the people-cost model a finance team would use.

Every number is a live formula over the Roster and Settings sheets: change a contribution rate,
an attrition driver or a scenario and the budget, the variance and the forecast recalculate.
The Reconciliation sheet holds the pandas results and checks each one against its formula.

Conventions as in pay-transparency-readiness-kit: blue text = input, black = formula, green =
link to another sheet, yellow fill = key assumption, Arial throughout, no dynamic arrays.
"""
import math
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

import backtest
import config as C
import model
from deterministic import normalise

OUTPUT = C.DELIVERABLES / "workforce_cost_model.xlsx"
REPO = "https://github.com/D0M3N1C0X/workforce-cost-model"

FONT = "Arial"
BLUE, GREEN, INK, MUTED, WHITE = "0000FF", "008000", "1B2430", "5F6B7A", "FFFFFF"
HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
SUB_FILL = PatternFill("solid", fgColor="3E5C76")
BAND_FILL = PatternFill("solid", fgColor="EEF2F7")
YELLOW = PatternFill("solid", fgColor="FFFF00")
PCT, PCT1, COUNT, FTE = "0.00%", "0.0%", "#,##0", "#,##0.0"
EUR = '"€"#,##0;-"€"#,##0;"-"'
EURK = '"€"#,##0,"k";-"€"#,##0,"k";"-"'
DATE = "d mmm yyyy"
MONTH = "mmm yy"


def font(color=INK, bold=False, italic=False, size=10):
    return Font(name=FONT, color=color, bold=bold, italic=italic, size=size)


def put(ws, ref, value, *, color=INK, bold=False, italic=False, size=10, fmt=None, fill=None, wrap=False, align=None):
    cell = ws[ref]
    cell.value = value
    cell.font = font(color, bold, italic, size)
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    if wrap or align:
        cell.alignment = Alignment(wrap_text=wrap, horizontal=align, vertical="top")
    return cell


def header(ws, row, labels, start=1, height=30, fill=HEADER_FILL):
    for i, label in enumerate(labels):
        c = ws.cell(row=row, column=start + i, value=label)
        c.font = font(WHITE, bold=True)
        c.fill = fill
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height


def title(ws, text, subtitle=None):
    put(ws, "A1", text, bold=True, size=14)
    if subtitle:
        put(ws, "A2", subtitle, color=MUTED, italic=True)


def widths(ws, spec):
    for k, v in spec.items():
        ws.column_dimensions[k].width = v


def plain(x):
    if x is None:
        return None
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


def social(L: dict, R: dict) -> str:
    """Employer contributions for one Roster row, as employer_cost.items() computes them, without the TFR."""
    g = L["gross"]
    it = f"{g}*{R['it_ivs']}+{g}*{R['it_other']}"
    pl_cap = f"MIN({g},{R['cap_eur']})"
    pl = (f"{pl_cap}*{R['pl_pen']}+{pl_cap}*{R['pl_dis']}+{g}*{R['pl_acc']}+{g}*{R['pl_fp']}+{g}*{R['pl_fgsp']}"
          f"+{g}*{R['pl_ppk']}*{R['ppk_part']}")
    rv, kv = f"MIN({g},{R['de_cap_rv']})", f"MIN({g},{R['de_cap_kv']})"
    de = (f"({rv}*{R['de_pen']}+{rv}*{R['de_unemp']})+({kv}*({R['de_health']}+{R['de_extra']})+{kv}*{R['de_care']})"
          f"+({rv}*{R['de_ins']}+{rv}*{R['de_u2']})+{g}*{R['de_acc']}")
    b = f"MIN({g},{R['es_cap']})"
    band = lambda lo, rate, hi=None: (f"MAX(0,{'MIN(' + g + ',' + hi + ')' if hi else g}-{lo})*{rate}")
    solidarity = (f"{band(R['es_s1'], R['es_r1'], R['es_s2'])}+{band(R['es_s2'], R['es_r2'], R['es_s3'])}"
                  f"+{band(R['es_s3'], R['es_r3'])}")
    es = (f"({b}*{R['es_common']}+{b}*{R['es_mei']})+({b}*{R['es_unemp']}+{b}*{R['es_fogasa']}+{b}*{R['es_training']})"
          f"+{b}*{R['es_acc']}+({solidarity})")
    c = L["country"]
    return f'IF({c}="IT",{it},IF({c}="PL",{pl},IF({c}="DE",{de},{es})))'


class Model:
    def __init__(self, out: dict):
        self.o = out
        self.r = out["roster"]
        self.wb = Workbook()
        self.refs = {}
        self.checks = []
        self.cells = model.cells()
        roster_inputs = ["employee_id", "country", "department", "job_level", "fte", "salary", "hire_date", "exit_date"]
        roster_derived = ["exit_key", "base", "bonus", "gross", "capped", "employer_social", "tfr", "loaded_cost",
                          "remediation_gross", "remediation_base", "remediation_loaded_cost"]
        self.rcol = {n: col(i) for i, n in enumerate(roster_inputs + roster_derived, start=1)}
        self.rlast = len(self.r) + 1
        self.sheet_of = {s[0]: f"FY27 {s[0]}" for s in C.SCENARIOS}

    def check(self, area, item, value, ref):
        self.checks.append((area, item, plain(value), ref))

    def rng(self, name):
        letter = self.rcol[name]
        return f"Roster!${letter}$2:${letter}${self.rlast}"

    # ------------------------------------------------------------------------------------------
    def build(self, path: Path):
        wb = self.wb
        names = ["Cover", "Dashboard", "Scenarios", "Outlook vs budget", "Variance FY26", "Actuals FY26",
                 "Budget FY26", "Drivers FY27", *self.sheet_of.values(), "Actuals FY27", "Outlook FY27", "Plan FY27",
                 "Backtest", "Roster", "Settings", "Reconciliation"]
        wb.active.title = names[0]
        for n in names[1:]:
            wb.create_sheet(n)
        self.settings(wb["Settings"])
        self.roster(wb["Roster"])
        self.actuals(wb["Actuals FY26"])
        self.budget(wb["Budget FY26"])
        self.variance(wb["Variance FY26"])
        self.drivers(wb["Drivers FY27"])
        for i, s in enumerate(C.SCENARIOS):
            self.forecast(wb[self.sheet_of[s[0]]], i, s)
        self.ytd_sheet(wb["Actuals FY27"])
        self.outlook(wb["Outlook FY27"])
        self.plan(wb["Plan FY27"])
        self.backtest_sheet(wb["Backtest"])
        self.outlook_summary(wb["Outlook vs budget"])
        self.scenarios(wb["Scenarios"])
        self.dashboard(wb["Dashboard"])
        self.reconciliation(wb["Reconciliation"])
        self.cover(wb["Cover"], names)
        for ws in wb.worksheets:
            ws.sheet_view.showGridLines = False
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
        wb.calculation.fullCalcOnLoad = True
        stamp = datetime(2026, 1, 1)
        wb.properties.creator = "Domenico Perroni"
        wb.properties.title = "Workforce Cost Model"
        wb.properties.created = wb.properties.modified = stamp
        path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(path)
        normalise(path)

    # ------------------------------------------------------------------------------------------
    def settings(self, ws):
        title(ws, "Settings", "Every assumption. Blue cells are inputs; yellow ones move the results most.")
        widths(ws, {"A": 3, "B": 52, "C": 14, "D": 14, "E": 14, "F": 14, "G": 14, "H": 70})
        r = 4

        def section(text):
            nonlocal r
            r += 1
            put(ws, f"B{r}", text, bold=True, size=11)
            r += 1

        def line(key, label, value, fmt, note="", key_assumption=False, formula=False):
            nonlocal r
            put(ws, f"B{r}", label)
            put(ws, f"C{r}", value, color=INK if formula else BLUE, fmt=fmt, fill=YELLOW if key_assumption else None)
            put(ws, f"H{r}", note, color=MUTED, italic=True)
            self.refs[key] = f"Settings!$C${r}"
            r += 1

        section("Calendar")
        line("fy26_start", "First day of FY2026", C.FY2026_START, DATE, "Fiscal years run July to June.")
        line("opening", "Opening date (FY2026 budget population)", f"=C{r - 1}-1", DATE, formula=True)
        line("closing", "Closing date (FY2027 starting population)", f"=EOMONTH(C{r - 2},{C.MONTHS - 1})", DATE,
             formula=True)
        self.ylast = 4 + max(len(self.o["ytd"]), 1)
        line("ytd_k", "Months of FY2027 closed", f"=MAX('Actuals FY27'!$C$5:$C${self.ylast})", "0",
             "Counted from the 'Actuals FY27' sheet: add a month there and the outlook rolls forward.", formula=True)

        section("Italy: employer costs")
        line("it_ivs", "INPS pension contribution (IVS), employer share", C.IT_IVS, PCT,
             "33% in total, 23.81% paid by the employer.")
        line("it_other", "Other INPS contributions and INAIL premium", C.IT_OTHER, PCT,
             "Illustrative: depends on the INPS classification and INAIL risk rate. Set per company.", True)
        line("tfr_div", "TFR divisor (annual base pay / divisor)", C.TFR_DIVISOR, "0.0",
             "Art. 2120 Civil Code. Applied to base pay only.")

        section("Poland: employer costs (2026)")
        line("pl_pen", "Pension contribution (emerytalne), capped", C.PL_PENSION, PCT)
        line("pl_dis", "Disability contribution (rentowe), capped", C.PL_DISABILITY, PCT)
        line("pl_acc", "Accident contribution (wypadkowe)", C.PL_ACCIDENT, PCT,
             "Reference rate. A payer with ten or more insured people has its own risk-based rate: use it.")
        line("pl_fp", "Labour Fund (Fundusz Pracy), not capped", C.PL_LABOUR_FUND, PCT)
        line("pl_fgsp", "Guaranteed Employee Benefits Fund (FGŚP), not capped", C.PL_FGSP, PCT)
        line("pl_ppk", "PPK employer basic contribution, not capped", C.PL_PPK, PCT)
        line("ppk_part", "Share of pay covered by PPK participants", C.PPK_PARTICIPATION, PCT1,
             "Illustrative.", True)
        line("cap_pln", "Annual cap on the pension and disability base, PLN", C.PL_CAP_PLN, COUNT,
             "2026: 30 x 9,420 PLN projected average wage. Update when the 2027 limit is published.")
        line("fx", "EUR/PLN", C.EUR_PLN, "0.0000", "ECB reference rate, monthly average June 2026.", True)
        line("cap_eur", "Annual cap in euro", f"=C{r - 2}/C{r - 1}", EUR, formula=True)
        line("min_pln", "Monthly minimum wage 2026, PLN", C.PL_MIN_WAGE_PLN, COUNT,
             "No Polish salary may fall below it: checked on the Reconciliation sheet.")
        line("min_eur", "Annual minimum wage in euro (full time)", f"=C{r - 1}*12/{self.refs['fx'].split('!')[1]}",
             EUR, formula=True)

        section("Germany: employer costs (2026)")
        line("de_pen", "Pension (Rentenversicherung), capped", C.DE_PENSION, PCT, "Half of 18.6%.")
        line("de_unemp", "Unemployment (Arbeitslosenversicherung), capped", C.DE_UNEMPLOYMENT, PCT, "Half of 2.6%.")
        line("de_health", "Health (Krankenversicherung), capped", C.DE_HEALTH, PCT, "Half of 14.6%.")
        line("de_extra", "Additional health contribution, employer half", C.DE_HEALTH_EXTRA, PCT,
             "Half of the 2.9% average; each insurer sets its own.", True)
        line("de_care", "Long-term care (Pflegeversicherung), capped", C.DE_CARE, PCT, "Half of 3.6% (Saxony differs).")
        line("de_ins", "Insolvency levy (U3), up to the pension ceiling", C.DE_INSOLVENCY, PCT)
        line("de_u2", "Maternity levy (U2), up to the pension ceiling", C.DE_U2, PCT, "Varies by insurer: illustrative.")
        line("de_acc", "Accident insurance (Berufsgenossenschaft)", C.DE_ACCIDENT, PCT,
             "2025 average of the trade associations: illustrative.", True)
        line("de_cap_rv", "Annual ceiling, pension and unemployment", C.DE_CAP_PENSION, EUR, "€8,450 a month.")
        line("de_cap_kv", "Annual ceiling, health and long-term care", C.DE_CAP_HEALTH, EUR, "€5,812.50 a month.")

        section("Spain: employer costs (2026)")
        line("es_common", "Common contingencies", C.ES_COMMON, PCT, "Orden PJC/297/2026.")
        line("es_mei", "Intergenerational equity mechanism (MEI)", C.ES_MEI, PCT)
        line("es_unemp", "Unemployment, open-ended contract", C.ES_UNEMPLOYMENT, PCT, "6.70% for fixed-term contracts.")
        line("es_fogasa", "FOGASA", C.ES_FOGASA, PCT)
        line("es_training", "Vocational training", C.ES_TRAINING, PCT)
        line("es_acc", "Accident and occupational disease (AT/EP)", C.ES_ACCIDENT, PCT,
             "Office work tariff: illustrative for other jobs.", True)
        line("es_cap", "Maximum contribution base, annual", C.ES_CAP, EUR, "€5,101.20 a month.")
        (f1, r1), (f2, r2), (f3, r3) = C.ES_SOLIDARITY
        line("es_s1", "Solidarity: floor of band 1 (annual)", f1, EUR, "Pay above the maximum base.")
        line("es_r1", "Solidarity: employer rate, band 1", r1, PCT)
        line("es_s2", "Solidarity: floor of band 2 (annual)", f2, EUR, "10% above the maximum base.")
        line("es_r2", "Solidarity: employer rate, band 2", r2, PCT)
        line("es_s3", "Solidarity: floor of band 3 (annual)", f3, EUR, "50% above the maximum base.")
        line("es_r3", "Solidarity: employer rate, band 3", r3, PCT)

        section("Target bonus by level (paid at target)")
        header(ws, r, ["Level", "Target"], start=2, height=18)
        r += 1
        first = r
        for level, t in C.BONUS_TARGET.items():
            put(ws, f"B{r}", level, color=BLUE)
            put(ws, f"C{r}", t, color=BLUE, fmt=PCT1)
            r += 1
        self.refs["levels"] = f"Settings!$B${first}:$B${r - 1}"
        self.refs["targets"] = f"Settings!$C${first}:$C${r - 1}"

        section("Growth by department (net, over the year)")
        header(ws, r, ["Department", "FY2026 budget", "FY2027 forecast", "Plan: June 2027"], start=2, height=30)
        r += 1
        first = r
        for d in C.DEPARTMENTS:
            put(ws, f"B{r}", d, color=BLUE)
            put(ws, f"C{r}", C.BUDGET_GROWTH[d], color=BLUE, fmt=PCT1)
            put(ws, f"D{r}", C.FORECAST_GROWTH[d], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"E{r}", C.PLAN_TARGET[d], color=BLUE, fmt=PCT1, fill=YELLOW)
            r += 1
        self.refs["depts"] = f"Settings!$B${first}:$B${r - 1}"
        self.refs["growth26"] = f"Settings!$C${first}:$C${r - 1}"
        self.refs["growth27"] = f"Settings!$D${first}:$D${r - 1}"
        self.refs["plan_target"] = f"Settings!$E${first}:$E${r - 1}"
        put(ws, f"H{first}", "Plan: the FTE the business wants at 30 June 2027 against 30 June 2026 (illustrative).",
            color=MUTED, italic=True)

        section("FY2027 by entity")
        header(ws, r, ["Entity", "Pay review", "Cost per hire", "Gross-pay remediation (€ a year)", "Marginal loaded cost (€ a year)"],
               start=2, height=30)
        r += 1
        first = r
        for c in C.ENTITIES:
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", C.MERIT[c], color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"D{r}", C.COST_PER_HIRE[c], color=BLUE, fmt=EUR)
            put(ws, f"E{r}", C.REMEDIATION[c], color=BLUE, fmt=EUR)
            R_ = self.refs
            rem_cost_formula = (f'=SUMIF({self.rng("country")},B{r},{self.rng("remediation_loaded_cost")})')
            put(ws, f"F{r}", rem_cost_formula, fmt=EUR)
            self.check("Settings", f"Marginal loaded remediation cost {c}", model.remediation_cost(self.o["roster"], c),
                       f"Settings!F{r}")
            r += 1
        for key, letter in (("ent", "B"), ("merit", "C"), ("cph", "D"), ("rem", "E"), ("rem_cost", "F")):
            self.refs[key] = f"Settings!${letter}${first}:${letter}${r - 1}"
        put(ws, f"H{first}", f"Gross-pay remediation is allocated pro rata to the FY2027 opening payroll. Marginal loaded cost is "
                             f"recalculated employee by employee with contribution ceilings and Italian TFR; source: "
                             f"pay-transparency-readiness-kit at commit {C.KIT_COMMIT}.",
            color=MUTED, italic=True)
        line("merit_month", "Pay review effective from month (1 = July)", C.MERIT_MONTH, "0")
        line("tth", "Time to hire, months", C.TIME_TO_HIRE, "0")

        section("Collective renewals (in scenarios that switch them on)")
        header(ws, r, ["Entity", "Rise", "From month"], start=2, height=18)
        r += 1
        first = r
        for c, (rise, month) in C.RENEWAL.items():
            put(ws, f"B{r}", c, color=BLUE)
            put(ws, f"C{r}", rise, color=BLUE, fmt=PCT1, fill=YELLOW)
            put(ws, f"D{r}", month, color=BLUE, fmt="0")
            r += 1
        for key, letter in (("ren_ent", "B"), ("ren_rise", "C"), ("ren_month", "D")):
            self.refs[key] = f"Settings!${letter}${first}:${letter}${r - 1}"
        put(ws, f"H{first}", "On top of the pay review. Illustrative: Italy's CCNL Terziario tranche of November "
                             "2026 and a January round in Germany and Spain, as a share of the whole payroll.",
            color=MUTED, italic=True)

        section("Scenarios")
        header(ws, r, ["Scenario", "Attrition x", "Replacement", "Growth x", "Freeze from month",
                       "Remediation from month", "Renewals (1 = on)", "EUR/PLN"], start=2, height=30)
        r += 1
        first = r
        for s in C.SCENARIOS:
            put(ws, f"B{r}", s[0], color=BLUE)
            for j, (v, fmt) in enumerate(zip(s[1:], ["0.00", PCT1, "0.00", "0", "0", "0", "0.0000"], strict=True)):
                put(ws, f"{col(3 + j)}{r}", v, color=BLUE, fmt=fmt, fill=YELLOW)
            r += 1
        self.refs["scen_first"] = first
        self.refs["scen_names"] = f"Settings!$B${first}:$B${r - 1}"
        put(ws, f"B{r}", "Freeze and remediation months: 0 means never. Month 4 = October 2026, month 7 = January 2027. "
                         "EUR/PLN prices Polish pay, set in zloty.", color=MUTED, italic=True)
        r += 2
        put(ws, f"B{r}", "Scenario shown on the Dashboard", bold=True)
        put(ws, f"C{r}", C.SCENARIOS[0][0], color=BLUE, fill=YELLOW)
        dv = DataValidation(type="list", formula1=f"={self.refs['scen_names']}")
        ws.add_data_validation(dv)
        dv.add(f"C{r}")
        self.refs["selected"] = f"Settings!$C${r}"

    # ------------------------------------------------------------------------------------------
    def roster(self, ws):
        r = self.r
        inputs = ["employee_id", "country", "department", "job_level", "fte", "salary", "hire_date", "exit_date"]
        derived = ["exit_key", "base", "bonus", "gross", "capped", "employer_social", "tfr", "loaded_cost",
                   "remediation_gross", "remediation_base", "remediation_loaded_cost"]
        names = inputs + derived
        header(ws, 1, names, height=32)
        for n in derived:
            ws[f"{self.rcol[n]}1"].fill = SUB_FILL
        c = self.rcol
        R = self.refs
        blue, black = font(BLUE), font()
        for i, row in enumerate(r[inputs].itertuples(index=False), start=2):
            for n, v in zip(inputs, row, strict=True):
                cell = ws[f"{c[n]}{i}"]
                if n in ("hire_date", "exit_date"):
                    cell.value = None if pd.isna(v) else v.to_pydatetime().date()
                    cell.number_format = DATE
                else:
                    cell.value = plain(v)
                cell.font = blue
            L = {k: f"{v}{i}" for k, v in c.items()}
            L_after = {**L, "gross": "(" + L["gross"] + "+" + L["remediation_gross"] + ")"}
            f = {
                "exit_key": f'=IF({L["exit_date"]}="",DATE(2099,12,31),{L["exit_date"]})',
                "base": f"={L['salary']}*{L['fte']}",
                "bonus": f"={L['base']}*INDEX({R['targets']},MATCH({L['job_level']},{R['levels']},0))",
                "gross": f"={L['base']}+{L['bonus']}",
                "capped": f"=MIN({L['gross']},{R['cap_eur']})",
                "employer_social": "=" + social(L, R),
                "tfr": f'=IF({L["country"]}="IT",{L["base"]}/{R["tfr_div"]},0)',
                "loaded_cost": f"={L['gross']}+{L['employer_social']}+{L['tfr']}",
                "remediation_gross": (f'=IFERROR(IF(AND({L["hire_date"]}<={R["closing"]},{L["exit_key"]}>{R["closing"]}),'
                                      f'{L["gross"]}/SUMIFS({self.rng("gross")},{self.rng("country")},{L["country"]},'
                                      f'{self.rng("hire_date")},"<="&{R["closing"]},{self.rng("exit_key")},">"&{R["closing"]})'
                                      f'*INDEX({R["rem"]},MATCH({L["country"]},{R["ent"]},0)),0),0)'),
                "remediation_base": (f'={L["remediation_gross"]}/(1+INDEX({R["targets"]},'
                                     f'MATCH({L["job_level"]},{R["levels"]},0)))'),
                "remediation_loaded_cost": (
                    f'={L["remediation_gross"]}+({social(L_after, R)}'
                    f'-{L["employer_social"]})+IF({L["country"]}="IT",{L["remediation_base"]}/{R["tfr_div"]},0)'),
            }
            fmts = {"exit_key": DATE, "base": EUR, "bonus": EUR, "gross": EUR, "capped": EUR,
                    "employer_social": EUR, "tfr": EUR, "loaded_cost": EUR, "remediation_gross": EUR,
                    "remediation_base": EUR, "remediation_loaded_cost": EUR}
            for n, formula in f.items():
                cell = ws[f"{c[n]}{i}"]
                cell.value = formula
                cell.font = black
                cell.number_format = fmts[n]
        for letter in c.values():
            ws.column_dimensions[letter].width = 13
        ws.column_dimensions[c["department"]].width = 18
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = f"A1:{col(len(names))}{self.rlast}"
        # a sample of employees for the reconciliation
        for i in list(range(0, len(r), max(1, len(r) // 40)))[:40]:
            self.check("Roster", f"{r.loc[i, 'employee_id']} loaded cost", r.loc[i, "loaded_cost"],
                       f"Roster!{c['loaded_cost']}{i + 2}")
        self.check("Roster", "Total loaded cost, all employees", r["loaded_cost"].sum(),
                   f"SUM(Roster!{c['loaded_cost']}2:{c['loaded_cost']}{self.rlast})")
        for cc in C.ENTITIES:
            self.check("Roster", f"Gross-pay remediation allocation, {cc}", C.REMEDIATION[cc],
                       f'SUMIF({self.rng("country")},"{cc}",{self.rng("remediation_gross")})')
            self.check("Roster", f"Marginal loaded remediation cost, {cc}", model.remediation_cost(r, cc),
                       f'SUMIF({self.rng("country")},"{cc}",{self.rng("remediation_loaded_cost")})')
        for cc in C.ENTITIES:                    # each country's formula branch, ceilings included
            self.check("Roster", f"Total loaded cost, {cc}", r.loc[r["country"] == cc, "loaded_cost"].sum(),
                       f'SUMIF({self.rng("country")},"{cc}",{self.rng("loaded_cost")})')
        for cc, cap, label in (("DE", C.DE_CAP_PENSION, "German pension ceiling"),
                               ("ES", C.ES_CAP, "Spanish maximum base")):
            self.check("Roster", f"Employees above the {label}", int(((r["country"] == cc) & (r["gross"] > cap)).sum()),
                       f'COUNTIFS({self.rng("country")},"{cc}",{self.rng("gross")},">"&{R["de_cap_rv" if cc == "DE" else "es_cap"]})')
        below = int(((r["country"] == "PL") & (r["salary"] < model.pl_min_wage_eur())).sum())
        self.check("Roster", "Polish full-time salaries below the 2026 minimum wage", below,
                   f'SUMPRODUCT(({self.rng("country")}="PL")*({self.rng("salary")}<{R["min_eur"]}))')

    def when(self, ref):
        """SUMIFS criteria for 'on the payroll at date ref'."""
        return f'{self.rng("hire_date")},"<="&{ref},{self.rng("exit_key")},">"&{ref}'

    def cell_criteria(self, row):
        return f'{self.rng("country")},$A{row},{self.rng("department")},$B{row}'

    # ------------------------------------------------------------------------------------------
    def actuals(self, ws):
        title(ws, "FY2026 actuals: month-end FTE and fully loaded cost",
              "Counted from the Roster: on the payroll at each month end. Cost is the annual loaded cost / 12.")
        widths(ws, {"A": 8, "B": 18, **{col(k): 10 for k in range(3, 30)}})
        months = [col(k) for k in range(3, 15)]           # C..N FTE
        cmonths = [col(k) for k in range(17, 29)]         # Q..AB cost
        put(ws, "A4", "Month end", bold=True)
        for j, (a, b) in enumerate(zip(months, cmonths, strict=True)):
            put(ws, f"{a}4", f"=EOMONTH({self.refs['fy26_start']},{j})", fmt=MONTH, bold=True, align="right")
            put(ws, f"{b}4", f"={a}4", fmt=MONTH, bold=True, align="right")
        header(ws, 5, ["Entity", "Department"] + ["FTE"] * 12 + ["Average FTE", ""] + ["Cost"] * 12 + ["Total cost"])
        act = self.o["actuals"].set_index(["country", "department", "month"])
        self.act_rows = {}
        row = 6
        for cty, d in self.cells:
            self.act_rows[(cty, d)] = row
            put(ws, f"A{row}", cty, color=BLUE)
            put(ws, f"B{row}", d, color=BLUE)
            for j, (a, b) in enumerate(zip(months, cmonths, strict=True), start=1):
                put(ws, f"{a}{row}", f"=SUMIFS({self.rng('fte')},{self.cell_criteria(row)},{self.when(f'{a}$4')})", fmt=FTE)
                put(ws, f"{b}{row}", f"=SUMIFS({self.rng('loaded_cost')},{self.cell_criteria(row)},{self.when(f'{a}$4')})/12",
                    fmt=EURK)
                if j in (1, 6, 12):
                    self.check("Actuals FY26", f"{cty} {d} month {j} FTE", act.loc[(cty, d, j), "fte"], f"'Actuals FY26'!{a}{row}")
                    self.check("Actuals FY26", f"{cty} {d} month {j} cost", act.loc[(cty, d, j), "cost"], f"'Actuals FY26'!{b}{row}")
            put(ws, f"O{row}", f"=AVERAGE(C{row}:N{row})", fmt=FTE, bold=True)
            put(ws, f"AC{row}", f"=SUM(Q{row}:AB{row})", fmt=EUR, bold=True)
            row += 1
        self.act_total = {}
        for cty in C.ENTITIES:
            rows = [self.act_rows[(cty, d)] for d in C.DEPARTMENTS]
            put(ws, f"A{row}", cty, bold=True)
            put(ws, f"B{row}", "Total", bold=True)
            for a in months + ["O"] + cmonths + ["AC"]:
                put(ws, f"{a}{row}", f"=SUM({a}{rows[0]}:{a}{rows[-1]})", bold=True,
                    fmt=FTE if a in months + ["O"] else (EUR if a == "AC" else EURK), fill=BAND_FILL)
            self.act_total[cty] = row
            row += 1
        ws.freeze_panes = "C6"

    def budget(self, ws):
        title(ws, "FY2026 budget: the plan set at 30 June 2025",
              "Opening FTE and cost per FTE from the Roster at the opening date; FTE grows in a straight line to the planned level.")
        widths(ws, {"A": 8, "B": 18, "C": 11, "D": 13, "E": 10, **{col(k): 10 for k in range(6, 34)}})
        mcols = [col(k) for k in range(6, 18)]        # F..Q FTE
        ccols = [col(k) for k in range(20, 32)]       # T..AE cost
        put(ws, "E4", "Month", bold=True)
        for j, (a, b) in enumerate(zip(mcols, ccols, strict=True), start=1):
            put(ws, f"{a}4", j, bold=True, align="right")
            put(ws, f"{b}4", j, bold=True, align="right")
        header(ws, 5, ["Entity", "Department", "Opening FTE", "Cost per FTE", "Growth"] + ["FTE"] * 12
               + ["Average FTE", ""] + ["Cost"] * 12 + ["Total cost"])
        bud = self.o["budget"].set_index(["country", "department", "month"]).sort_index()
        self.bud_rows = {}
        row = 6
        opening = self.refs["opening"]
        for cty, d in self.cells:
            self.bud_rows[(cty, d)] = row
            put(ws, f"A{row}", cty, color=BLUE)
            put(ws, f"B{row}", d, color=BLUE)
            put(ws, f"C{row}", f"=SUMIFS({self.rng('fte')},{self.cell_criteria(row)},{self.when(opening)})", fmt=FTE)
            put(ws, f"D{row}", f"=SUMIFS({self.rng('loaded_cost')},{self.cell_criteria(row)},{self.when(opening)})/C{row}",
                fmt=EUR)
            put(ws, f"E{row}", f"=INDEX({self.refs['growth26']},MATCH(B{row},{self.refs['depts']},0))", fmt=PCT1)
            for a, b in zip(mcols, ccols, strict=True):
                put(ws, f"{a}{row}", f"=$C{row}*(1+$E{row}*{a}$4/12)", fmt=FTE)
                put(ws, f"{b}{row}", f"={a}{row}*$D{row}/12", fmt=EURK)
            put(ws, f"R{row}", f"=AVERAGE(F{row}:Q{row})", fmt=FTE, bold=True)
            put(ws, f"AF{row}", f"=SUM(T{row}:AE{row})", fmt=EUR, bold=True)
            self.check("Budget FY26", f"{cty} {d} month 12 FTE", bud.loc[(cty, d, 12), "fte"], f"'Budget FY26'!Q{row}")
            self.check("Budget FY26", f"{cty} {d} total cost", bud.loc[(cty, d), "cost"].sum(), f"'Budget FY26'!AF{row}")
            row += 1
        ws.freeze_panes = "C6"

    def variance(self, ws):
        title(ws, "FY2026: actual against budget",
              "Volume = FTE difference at budget cost per FTE. Rate = cost per FTE difference at actual FTE. "
              "Mix = department volumes minus the entity's pure volume effect.")
        widths(ws, {"A": 8, "B": 18, **{col(k): 13 for k in range(3, 14)}})
        heads = ["Entity", "Department", "Budget FTE", "Actual FTE", "Budget cost", "Actual cost", "Budget cost per FTE",
                 "Actual cost per FTE", "Volume", "Mix", "Rate", "Variance"]
        header(ws, 4, heads, height=32)
        vd = self.o["variance_dept"].set_index(["country", "department"])
        ve = self.o["variance_entity"].set_index("country")
        row = 5
        self.var_rows = {}
        for cty in C.ENTITIES:
            first = row
            for d in C.DEPARTMENTS:
                a, b = self.act_rows[(cty, d)], self.bud_rows[(cty, d)]
                put(ws, f"A{row}", cty, color=BLUE)
                put(ws, f"B{row}", d, color=BLUE)
                put(ws, f"C{row}", f"='Budget FY26'!R{b}", color=GREEN, fmt=FTE)
                put(ws, f"D{row}", f"='Actuals FY26'!O{a}", color=GREEN, fmt=FTE)
                put(ws, f"E{row}", f"='Budget FY26'!AF{b}", color=GREEN, fmt=EUR)
                put(ws, f"F{row}", f"='Actuals FY26'!AC{a}", color=GREEN, fmt=EUR)
                put(ws, f"G{row}", f"=E{row}/C{row}", fmt=EUR)
                put(ws, f"H{row}", f"=F{row}/D{row}", fmt=EUR)
                put(ws, f"I{row}", f"=(D{row}-C{row})*G{row}", fmt=EUR)
                put(ws, f"K{row}", f"=(H{row}-G{row})*D{row}", fmt=EUR)
                put(ws, f"L{row}", f"=F{row}-E{row}", fmt=EUR, bold=True)
                v = vd.loc[(cty, d)]
                for letter, key in (("I", "volume"), ("K", "rate"), ("L", "variance")):
                    self.check("Variance FY26", f"{cty} {d} {key}", v[key], f"'Variance FY26'!{letter}{row}")
                row += 1
            last = row - 1
            put(ws, f"A{row}", cty, bold=True)
            put(ws, f"B{row}", "Total", bold=True)
            for letter in "CDEF":
                put(ws, f"{letter}{row}", f"=SUM({letter}{first}:{letter}{last})", bold=True,
                    fmt=FTE if letter in "CD" else EUR, fill=BAND_FILL)
            put(ws, f"G{row}", f"=E{row}/C{row}", fmt=EUR, bold=True, fill=BAND_FILL)
            put(ws, f"H{row}", f"=F{row}/D{row}", fmt=EUR, bold=True, fill=BAND_FILL)
            put(ws, f"I{row}", f"=(D{row}-C{row})*G{row}", fmt=EUR, bold=True, fill=BAND_FILL)
            put(ws, f"J{row}", f"=SUM(I{first}:I{last})-I{row}", fmt=EUR, bold=True, fill=BAND_FILL)
            put(ws, f"K{row}", f"=SUM(K{first}:K{last})", fmt=EUR, bold=True, fill=BAND_FILL)
            put(ws, f"L{row}", f"=F{row}-E{row}", fmt=EUR, bold=True, fill=BAND_FILL)
            e = ve.loc[cty]
            for letter, key in (("I", "volume"), ("J", "mix"), ("K", "rate"), ("L", "variance"),
                                ("E", "budget_cost"), ("F", "actual_cost")):
                self.check("Variance FY26", f"{cty} total {key}", e[key], f"'Variance FY26'!{letter}{row}")
            self.var_rows[cty] = row
            row += 2
        put(ws, f"A{row}", "Check: volume + mix + rate = variance for each entity.", color=MUTED, italic=True)
        for cty, vr in self.var_rows.items():
            row += 1
            put(ws, f"B{row}", cty)
            put(ws, f"C{row}", f'=IF(ABS(I{vr}+J{vr}+K{vr}-L{vr})<0.01,"Adds up","Does not add up")')

    def drivers(self, ws):
        title(ws, "FY2027 drivers, from FY2026 actuals",
              "Starting FTE and cost per FTE at 30 June 2026; attrition is FY2026 leavers' FTE over average FTE.")
        widths(ws, {"A": 8, "B": 18, **{col(k): 13 for k in range(3, 11)}})
        header(ws, 4, ["Entity", "Department", "Starting FTE", "Cost per FTE", "FY2026 leavers (FTE)",
                       "FY2026 average FTE", "Attrition, annual", "Growth FY2027", "Pay review", "Cost per hire"],
               height=32)
        attr = self.o["attrition"].set_index(["country", "department"])
        start = self.o["start"].set_index(["country", "department"])
        closing, opening = self.refs["closing"], self.refs["opening"]
        self.drv_rows = {}
        for row, (cty, d) in enumerate(self.cells, start=5):
            self.drv_rows[(cty, d)] = row
            put(ws, f"A{row}", cty, color=BLUE)
            put(ws, f"B{row}", d, color=BLUE)
            put(ws, f"C{row}", f"=SUMIFS({self.rng('fte')},{self.cell_criteria(row)},{self.when(closing)})", fmt=FTE)
            put(ws, f"D{row}", f"=SUMIFS({self.rng('loaded_cost')},{self.cell_criteria(row)},{self.when(closing)})/C{row}",
                fmt=EUR)
            put(ws, f"E{row}", (f'=SUMIFS({self.rng("fte")},{self.cell_criteria(row)},{self.rng("exit_key")},">"&{opening},'
                                f'{self.rng("exit_key")},"<="&{closing})'), fmt=FTE)
            put(ws, f"F{row}", f"='Actuals FY26'!O{self.act_rows[(cty, d)]}", color=GREEN, fmt=FTE)
            put(ws, f"G{row}", f"=E{row}/F{row}", fmt=PCT1)
            put(ws, f"H{row}", f"=INDEX({self.refs['growth27']},MATCH(B{row},{self.refs['depts']},0))", fmt=PCT1)
            put(ws, f"I{row}", f"=INDEX({self.refs['merit']},MATCH(A{row},{self.refs['ent']},0))", fmt=PCT1)
            put(ws, f"J{row}", f"=INDEX({self.refs['cph']},MATCH(A{row},{self.refs['ent']},0))", fmt=EUR)
            self.check("Drivers FY27", f"{cty} {d} starting FTE", start.loc[(cty, d), "fte"], f"'Drivers FY27'!C{row}")
            self.check("Drivers FY27", f"{cty} {d} cost per FTE", start.loc[(cty, d), "rate"], f"'Drivers FY27'!D{row}")
            self.check("Drivers FY27", f"{cty} {d} attrition", attr.loc[(cty, d), "rate"], f"'Drivers FY27'!G{row}")

    def forecast(self, ws, k, scenario):
        name = scenario[0]
        s_row = self.refs["scen_first"] + k
        title(ws, f"FY2027 forecast: {name}",
              "FTE(m) = FTE(m-1) - leavers + hires. Leavers = FTE(m-1) x monthly attrition. Hires = backfills of leavers "
              "from 'time to hire' months earlier x replacement, plus planned growth; none after a hiring freeze.")
        widths(ws, {"A": 8, "B": 18, "C": 12, "D": 11, **{col(k2): 10 for k2 in range(5, 25)}})
        params = ["Attrition x", "Replacement", "Growth x", "Freeze from month", "Remediation from month",
                  "Renewals", "EUR/PLN"]
        for j, p in enumerate(params):
            put(ws, f"{col(5 + 2 * j)}3", p, bold=True)
            put(ws, f"{col(6 + 2 * j)}3", f"=Settings!{col(3 + j)}{s_row}", color=GREEN)
        att_x, repl, growth_x, freeze, rem_from, renew, eur_pln = (f"${col(6 + 2 * j)}$3" for j in range(7))
        fx = self.refs["fx"]
        months = [col(k2) for k2 in range(5, 17)]          # E..P
        put(ws, "D5", 0, bold=True, align="right")
        for j, a in enumerate(months, start=1):
            put(ws, f"{a}5", j, bold=True, align="right")
        header(ws, 6, ["Entity", "Department", "Line", "Opening"] + [f"M{j}" for j in range(1, 13)]
               + ["FY total / avg", "Monthly attrition", "Monthly growth", "Cost per FTE", "Pay review", "FX factor",
                  "Renewal", "Renewal from month"])
        f, rem = self.o["forecasts"][name]
        fi = f.set_index(["country", "department", "month"]).sort_index()
        tth, mm = self.refs["tth"], self.refs["merit_month"]
        row = 7
        blocks = {c: [] for c in C.ENTITIES}
        for cty, d in self.cells:
            drv = self.drv_rows[(cty, d)]
            fr, lr, hr, cr, kr = row, row + 1, row + 2, row + 3, row + 4
            blocks[cty].append((fr, cr, kr, hr))
            for rr, label in zip((fr, lr, hr, cr, kr), ("FTE", "Leavers", "Hires", "Payroll cost", "Hiring cost"), strict=True):
                put(ws, f"A{rr}", cty, color=BLUE)
                put(ws, f"B{rr}", d, color=BLUE)
                put(ws, f"C{rr}", label, bold=label == "FTE")
            put(ws, f"D{fr}", f"='Drivers FY27'!C{drv}", color=GREEN, fmt=FTE)
            put(ws, f"R{fr}", f"='Drivers FY27'!G{drv}*{att_x}/12", fmt="0.000%")
            put(ws, f"S{fr}", f"='Drivers FY27'!H{drv}*{growth_x}", fmt=PCT1)
            put(ws, f"T{fr}", f"='Drivers FY27'!D{drv}", color=GREEN, fmt=EUR)
            put(ws, f"U{fr}", f"='Drivers FY27'!I{drv}", color=GREEN, fmt=PCT1)
            put(ws, f"V{fr}", f'=IF($A{fr}="PL",{fx}/{eur_pln},1)', fmt="0.0000")
            put(ws, f"W{fr}", f"=INDEX({self.refs['ren_rise']},MATCH($A{fr},{self.refs['ren_ent']},0))*{renew}",
                fmt=PCT1)
            put(ws, f"X{fr}", f"=INDEX({self.refs['ren_month']},MATCH($A{fr},{self.refs['ren_ent']},0))", fmt="0")
            prev = "D"
            for a in months:
                # Backfills look only at earlier months' leavers: a range reaching the current or later
                # months would make Excel see a circular reference through INDEX.
                earlier = "E" if prev == "D" else prev
                put(ws, f"{a}{lr}", f"={prev}{fr}*$R{fr}", fmt=FTE)
                put(ws, f"{a}{hr}", (f"=IF(AND({freeze}>0,{a}$5>={freeze}),0,"
                                     f"IF({a}$5>{tth},INDEX($E{lr}:{earlier}{lr},{a}$5-{tth}),$D{fr}*$R{fr})*{repl}"
                                     f"+$D{fr}*$S{fr}/12)"), fmt=FTE)
                put(ws, f"{a}{fr}", f"={prev}{fr}-{a}{lr}+{a}{hr}", fmt=FTE, bold=True)
                put(ws, f"{a}{cr}", (f"={a}{fr}*($T{fr}*$V{fr}*(1+IF({a}$5>={mm},$U{fr},0))"
                                     f"*(1+IF(AND($X{fr}>0,{a}$5>=$X{fr}),$W{fr},0)))/12"), fmt=EURK)
                put(ws, f"{a}{kr}", f"={a}{hr}*'Drivers FY27'!$J${drv}", fmt=EURK)
                prev = a
            put(ws, f"Q{fr}", f"=AVERAGE(E{fr}:P{fr})", fmt=FTE, bold=True)
            for rr, fmt in ((lr, FTE), (hr, FTE), (cr, EUR), (kr, EUR)):
                put(ws, f"Q{rr}", f"=SUM(E{rr}:P{rr})", fmt=fmt, bold=True)
            for j in (1, 7, 12):
                self.check(f"FY27 {name}", f"{cty} {d} month {j} FTE", fi.loc[(cty, d, j), "fte"], f"'{ws.title}'!{months[j - 1]}{fr}")
            self.check(f"FY27 {name}", f"{cty} {d} payroll cost", fi.loc[(cty, d), "cost"].sum(), f"'{ws.title}'!Q{cr}")
            self.check(f"FY27 {name}", f"{cty} {d} hires", fi.loc[(cty, d), "hires"].sum(), f"'{ws.title}'!Q{hr}")
            for rr in (fr, lr, hr, cr, kr):
                if (rr - 7) // 5 % 2 == 0:
                    for a in ["A", "B", "C", "D"] + months + ["Q"]:
                        ws[f"{a}{rr}"].fill = BAND_FILL
            row += 5
        # entity totals
        row += 1
        self.fc_tot = getattr(self, "fc_tot", {})
        for cty in C.ENTITIES:
            fr_list = [b[0] for b in blocks[cty]]
            cr_list = [b[1] for b in blocks[cty]]
            kr_list = [b[2] for b in blocks[cty]]
            hr_list = [b[3] for b in blocks[cty]]
            ent_row = f"MATCH(\"{cty}\",{self.refs['ent']},0)"
            tf, tc, tr, tk, th = row, row + 1, row + 2, row + 3, row + 4
            for rr, label in zip((tf, tc, tr, tk, th), ("Total FTE", "Payroll cost", "Pay-equity remediation",
                                                         "Hiring cost", "Hires"), strict=True):
                put(ws, f"A{rr}", cty, bold=True)
                put(ws, f"C{rr}", label, bold=True)
            for a in ["D"] + months:
                put(ws, f"{a}{tf}", "=" + "+".join(f"{a}{x}" for x in fr_list), fmt=FTE, bold=True, fill=BAND_FILL)
            for a in months:
                put(ws, f"{a}{tc}", "=" + "+".join(f"{a}{x}" for x in cr_list), fmt=EURK, fill=BAND_FILL)
                fx_cty = f"*({fx}/{eur_pln})" if cty == "PL" else ""
                put(ws, f"{a}{tr}", (f"=IF(AND({rem_from}>0,{a}$5>={rem_from}),"
                                     f"INDEX({self.refs['rem_cost']},{ent_row})"
                                     f"{fx_cty}/12,0)"),
                    fmt=EURK, fill=BAND_FILL)
                put(ws, f"{a}{tk}", "=" + "+".join(f"{a}{x}" for x in kr_list), fmt=EURK, fill=BAND_FILL)
                put(ws, f"{a}{th}", "=" + "+".join(f"{a}{x}" for x in hr_list), fmt=FTE, fill=BAND_FILL)
            put(ws, f"Q{tf}", f"=AVERAGE(E{tf}:P{tf})", fmt=FTE, bold=True, fill=BAND_FILL)
            for rr in (tc, tr, tk, th):
                put(ws, f"Q{rr}", f"=SUM(E{rr}:P{rr})", fmt=EUR if rr != th else FTE, bold=True, fill=BAND_FILL)
            self.fc_tot[(name, cty)] = {"fte_avg": f"'{ws.title}'!Q{tf}", "closing": f"'{ws.title}'!P{tf}",
                                        "payroll": f"'{ws.title}'!Q{tc}", "remediation": f"'{ws.title}'!Q{tr}",
                                        "hiring": f"'{ws.title}'!Q{tk}", "hires": f"'{ws.title}'!Q{th}",
                                        "sheet": ws.title, "fte_row": tf, "pay_row": tc}
            row += 6
        ws.freeze_panes = "E7"

    def ya(self, letter):
        return f"'Actuals FY27'!${letter}$5:${letter}${self.ylast}"

    def ytd_sheet(self, ws):
        title(ws, "FY2027 actuals so far (SYNTHETIC)",
              "The closed months as a payroll extract would give them: month-end FTE, leavers and hires in the month, "
              "payroll cost. Invented for the demonstration by src/ytd.py, with drivers that depart from the plan.")
        widths(ws, {"A": 8, "B": 18, "C": 8, "D": 12, "E": 12, "F": 12, "G": 16})
        header(ws, 4, ["Entity", "Department", "Month", "FTE", "Leavers", "Hires", "Payroll cost"], height=20)
        y = self.o["ytd"]
        row = 5
        for v in y.itertuples(index=False):
            put(ws, f"A{row}", v.country, color=BLUE)
            put(ws, f"B{row}", v.department, color=BLUE)
            put(ws, f"C{row}", v.month, color=BLUE, fmt="0")
            for letter, x in (("D", v.fte), ("E", v.leavers), ("F", v.hires)):
                put(ws, f"{letter}{row}", x, color=BLUE, fmt=FTE)
            put(ws, f"G{row}", v.cost, color=BLUE, fmt=EUR)
            row += 1
        row = self.ylast + 2
        put(ws, f"B{row}", "Total", bold=True)
        for letter, key, fmt in (("D", "fte", FTE), ("E", "leavers", FTE), ("F", "hires", FTE), ("G", "cost", EUR)):
            put(ws, f"{letter}{row}", f"=SUM({letter}5:{letter}{self.ylast})", fmt=fmt, bold=True)
            self.check("Actuals FY27", f"Total {key}, closed months", y[key].sum(), f"'Actuals FY27'!{letter}{row}")
        ws.freeze_panes = "A5"

    def outlook(self, ws):
        title(ws, "FY2027 outlook: actuals so far, then the re-forecast",
              "Closed months come from 'Actuals FY27'. Then the base case's rules from where the year has got to: "
              "the closed months' attrition (leavers over FTE, a month) and the last closed month's cost per FTE, "
              "still due the pay review if it has not started.")
        widths(ws, {"A": 8, "B": 18, "C": 12, "D": 11, **{col(k2): 10 for k2 in range(5, 23)}})
        base = self.refs["scen_first"]
        for j, (label, ref) in enumerate((("Months closed", self.refs["ytd_k"]), ("Attrition x", f"Settings!C{base}"),
                                          ("Replacement", f"Settings!D{base}"), ("Growth x", f"Settings!E{base}"))):
            put(ws, f"{col(5 + 2 * j)}3", label, bold=True)
            put(ws, f"{col(6 + 2 * j)}3", f"={ref}", color=GREEN)
        kk, att_x, repl, growth_x = "$F$3", "$H$3", "$J$3", "$L$3"
        months = [col(k2) for k2 in range(5, 17)]
        put(ws, "D5", 0, bold=True, align="right")
        for j, a in enumerate(months, start=1):
            put(ws, f"{a}4", f'=IF({a}$5<={kk},"Actual","Forecast")', color=MUTED, italic=True, align="right")
            put(ws, f"{a}5", j, bold=True, align="right")
        header(ws, 6, ["Entity", "Department", "Line", "Opening"] + [f"M{j}" for j in range(1, 13)]
               + ["FY total / avg", "Monthly attrition", "Monthly growth", "Cost per FTE (run-rate)", "Pay review",
                  "Cost per hire"])
        om = self.o["outlook"].set_index(["country", "department", "month"]).sort_index()
        oc = self.o["outlook_cells"].set_index(["country", "department"])
        k = int(self.o["ytd"]["month"].max()) if len(self.o["ytd"]) else 0
        tth, mm = self.refs["tth"], self.refs["merit_month"]
        self.ol_rows, self.ol_tot = {}, {}
        blocks = {c: [] for c in C.ENTITIES}
        row = 7
        for cty, d in self.cells:
            drv = self.drv_rows[(cty, d)]
            fr, lr, hr, cr, kr = row, row + 1, row + 2, row + 3, row + 4
            self.ol_rows[(cty, d)] = (fr, lr, hr, cr, kr)
            blocks[cty].append((fr, lr, hr, cr, kr))
            for rr, label in zip((fr, lr, hr, cr, kr), ("FTE", "Leavers", "Hires", "Payroll cost", "Hiring cost"), strict=True):
                put(ws, f"A{rr}", cty, color=BLUE)
                put(ws, f"B{rr}", d, color=BLUE)
                put(ws, f"C{rr}", label, bold=label == "FTE")
            crit = f"{self.ya('A')},$A{fr},{self.ya('B')},$B{fr}"
            put(ws, f"D{fr}", f"='Drivers FY27'!C{drv}", color=GREEN, fmt=FTE)
            put(ws, f"R{fr}", (f"=IF({kk}>0,SUMIFS({self.ya('E')},{crit})/SUMIFS({self.ya('D')},{crit}),"
                               f"'Drivers FY27'!G{drv}*{att_x}/12)"), fmt="0.000%")
            put(ws, f"S{fr}", f"='Drivers FY27'!H{drv}*{growth_x}", fmt=PCT1)
            put(ws, f"T{fr}", (f"=IF({kk}>0,SUMIFS({self.ya('G')},{crit},{self.ya('C')},{kk})*12"
                               f"/SUMIFS({self.ya('D')},{crit},{self.ya('C')},{kk}),'Drivers FY27'!D{drv})"), fmt=EUR)
            put(ws, f"U{fr}", f"='Drivers FY27'!I{drv}", color=GREEN, fmt=PCT1)
            put(ws, f"V{fr}", f"='Drivers FY27'!J{drv}", color=GREEN, fmt=EUR)
            prev = "D"
            for a in months:
                earlier = "E" if prev == "D" else prev
                actual = lambda x, a=a, crit=crit: f"SUMIFS({self.ya(x)},{crit},{self.ya('C')},{a}$5)"
                put(ws, f"{a}{lr}", f"=IF({a}$5<={kk},{actual('E')},{prev}{fr}*$R{fr})", fmt=FTE)
                put(ws, f"{a}{hr}", (f"=IF({a}$5<={kk},{actual('F')},"
                                     f"IF({a}$5>{tth},INDEX($E{lr}:{earlier}{lr},{a}$5-{tth}),$D{fr}*$R{fr})*{repl}"
                                     f"+$D{fr}*$S{fr}/12)"), fmt=FTE)
                put(ws, f"{a}{fr}", f"=IF({a}$5<={kk},{actual('D')},{prev}{fr}-{a}{lr}+{a}{hr})", fmt=FTE, bold=True)
                put(ws, f"{a}{cr}", (f"=IF({a}$5<={kk},{actual('G')},{a}{fr}*($T{fr}*(1+IF({a}$5>={mm},$U{fr},0))"
                                     f"/(1+IF({kk}>={mm},$U{fr},0)))/12)"), fmt=EURK)
                put(ws, f"{a}{kr}", f"={a}{hr}*$V{fr}", fmt=EURK)
                prev = a
            put(ws, f"Q{fr}", f"=AVERAGE(E{fr}:P{fr})", fmt=FTE, bold=True)
            for rr, fmt in ((lr, FTE), (hr, FTE), (cr, EUR), (kr, EUR)):
                put(ws, f"Q{rr}", f"=SUM(E{rr}:P{rr})", fmt=fmt, bold=True)
            sh = "'Outlook FY27'"
            self.check("Outlook FY27", f"{cty} {d} monthly attrition", oc.loc[(cty, d), "attrition"], f"{sh}!R{fr}")
            self.check("Outlook FY27", f"{cty} {d} cost per FTE (run-rate)", oc.loc[(cty, d), "rate0"], f"{sh}!T{fr}")
            for j in sorted({1, max(k, 1), min(k + 1, C.MONTHS), C.MONTHS}):
                self.check("Outlook FY27", f"{cty} {d} month {j} FTE", om.loc[(cty, d, j), "fte"],
                           f"{sh}!{months[j - 1]}{fr}")
            self.check("Outlook FY27", f"{cty} {d} payroll cost", om.loc[(cty, d), "cost"].sum(), f"{sh}!Q{cr}")
            self.check("Outlook FY27", f"{cty} {d} hires", om.loc[(cty, d), "hires"].sum(), f"{sh}!Q{hr}")
            if (row - 7) // 5 % 2 == 0:
                for rr in (fr, lr, hr, cr, kr):
                    for a in ["A", "B", "C", "D"] + months + ["Q"]:
                        ws[f"{a}{rr}"].fill = BAND_FILL
            row += 5
        row += 1
        for cty in C.ENTITIES:
            rows = dict(zip(("Total FTE", "Leavers", "Hires", "Payroll cost", "Hiring cost"),
                            range(row, row + 5), strict=True))
            for (label, rr), j in zip(rows.items(), range(5), strict=True):
                put(ws, f"A{rr}", cty, bold=True)
                put(ws, f"C{rr}", label, bold=True)
                cols = ["D"] + months if j == 0 else months
                for a in cols:
                    put(ws, f"{a}{rr}", "=" + "+".join(f"{a}{b[j]}" for b in blocks[cty]),
                        fmt=FTE if j < 3 else EURK, bold=j == 0, fill=BAND_FILL)
                put(ws, f"Q{rr}", f"=AVERAGE(E{rr}:P{rr})" if j == 0 else f"=SUM(E{rr}:P{rr})",
                    fmt=FTE if j < 3 else EUR, bold=True, fill=BAND_FILL)
            self.ol_tot[cty] = {"fte_avg": f"'Outlook FY27'!Q{rows['Total FTE']}",
                                "closing": f"'Outlook FY27'!P{rows['Total FTE']}",
                                "payroll": f"'Outlook FY27'!Q{rows['Payroll cost']}",
                                "hiring": f"'Outlook FY27'!Q{rows['Hiring cost']}",
                                "fte_row": rows["Total FTE"], "pay_row": rows["Payroll cost"]}
            row += 6
        ws.freeze_panes = "E7"

    def plan(self, ws):
        title(ws, "FY2027 headcount plan: the hires it takes to land on the June 2027 target",
              "Until a search started now can fill a post, the outlook's hires (already in the pipeline); then the "
              "same hires each month. With attrition a, q = 1 - a and n months from FTE F: "
              "hires a month = (target - F x q^n) x a / (1 - q^n), none if the year would close at or above target without hiring.")
        widths(ws, {"A": 8, "B": 18, "C": 12, "D": 11, **{col(k2): 10 for k2 in range(5, 24)}})
        for j, (label, ref) in enumerate((("Months closed", "'Outlook FY27'!$F$3"), ("Time to hire", self.refs["tth"]))):
            put(ws, f"{col(5 + 2 * j)}3", label, bold=True)
            put(ws, f"{col(6 + 2 * j)}3", f"={ref}", color=GREEN)
        put(ws, "I3", "First month of plan hires", bold=True)
        put(ws, "J3", "=F3+H3+1")
        kk, first_m = "$F$3", "$J$3"
        months = [col(k2) for k2 in range(5, 17)]
        put(ws, "D5", 0, bold=True, align="right")
        for j, a in enumerate(months, start=1):
            put(ws, f"{a}5", j, bold=True, align="right")
        header(ws, 6, ["Entity", "Department", "Line", "Opening"] + [f"M{j}" for j in range(1, 13)]
               + ["FY total / avg", "Monthly attrition", "Target, June 2027", "FTE when plan hires start",
                  "Months of plan hires", "Plan hires a month", "Cost per hire"])
        pm = self.o["plan"].set_index(["country", "department", "month"]).sort_index()
        pc = self.o["plan_cells"].set_index(["country", "department"])
        mm = self.refs["merit_month"]
        blocks = {c: [] for c in C.ENTITIES}
        self.pl_tot = {}
        row = 7
        o = "'Outlook FY27'"
        for cty, d in self.cells:
            drv = self.drv_rows[(cty, d)]
            ofr, olr, ohr, ocr, _ = self.ol_rows[(cty, d)]
            fr, lr, hr, cr, kr = row, row + 1, row + 2, row + 3, row + 4
            blocks[cty].append((fr, lr, hr, cr, kr))
            for rr, label in zip((fr, lr, hr, cr, kr), ("FTE", "Leavers", "Hires", "Payroll cost", "Hiring cost"), strict=True):
                put(ws, f"A{rr}", cty, color=BLUE)
                put(ws, f"B{rr}", d, color=BLUE)
                put(ws, f"C{rr}", label, bold=label == "FTE")
            put(ws, f"D{fr}", f"='Drivers FY27'!C{drv}", color=GREEN, fmt=FTE)
            put(ws, f"R{fr}", f"={o}!R{ofr}", color=GREEN, fmt="0.000%")
            put(ws, f"S{fr}", f"=D{fr}*(1+INDEX({self.refs['plan_target']},MATCH(B{fr},{self.refs['depts']},0)))",
                fmt=FTE)
            put(ws, f"T{fr}", f"=IF({first_m}-1>0,INDEX({o}!$E{ofr}:$P{ofr},MIN({first_m}-1,{C.MONTHS})),D{fr})",
                fmt=FTE)
            put(ws, f"U{fr}", f"={C.MONTHS}+1-{first_m}", fmt="0")
            put(ws, f"V{fr}", (f"=IF(U{fr}<=0,0,IF(R{fr}>0,MAX(0,(S{fr}-T{fr}*POWER(1-R{fr},U{fr}))*R{fr}"
                               f"/(1-POWER(1-R{fr},U{fr}))),MAX(0,(S{fr}-T{fr})/U{fr})))"), fmt="0.00", bold=True)
            put(ws, f"W{fr}", f"='Drivers FY27'!J{drv}", color=GREEN, fmt=EUR)
            prev = "D"
            for a in months:
                early = f"{a}$5<{first_m}"
                put(ws, f"{a}{lr}", f"=IF({early},{o}!{a}{olr},{prev}{fr}*$R{fr})", fmt=FTE)
                put(ws, f"{a}{hr}", f"=IF({early},{o}!{a}{ohr},$V{fr})", fmt=FTE)
                put(ws, f"{a}{fr}", f"=IF({early},{o}!{a}{ofr},{prev}{fr}-{a}{lr}+{a}{hr})", fmt=FTE, bold=True)
                put(ws, f"{a}{cr}", (f"=IF({early},{o}!{a}{ocr},{a}{fr}*({o}!$T{ofr}*(1+IF({a}$5>={mm},{o}!$U{ofr},0))"
                                     f"/(1+IF({kk}>={mm},{o}!$U{ofr},0)))/12)"), fmt=EURK)
                put(ws, f"{a}{kr}", f"={a}{hr}*$W{fr}", fmt=EURK)
                prev = a
            put(ws, f"Q{fr}", f"=AVERAGE(E{fr}:P{fr})", fmt=FTE, bold=True)
            for rr, fmt in ((lr, FTE), (hr, FTE), (cr, EUR), (kr, EUR)):
                put(ws, f"Q{rr}", f"=SUM(E{rr}:P{rr})", fmt=fmt, bold=True)
            sh = "'Plan FY27'"
            self.check("Plan FY27", f"{cty} {d} target FTE", pc.loc[(cty, d), "target"], f"{sh}!S{fr}")
            self.check("Plan FY27", f"{cty} {d} plan hires a month", pc.loc[(cty, d), "monthly_hires"], f"{sh}!V{fr}")
            self.check("Plan FY27", f"{cty} {d} June 2027 FTE", pm.loc[(cty, d, C.MONTHS), "fte"], f"{sh}!P{fr}")
            self.check("Plan FY27", f"{cty} {d} payroll cost", pm.loc[(cty, d), "cost"].sum(), f"{sh}!Q{cr}")
            self.check("Plan FY27", f"{cty} {d} hires", pm.loc[(cty, d), "hires"].sum(), f"{sh}!Q{hr}")
            if (row - 7) // 5 % 2 == 0:
                for rr in (fr, lr, hr, cr, kr):
                    for a in ["A", "B", "C", "D"] + months + ["Q"]:
                        ws[f"{a}{rr}"].fill = BAND_FILL
            row += 5
        row += 1
        for cty in C.ENTITIES:
            rows = dict(zip(("Total FTE", "Leavers", "Hires", "Payroll cost", "Hiring cost"), range(row, row + 5), strict=True))
            for (label, rr), j in zip(rows.items(), range(5), strict=True):
                put(ws, f"A{rr}", cty, bold=True)
                put(ws, f"C{rr}", label, bold=True)
                for a in (["D"] + months if j == 0 else months):
                    put(ws, f"{a}{rr}", "=" + "+".join(f"{a}{b[j]}" for b in blocks[cty]),
                        fmt=FTE if j < 3 else EURK, bold=j == 0, fill=BAND_FILL)
                put(ws, f"Q{rr}", f"=AVERAGE(E{rr}:P{rr})" if j == 0 else f"=SUM(E{rr}:P{rr})",
                    fmt=FTE if j < 3 else EUR, bold=True, fill=BAND_FILL)
            tr = row + 5
            put(ws, f"A{tr}", cty, bold=True)
            put(ws, f"C{tr}", "Target, June 2027", bold=True)
            put(ws, f"P{tr}", "=" + "+".join(f"S{b[0]}" for b in blocks[cty]), fmt=FTE, bold=True, fill=BAND_FILL)
            self.pl_tot[cty] = {"fte_avg": f"'Plan FY27'!Q{rows['Total FTE']}",
                                "closing": f"'Plan FY27'!P{rows['Total FTE']}",
                                "payroll": f"'Plan FY27'!Q{rows['Payroll cost']}",
                                "hiring": f"'Plan FY27'!Q{rows['Hiring cost']}",
                                "hires": f"'Plan FY27'!Q{rows['Hires']}", "target": f"'Plan FY27'!P{tr}"}
            row += 7
        ws.freeze_panes = "E7"

    def outlook_summary(self, ws):
        k = int(self.o["ytd"]["month"].max()) if len(self.o["ytd"]) else 0
        title(ws, "FY2027: outlook against budget, and what the headcount plan adds",
              "Budget: the base case approved in June 2026. Outlook: the closed months' actuals, then the re-forecast. "
              "Volume at budget cost per FTE, then the change in cost per FTE at outlook FTE.")
        widths(ws, {"A": 3, "B": 10, **{col(k2): 14 for k2 in range(3, 18)}})
        kk = self.refs["ytd_k"]
        put(ws, "B3", "Months closed", bold=True)
        put(ws, "D3", f"={kk}", color=GREEN, bold=True)
        heads = ["Entity", "Budget average FTE", "Budget payroll", "Budget closing FTE", "Budget hiring cost",
                 "Budget, closed months", "Actual, closed months", "Variance so far", "Outlook average FTE",
                 "Outlook payroll", "Outlook closing FTE", "Outlook hiring cost", "Variance", "Volume", "Rate"]
        header(ws, 5, heads, start=2, height=44)
        s = self.o["outlook_summary"].set_index("country")
        base = C.SCENARIOS[0][0]
        row = 6
        for cty in C.ENTITIES:
            b, o = self.fc_tot[(base, cty)], self.ol_tot[cty]
            put(ws, f"B{row}", cty, color=BLUE)
            put(ws, f"C{row}", f"={b['fte_avg']}", color=GREEN, fmt=FTE)
            put(ws, f"D{row}", f"={b['payroll']}", color=GREEN, fmt=EUR)
            put(ws, f"E{row}", f"={b['closing']}", color=GREEN, fmt=FTE)
            put(ws, f"F{row}", f"={b['hiring']}", color=GREEN, fmt=EUR)
            put(ws, f"G{row}", (f"=SUMPRODUCT('{b['sheet']}'!$E${b['pay_row']}:$P${b['pay_row']}"
                                f"*('{b['sheet']}'!$E$5:$P$5<={kk}))"), fmt=EUR)
            put(ws, f"H{row}", (f"=SUMPRODUCT('Outlook FY27'!$E${o['pay_row']}:$P${o['pay_row']}"
                                f"*('Outlook FY27'!$E$5:$P$5<={kk}))"), fmt=EUR)
            put(ws, f"I{row}", f"=H{row}-G{row}", fmt=EUR)
            put(ws, f"J{row}", f"={o['fte_avg']}", color=GREEN, fmt=FTE)
            put(ws, f"K{row}", f"={o['payroll']}", color=GREEN, fmt=EUR)
            put(ws, f"L{row}", f"={o['closing']}", color=GREEN, fmt=FTE)
            put(ws, f"M{row}", f"={o['hiring']}", color=GREEN, fmt=EUR)
            put(ws, f"N{row}", f"=K{row}-D{row}", fmt=EUR, bold=True)
            put(ws, f"O{row}", f"=(J{row}-C{row})*(D{row}/C{row})", fmt=EUR)
            put(ws, f"P{row}", f"=(K{row}/J{row}-D{row}/C{row})*J{row}", fmt=EUR)
            v = s.loc[cty]
            for letter, key in (("C", "budget_fte"), ("D", "budget_payroll"), ("E", "budget_closing"),
                                ("F", "budget_hiring_cost"), ("G", "ytd_budget"), ("H", "ytd_actual"),
                                ("J", "outlook_fte"), ("K", "outlook_payroll"), ("L", "outlook_closing"),
                                ("M", "outlook_hiring_cost"), ("N", "variance"), ("O", "volume"), ("P", "rate")):
                self.check("Outlook vs budget", f"{cty} {key}", v[key], f"'Outlook vs budget'!{letter}{row}")
            row += 1
        put(ws, f"B{row}", "All", bold=True)
        for k2 in range(3, 17):
            a = col(k2)
            put(ws, f"{a}{row}", f"=SUM({a}6:{a}{row - 1})", fmt=FTE if a in "CEJL" else EUR, bold=True,
                fill=BAND_FILL)
        self.check("Outlook vs budget", "All entities: variance", s["variance"].sum(), f"'Outlook vs budget'!N{row}")
        put(ws, f"B{row + 1}", f'=IF(ABS(O{row}+P{row}-N{row})<0.01,"Volume + rate = variance","Does not add up")',
            color=MUTED, italic=True)

        row += 4
        put(ws, f"B{row - 1}", "The headcount plan", bold=True, size=11)
        header(ws, row, ["Entity", "Target, June 2027", "Plan closing FTE", "Outlook closing FTE", "Plan average FTE",
                         "Plan hires (FY)", "Plan hiring cost", "Plan payroll", "Plan against outlook"],
               start=2, height=44)
        row += 1
        top = row
        for cty in C.ENTITIES:
            p_, o = self.pl_tot[cty], self.ol_tot[cty]
            put(ws, f"B{row}", cty, color=BLUE)
            put(ws, f"C{row}", f"={p_['target']}", color=GREEN, fmt=FTE)
            put(ws, f"D{row}", f"={p_['closing']}", color=GREEN, fmt=FTE)
            put(ws, f"E{row}", f"={o['closing']}", color=GREEN, fmt=FTE)
            put(ws, f"F{row}", f"={p_['fte_avg']}", color=GREEN, fmt=FTE)
            put(ws, f"G{row}", f"={p_['hires']}", color=GREEN, fmt=FTE)
            put(ws, f"H{row}", f"={p_['hiring']}", color=GREEN, fmt=EUR)
            put(ws, f"I{row}", f"={p_['payroll']}", color=GREEN, fmt=EUR)
            put(ws, f"J{row}", f"=I{row}-'Outlook vs budget'!K{6 + list(C.ENTITIES).index(cty)}", fmt=EUR, bold=True)
            v = s.loc[cty]
            for letter, key in (("C", "plan_target"), ("D", "plan_closing"), ("F", "plan_fte"), ("G", "plan_hires"),
                                ("H", "plan_hiring_cost"), ("I", "plan_payroll"), ("J", "plan_vs_outlook")):
                self.check("Outlook vs budget", f"{cty} {key}", v[key], f"'Outlook vs budget'!{letter}{row}")
            row += 1
        put(ws, f"B{row}", "All", bold=True)
        for a in "CDEFGHIJ":
            put(ws, f"{a}{row}", f"=SUM({a}{top}:{a}{row - 1})", fmt=FTE if a in "CDEFG" else EUR, bold=True,
                fill=BAND_FILL)
        self.check("Outlook vs budget", "All entities: plan against outlook", s["plan_vs_outlook"].sum(),
                   f"'Outlook vs budget'!J{row}")
        put(ws, f"B{row + 2}", f"Closed months: {k}. Plan hires start in month {k + C.TIME_TO_HIRE + 1} "
                               "(after the time to hire) and are fractional FTE, like every count in the model.",
            color=MUTED, italic=True)

    def scenarios(self, ws):
        title(ws, "FY2027 scenarios against FY2026 actuals",
              "People cost = payroll + pay-equity remediation. Hiring cost is shown apart. "
              "Bridge: volume at FY2026 cost per FTE, then the change in cost per FTE at FY2027 FTE.")
        widths(ws, {"A": 20, "B": 8, **{col(k): 14 for k in range(3, 16)}})
        heads = ["Scenario", "Entity", "FY2026 average FTE", "FY2026 cost", "FY2027 average FTE", "FY2027 closing FTE",
                 "FY2027 payroll", "Remediation", "FY2027 people cost", "Change vs FY2026", "Bridge: volume",
                 "Bridge: rate", "Hires", "Hiring cost", "Key"]
        header(ws, 4, heads, height=32)
        summ = self.o["summary"].set_index(["scenario", "country"])
        row = 5
        self.scen_rows = {}
        for s in C.SCENARIOS:
            name = s[0]
            for cty in C.ENTITIES:
                t = self.fc_tot[(name, cty)]
                at = self.act_total[cty]
                put(ws, f"A{row}", name, color=BLUE)
                put(ws, f"B{row}", cty, color=BLUE)
                put(ws, f"C{row}", f"='Actuals FY26'!O{at}", color=GREEN, fmt=FTE)
                put(ws, f"D{row}", f"='Actuals FY26'!AC{at}", color=GREEN, fmt=EUR)
                put(ws, f"E{row}", f"={t['fte_avg']}", color=GREEN, fmt=FTE)
                put(ws, f"F{row}", f"={t['closing']}", color=GREEN, fmt=FTE)
                put(ws, f"G{row}", f"={t['payroll']}", color=GREEN, fmt=EUR)
                put(ws, f"H{row}", f"={t['remediation']}", color=GREEN, fmt=EUR)
                put(ws, f"I{row}", f"=G{row}+H{row}", fmt=EUR, bold=True)
                put(ws, f"J{row}", f"=I{row}/D{row}-1", fmt=PCT1)
                put(ws, f"K{row}", f"=(E{row}-C{row})*(D{row}/C{row})", fmt=EUR)
                put(ws, f"L{row}", f"=(G{row}/E{row}-D{row}/C{row})*E{row}", fmt=EUR)
                put(ws, f"M{row}", f"={t['hires']}", color=GREEN, fmt=FTE)
                put(ws, f"N{row}", f"={t['hiring']}", color=GREEN, fmt=EUR)
                put(ws, f"O{row}", f'=A{row}&"|"&B{row}')
                sm = summ.loc[(name, cty)]
                for letter, key in (("C", "fy26_fte"), ("D", "fy26_cost"), ("E", "fy27_fte"), ("F", "closing_fte"),
                                    ("G", "fy27_payroll"), ("H", "fy27_remediation"), ("I", "fy27_cost"),
                                    ("K", "bridge_volume"), ("L", "bridge_rate"), ("M", "fy27_hires"),
                                    ("N", "fy27_hiring_cost")):
                    self.check("Scenarios", f"{name} {cty} {key}", sm[key], f"Scenarios!{letter}{row}")
                self.scen_rows[(name, cty)] = row
                row += 1
        self.scen_range = (5, row - 1)
        row += 1
        put(ws, f"A{row}", "Check: FY2026 cost + volume + rate + remediation = FY2027 people cost.", color=MUTED, italic=True)
        first, last = self.scen_range
        put(ws, f"A{row + 1}", (f'=IF(SUMPRODUCT(ABS(D{first}:D{last}+K{first}:K{last}+L{first}:L{last}'
                                f'+H{first}:H{last}-I{first}:I{last}))<0.1,"Every bridge adds up","A bridge does not add up")'))

    def dashboard(self, ws):
        title(ws, "Workforce cost: dashboard",
              "Pick a scenario in Settings (the yellow cell under Scenarios); every figure below follows it.")
        widths(ws, {"A": 3, "B": 34, "C": 16, "D": 16, "E": 16, "F": 3, **{col(k): 12 for k in range(7, 16)}})
        put(ws, "B4", "Scenario", bold=True)
        put(ws, "C4", f"={self.refs['selected']}", color=GREEN, bold=True, size=12)
        header(ws, 6, ["", "Measure", *C.ENTITIES, "All"], start=1, height=20)
        tot = col(3 + len(C.ENTITIES))                       # the total column, after one column per entity
        span = f"C{{r}}:{col(2 + len(C.ENTITIES))}{{r}}"
        first, last = self.scen_range
        key = lambda c: f'"|"&"{c}"'
        lookup = lambda colname, c: (f"=INDEX(Scenarios!${colname}${first}:${colname}${last},"
                                     f"MATCH($C$4&{key(c)},Scenarios!$O${first}:$O${last},0))")
        rows = [("FY2026 actual cost", "D", EUR), ("FY2027 people cost", "I", EUR), ("Change vs FY2026", "J", PCT1),
                ("FY2027 average FTE", "E", FTE), ("FY2027 closing FTE", "F", FTE), ("Pay-equity remediation", "H", EUR),
                ("Hires", "M", FTE), ("Hiring cost", "N", EUR)]
        r = 7
        shown = self.o["summary"].query("scenario == @C.SCENARIOS[0][0]").sum(numeric_only=True)
        both = {"D": shown["fy26_cost"], "I": shown["fy27_cost"], "E": shown["fy27_fte"],
                "F": shown["closing_fte"], "H": shown["fy27_remediation"], "M": shown["fy27_hires"],
                "N": shown["fy27_hiring_cost"]}
        for label, colname, fmt in rows:
            put(ws, f"B{r}", label, bold=label.startswith("FY2027 people"))
            for j, c in enumerate(C.ENTITIES):
                put(ws, f"{col(3 + j)}{r}", lookup(colname, c), color=GREEN, fmt=fmt)
            if colname == "J":
                put(ws, f"{tot}{r}", f"={tot}{r - 1}/{tot}{r - 2}-1", fmt=fmt)
                value = shown["fy27_cost"] / shown["fy26_cost"] - 1
            else:
                put(ws, f"{tot}{r}", f"=SUM({span.format(r=r)})", fmt=fmt, bold=True)
                value = both[colname]
            self.check("Dashboard", f"{label}, all entities ({C.SCENARIOS[0][0]} selected)", value,
                       f"Dashboard!{tot}{r}")
            r += 1
        r += 1
        put(ws, f"B{r}", "FY2026 against budget", bold=True, size=11)
        r += 1
        header(ws, r, ["", "", *C.ENTITIES, "All"], start=1, height=18)
        r += 1
        for label, letter in (("Budget", "E"), ("Actual", "F"), ("Volume", "I"), ("Mix", "J"), ("Rate", "K"),
                              ("Variance", "L")):
            put(ws, f"B{r}", label, bold=label == "Variance")
            for j, c in enumerate(C.ENTITIES):
                put(ws, f"{col(3 + j)}{r}", f"='Variance FY26'!{letter}{self.var_rows[c]}", color=GREEN, fmt=EUR)
            put(ws, f"{tot}{r}", f"=SUM({span.format(r=r)})", fmt=EUR, bold=label == "Variance")
            key = {"Budget": "budget_cost", "Actual": "actual_cost"}.get(label, label.lower())
            self.check("Dashboard", f"FY2026 {label.lower()}, all entities", self.o["variance_entity"][key].sum(),
                       f"Dashboard!{tot}{r}")
            r += 1

        # chart data: total FTE, FY2026 actual then FY2027 per scenario
        r += 2
        put(ws, f"B{r}", "Chart data: total FTE, all entities", bold=True)
        r += 1
        heads = ["Month", "FY2026 actual"] + [s[0] for s in C.SCENARIOS]
        for j, h in enumerate(heads):
            put(ws, f"{col(2 + j)}{r}", h, bold=True)
        hdr = r
        r += 1
        for m in range(1, 25):
            put(ws, f"B{r}", f"=EOMONTH({self.refs['fy26_start']},{m - 1})", fmt=MONTH)
            if m <= 12:
                a = col(2 + m)
                put(ws, f"C{r}", "=" + "+".join(f"'Actuals FY26'!{a}{self.act_total[c]}" for c in C.ENTITIES), fmt=FTE)
            for j, s in enumerate(C.SCENARIOS):
                tots = [self.fc_tot[(s[0], c)] for c in C.ENTITIES]
                a = col(m - 8) if m > 12 else None     # FY2027 month m-12 sits in column E + (m-13)
                if m == 12:
                    put(ws, f"{col(4 + j)}{r}", f"=C{r}", fmt=FTE)
                elif m > 12:
                    put(ws, f"{col(4 + j)}{r}",
                        "=" + "+".join(f"'{x['sheet']}'!{a}{x['fte_row']}" for x in tots), fmt=FTE)
                    if m == 24:
                        f, _ = self.o["forecasts"][s[0]]
                        self.check("Dashboard", f"Chart: {s[0]} FTE in June 2027",
                                   f.loc[f["month"] == C.MONTHS, "fte"].sum(), f"Dashboard!{col(4 + j)}{r}")
            r += 1
        line = LineChart()
        line.title = "Total FTE: FY2026 actual and FY2027 scenarios"
        line.y_axis.title = "FTE"
        line.y_axis.majorGridlines = None
        line.height, line.width = 8, 17
        line.add_data(Reference(ws, min_col=3, max_col=3 + len(C.SCENARIOS), min_row=hdr, max_row=r - 1),
                      titles_from_data=True)
        line.set_categories(Reference(ws, min_col=2, min_row=hdr + 1, max_row=r - 1))
        colours = ["1B2430", "2A78D6", "EB6834", "1BAF7A", "EDA100", "7E57C2"]   # actual, then one per scenario
        for s_, c_ in zip(line.series, colours, strict=True):
            s_.graphicalProperties.line.solidFill = c_
            s_.graphicalProperties.line.width = 22000
            s_.smooth = False
        ws.add_chart(line, "G4")

        bar = BarChart()
        bar.type = "col"
        bar.title = "FY2027 people cost by scenario"
        bar.y_axis.majorGridlines = None
        bar.height, bar.width = 8, 17
        # compact table for the bar chart
        r += 1
        put(ws, f"B{r}", "Chart data: FY2027 people cost", bold=True)
        r += 1
        put(ws, f"B{r}", "Scenario", bold=True)
        for j, c in enumerate(C.ENTITIES):
            put(ws, f"{col(3 + j)}{r}", c, bold=True)
        bh = r
        for s in C.SCENARIOS:
            r += 1
            put(ws, f"B{r}", s[0])
            for j, c in enumerate(C.ENTITIES):
                put(ws, f"{col(3 + j)}{r}", f"=Scenarios!I{self.scen_rows[(s[0], c)]}", color=GREEN, fmt=EUR)
        bar.add_data(Reference(ws, min_col=3, max_col=2 + len(C.ENTITIES), min_row=bh, max_row=r),
                     titles_from_data=True)
        bar.set_categories(Reference(ws, min_col=2, min_row=bh + 1, max_row=r))
        for s_, c_ in zip(bar.series, ["2A78D6", "EB6834", "1BAF7A", "EDA100"], strict=True):
            s_.graphicalProperties.solidFill = c_
        ws.add_chart(bar, "G22")

    def backtest_sheet(self, ws):
        """The forecast run at each FY2026 month-end against what followed: actual, naive and budget live from the
        Actuals and Budget sheets; the rules' forecast and the interval from the pipeline's simulation (blue)."""
        b = backtest.backtest(self.r)
        iv = backtest.fy2027_interval(self.r)
        # Simulated values are rounded to the thousand euro: numpy's random draws can differ in the last bits between
        # processors, and the workbook has to be byte-identical wherever it is built.
        k1 = lambda v: float(round(float(v), -3))
        o = b["origins"].set_index("origin")
        title(ws, "How far the forecast can be trusted: FY2026 run month by month",
              "At each month end the forecast's rules ran with only what was known that day. Actual, last month "
              "carried forward and budget are live from Actuals FY26 and Budget FY26; the rules' forecast and the 90% "
              "intervals come from src/backtest.py (blue).")
        heads = ["Origin month", "Month end", "Months ahead", "Actual, remaining months", "Forecast rules",
                 "Last month carried forward", "Budget", "Error: rules", "Error: last month", "Error: budget",
                 "90% low, leavers only", "90% high, leavers only", "Inside?", "90% low, with hiring pace",
                 "90% high, with hiring pace", "Inside?"]
        header(ws, 4, heads, height=44)
        widths(ws, {col(i): w for i, w in enumerate([8, 10, 8, 15, 15, 15, 15, 10, 10, 10, 15, 15, 8, 15, 15, 8],
                                                     start=1)})
        totals = [self.act_total[c] for c in C.ENTITIES]
        bud_first, bud_last = min(self.bud_rows.values()), max(self.bud_rows.values())
        first = 5
        for i, k in enumerate(o.index):
            r_ = first + i
            x = o.loc[k]
            put(ws, f"A{r_}", int(k), color=BLUE)
            put(ws, f"B{r_}", f"=EOMONTH({self.refs['fy26_start']},A{r_}-1)", fmt=MONTH)
            put(ws, f"C{r_}", f"={C.MONTHS}-A{r_}", fmt=COUNT)
            ac0, ac1 = col(17 + int(k)), col(28)               # Actuals FY26 cost: month 1 is column Q
            put(ws, f"D{r_}", "=" + "+".join(f"SUM('Actuals FY26'!{ac0}{t}:{ac1}{t})" for t in totals), fmt=EUR)
            put(ws, f"E{r_}", float(x["model"]), color=BLUE, fmt=EUR)
            last = col(16 + int(k))
            put(ws, f"F{r_}", "=(" + "+".join(f"'Actuals FY26'!{last}{t}" for t in totals) + f")*C{r_}", fmt=EUR)
            put(ws, f"G{r_}", f"=SUM('Budget FY26'!{col(20 + int(k))}{bud_first}:AE{bud_last})", fmt=EUR)
            for j, src in zip("HIJ", "EFG", strict=True):
                put(ws, f"{j}{r_}", f"={src}{r_}/D{r_}-1", fmt=PCT1)
            put(ws, f"K{r_}", k1(x["low"]), color=BLUE, fmt=EUR)
            put(ws, f"L{r_}", k1(x["high"]), color=BLUE, fmt=EUR)
            put(ws, f"M{r_}", f'=IF(AND(D{r_}>=K{r_},D{r_}<=L{r_}),"Yes","No")')
            put(ws, f"N{r_}", k1(x["pace_low"]), color=BLUE, fmt=EUR)
            put(ws, f"O{r_}", k1(x["pace_high"]), color=BLUE, fmt=EUR)
            put(ws, f"P{r_}", f'=IF(AND(D{r_}>=N{r_},D{r_}<=O{r_}),"Yes","No")')
            self.check("Backtest", f"origin {k}: actual", x["actual"], f"Backtest!D{r_}")
            self.check("Backtest", f"origin {k}: last month carried forward", x["naive"], f"Backtest!F{r_}")
            self.check("Backtest", f"origin {k}: budget", x["budget"], f"Backtest!G{r_}")
            self.check("Backtest", f"origin {k}: error, rules", x["err_model"], f"Backtest!H{r_}")
            self.check("Backtest", f"origin {k}: inside, with hiring pace", "Yes" if x["inside_pace"] else "No",
                       f"Backtest!P{r_}")
        last_row = first + len(o) - 1
        r_ = last_row + 2
        put(ws, f"B{r_}", "Mean absolute error", bold=True)
        for j in "HIJ":
            put(ws, f"{j}{r_}", f"=SUMPRODUCT(ABS({j}{first}:{j}{last_row}))/COUNT({j}{first}:{j}{last_row})",
                fmt=PCT1, bold=True)
        put(ws, f"B{r_ + 1}", "Runs inside the interval", bold=True)
        put(ws, f"M{r_ + 1}", f'=COUNTIF(M{first}:M{last_row},"Yes")&" of "&COUNTA(M{first}:M{last_row})', bold=True)
        put(ws, f"P{r_ + 1}", f'=COUNTIF(P{first}:P{last_row},"Yes")&" of "&COUNTA(P{first}:P{last_row})', bold=True)
        self.check("Backtest", "mean absolute error, rules", float(o["err_model"].abs().mean()), f"Backtest!H{r_}")
        self.check("Backtest", "runs inside, with hiring pace",
                   f"{int(o['inside_pace'].sum())} of {len(o)}", f"Backtest!P{r_ + 1}")
        r_ += 3
        put(ws, f"B{r_}", "FY2027, base case", bold=True, size=11)
        rows = [("Central forecast", iv["central"]), ("90% range, leavers only: low", iv["low"]),
                ("90% range, leavers only: high", iv["high"]), ("90% range, with hiring pace: low", iv["pace_low"]),
                ("90% range, with hiring pace: high", iv["pace_high"])]
        for i, (label, v) in enumerate(rows, start=r_ + 1):
            put(ws, f"B{i}", label)
            put(ws, f"D{i}", k1(v), color=BLUE, fmt=EUR)
        put(ws, f"B{r_ + 7}", "Error: forecast against actual, as a share of actual. The rules: attrition from the "
                              "leavers so far, 90% of leavers replaced after the time to hire, budget growth. The "
                              "ranges are a floor on the uncertainty: the hiring-pace interval still missed the "
                              "longest runs.", color=MUTED, italic=True)
        ws.freeze_panes = "D5"

    def reconciliation(self, ws):
        title(ws, "Reconciliation: workbook formulas against the Python pipeline",
              "Column D was written by src/build_workbook.py from the pandas results; column E is the live formula.")
        widths(ws, {"A": 16, "B": 58, "C": 3, "D": 18, "E": 18, "F": 14, "G": 8})
        header(ws, 6, ["Area", "Item", "", "Python value", "Workbook value", "Difference", "Match"])
        first, last = 7, 6 + len(self.checks)
        put(ws, "B3", (f'=IF(COUNTIF(G{first}:G{last},"No")=0,"All "&COUNTA(B{first}:B{last})&" checks match",'
                       f'COUNTIF(G{first}:G{last},"No")&" of "&COUNTA(B{first}:B{last})&" checks do not match")'),
            bold=True, size=12)
        for r, (area, item, value, ref) in enumerate(self.checks, start=first):
            put(ws, f"A{r}", area)
            put(ws, f"B{r}", item)
            fmt = "0.000000" if isinstance(value, float) else None
            put(ws, f"D{r}", value, color=BLUE, fmt=fmt)
            put(ws, f"E{r}", f"={ref}", color=GREEN, fmt=fmt)
            put(ws, f"F{r}", f'=IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),E{r}-D{r},"")', fmt="0.0E+00")
            put(ws, f"G{r}", (f'=IF(AND(D{r}="",E{r}=""),"Yes",IF(AND(ISNUMBER(D{r}),ISNUMBER(E{r})),'
                              f'IF(ABS(E{r}-D{r})<=1E-9*MAX(1,ABS(D{r})),"Yes","No"),IF(D{r}=E{r},"Yes","No")))'))
        for text, colour in (("Yes", "D5ECDC"), ("No", "F5C6C2")):
            ws.conditional_formatting.add(f"G{first}:G{last}", CellIsRule(operator="equal", formula=[f'"{text}"'],
                                                                         fill=PatternFill("solid", fgColor=colour)))
        ws.freeze_panes = "A7"
        self.recon_result = "Reconciliation!B3"

    def cover(self, ws, names):
        widths(ws, {"A": 3, "B": 24, "C": 100})
        put(ws, "B2", "Workforce Cost Model", bold=True, size=18)
        put(ws, "B3", "Italy, Poland, Germany and Spain: FY2026 budget against actual, FY2027 people cost under "
                      f"{len(C.SCENARIOS)} scenarios, the outlook after the closed months and a headcount plan",
            color=MUTED, size=12)
        put(ws, "B5", "What it does", bold=True, size=11)
        lines = [
            "Prices every employee at fully loaded cost: base pay, target bonus, Italian INPS and TFR, Polish ZUS with the 2026 cap, German social insurance and Spanish Seguridad Social with their ceilings.",
            "Rebuilds FY2026 month-end FTE and cost from hire and exit dates, and splits the budget variance into volume, mix and rate.",
            "Forecasts FY2027 month by month from FY2026 attrition, backfills, planned growth and the January pay review.",
            f"Compares {len(C.SCENARIOS)} scenarios, including a hiring freeze, closing pay gaps before the first pay-transparency report, and collective renewals with a stronger zloty.",
            "Rolls the year forward from the closed months (synthetic actuals): re-forecast, variance against budget, and the monthly hires it takes to land on the June 2027 headcount target.",
        ]
        for i, text in enumerate(lines, start=6):
            put(ws, f"C{i}", text)
        put(ws, "B12", "How to read it", bold=True, size=11)
        for i, (label, meaning, colour, fill) in enumerate([
            ("Blue text", "an input", BLUE, None), ("Black text", "a formula", INK, None),
            ("Green text", "a link to another sheet", GREEN, None),
            ("Yellow fill", "a key assumption, including the scenario shown", INK, YELLOW)], start=13):
            put(ws, f"B{i}", label, color=colour, fill=fill)
            put(ws, f"C{i}", meaning)
        put(ws, "B18", "Sheets", bold=True, size=11)
        purpose = {
            "Dashboard": "Headline figures and charts for the scenario selected in Settings.",
            "Scenarios": "Every scenario side by side, with the bridge from FY2026.",
            "Variance FY26": "Budget against actual by department: volume, mix and rate.",
            "Actuals FY26": "Month-end FTE and cost counted from the Roster.",
            "Budget FY26": "The plan: opening FTE, cost per FTE and planned growth.",
            "Drivers FY27": "Starting FTE, cost per FTE and attrition taken from FY2026.",
            "Roster": "One row per employee: inputs in blue, loaded cost in black.",
            "Settings": "Rates, caps, growth, pay review, cost per hire and the scenario table.",
            "Reconciliation": "Each figure checked against the Python pipeline.",
            "Outlook vs budget": "FY2027 outlook against the approved budget, and what the headcount plan adds.",
            "Actuals FY27": "The closed months of FY2027 (synthetic), as a payroll extract would give them.",
            "Outlook FY27": "Closed months, then the re-forecast from the run-rate.",
            "Plan FY27": "The hires a month it takes to land on the June 2027 headcount target.",
            "Backtest": "The forecast run at each FY2026 month end against what followed, and the FY2027 range.",
        }
        for s in C.SCENARIOS:
            purpose[self.sheet_of[s[0]]] = f"FY2027 month by month under the '{s[0]}' scenario."
        for i, n in enumerate(names[1:], start=19):
            cell = put(ws, f"B{i}", n, color="1F5FA8")
            cell.hyperlink = Hyperlink(ref=cell.coordinate, location=f"'{n}'!A1")
            put(ws, f"C{i}", purpose[n])
        r = 19 + len(names)
        put(ws, f"B{r}", "Check", bold=True, size=11)
        put(ws, f"C{r}", f"={self.recon_result}", color=GREEN, bold=True)
        put(ws, f"B{r + 2}", "Data", bold=True, size=11)
        put(ws, f"C{r + 2}", "Synthetic: the four entities of the organisation analysed in hr-people-analytics. "
                             "Budget, growth, pay review, renewals, cost per hire, FY2027 actuals and the plan are invented.", wrap=True)
        ws.row_dimensions[r + 2].height = 28
        put(ws, f"B{r + 3}", "Limits", bold=True, size=11)
        put(ws, f"C{r + 3}", "Month-end population; salaries as at 30 June 2026 for all months; one cap and one exchange "
                             "rate for the whole year. Not payroll or tax advice: see docs/verification.md.", wrap=True)
        ws.row_dimensions[r + 3].height = 28
        put(ws, f"B{r + 5}", "Domenico Perroni", color=MUTED)
        cell = put(ws, f"C{r + 5}", REPO, color="1F5FA8")
        cell.hyperlink = REPO


def build(out: dict | None = None, path: Path = OUTPUT) -> Model:
    out = model.run() if out is None else out
    m = Model(out)
    m.build(path)
    return m


def main() -> None:
    m = build()
    print(f"workbook: {len(m.checks)} reconciliation checks -> {OUTPUT.relative_to(OUTPUT.parents[1])}")


if __name__ == "__main__":
    main()
