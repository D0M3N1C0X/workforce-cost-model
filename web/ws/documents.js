// Section 7: the note for finance, the workbook, the file for accounting, the printed page.
import { writeXlsx } from "../design/xlsx.js";
import { writeDocx, toHtml } from "../docx.js";
import { rulesFor, monthOf } from "../plan.js";
import { sentence } from "./budget.js";
import { compare, sentence as actualsSay } from "./actuals.js";
import { costOf } from "./people.js";

let open = false;
const r2 = (x) => Math.round(x * 100) / 100;

function rates(A) {
  return A.countries().map((c) => {
    const R = rulesFor(A.CFG.rules, monthOf(A.S.settings.start, 12)[0], A.year().overrides), own = A.CFG.own_rates[c];
    return [A.country(c), own ? own.map((k) => `${A.t(`r_${k}`)} ${A.pct(R[k], 2)}`).join(", ") : `${A.t("rFlat")} ${A.pct(A.S.settings.flat[c] ?? 0)}`];
  });
}
const raiseFor = (A, r) => [r.country && A.country(r.country), r.department, r.level].filter(Boolean).join(", ") || A.t("all");
const raiseHow = (A, r) => (r.kind === "pct" ? A.pct(r.value) : `${A.E(r.value)}`);
const live = (A, x, hire) => x.on && x.month > A.S.settings.snapshot && !(hire && A.plan().freeze && x.month >= A.plan().freeze);

const leaversBy = (A) => {
  const { rate, rates } = A.plan().turnover, by = Object.entries(rates).map(([d, v]) => `${d} ${A.pct(v)}`);
  return [...(A.departments().every((d) => d in rates) ? [] : [A.pct(rate)]), ...by].join(", ");
};

export function note(A) {
  const { t, S } = A, x = A.calc(), sc = A.plan(), s = S.settings, T = sc.turnover, out = [];
  out.push({ h1: `${t("nTitle", { y: A.yearName() })}${S.company ? `: ${S.company}` : ""}` }, { small: t("nDraft", { d: A.date(new Date().toISOString().slice(0, 10)), s: sc.name }) });
  out.push({ h2: t("nAnswer") }, { p: sentence(A, x) });
  if (S.cap) out.push({ p: t("nCap", { x: A.E(S.cap), l: t(x.year > S.cap ? "capOver" : "capLeft", { x: A.E(Math.abs(S.cap - x.year)) }) }) });
  out.push({ h2: t("nMoves") }, { table: [["", t("cost")], [t("b_start"), A.E(x.today)], ...x.steps.slice(1).map(([k, v]) => [t(`b_${k}`), A.signed(v, A.E)]), [`**${t("b_end")}**`, `**${A.E(x.year)}**`]] });
  const hires = sc.hires.filter((h) => live(A, h, true)), raises = sc.raises.filter((r) => live(A, r));
  if (hires.length) out.push({ h2: t("nHires") }, { table: [[t("role"), t("country"), t("department"), t("people"), t("from"), t("inYear"), t("fullYear")],
    ...hires.map((h) => { const o = A.oneHire(h); return [h.role || "–", A.country(h.country), h.department, A.n(h.count), A.month(h.month), A.E(A.total(A.runWith({ ...sc, hires: [h] }, ["hires"], []))), A.E((o.gross + o.on) * h.count)]; })] });
  if (raises.length) out.push({ h2: t("nRaises") }, { table: [[t("rWho"), t("rHow"), t("from")], ...raises.map((r) => [raiseFor(A, r), raiseHow(A, r), A.month(r.month)])] });
  if (S.scenarios.length > 1) out.push({ h2: t("nScen") }, { table: [[t("scenario"), t("kpYear"), t("kpHeads"), t("kpNext")], ...S.scenarios.map((k) => { const y = A.calc(k); return [k.name, A.E(y.year), A.n(y.heads), A.signed(y.next - y.year, A.E)]; })] });
  if (A.approved()) { const c = compare(A); if (c.closed) out.push({ h2: t("nActuals") }, { p: actualsSay(A, c) }); }
  out.push({ h2: t("nMonths") }, { table: [[t("month"), t("cost"), t("people")], ...x.months.map((v, m) => [A.month(m + 1, "long"), A.E(v), A.n(x.headsBy[m])])] });
  out.push({ h2: t("nAssume") }, { li: t("nPeople", { f: S.file.name, n: A.n(A.staff.people.length) }) });
  if (S.exclude.length) out.push({ li: t("nExcluded", { n: A.n(S.exclude.length) }) });
  out.push({ li: t("nLeavers", { r: leaversBy(A), p: A.pct(T.replace, 0), n: T.lag }) });
  if (sc.freeze) out.push({ li: t("nFreezeOn", { m: A.month(sc.freeze, "long") }) });
  for (const [c, r] of rates(A)) out.push({ li: t("nRates", { c, r }) });
  if (A.countries().includes("PL")) out.push({ li: t("nFx", { x: A.n(s.eurPln, 4) }) });
  if (A.countries().some((c) => c === "IT" || c === "ES")) out.push({ li: t("rProvisional") });
  out.push({ h2: t("nLimits") }, { li: t("nLimit1") }, { li: t("nLimit2") });
  return out;
}

export function workbook(A) {
  const { t, S } = A, x = A.calc(), sc = A.plan(), months = Array.from({ length: 12 }, (_, k) => A.month(k + 1)), sum = (v) => v.reduce((a, b) => a + b, 0);
  const sheets = [
    { name: t("x_summary"), widths: [46, 18], rows: [[t("nTitle", { y: A.yearName() }), "€"], [t("b_start"), r2(x.today)], ...x.steps.slice(1).map(([k, v]) => [t(`b_${k}`), r2(v)]), [t("b_end"), r2(x.year)], [t("kpRecruit"), r2(x.recruiting)], [t("kpNext"), r2(x.next - x.year)], [t("kpHeads"), r2(x.heads)], [t("kpFte"), r2(x.fte)]] },
    { name: t("x_months"), widths: [14, 24, ...Array(13).fill(14)], rows: [[t("country"), t("department"), ...months, t("total")], ...x.res.cells.map((c) => [A.country(c.country), c.department, ...c.months.map((m) => r2(m.cost)), r2(sum(c.months.map((m) => m.cost)))]), [t("total"), "", ...x.months.map(r2), r2(x.year)]] },
    { name: t("x_people"), widths: [16, 12, 24, 24, 10, 8, 14, 12, 12, 14, 14, 16], rows: [[t("f_employee_id"), t("country"), t("department"), t("role"), t("f_level"), t("fte"), t("salary"), t("bonus"), t("f_other_costs"), t("f_hire_date"), t("f_contract_end"), t("peYear")],
      ...A.staff.people.map((p) => [p.id, A.country(p.country), p.department, p.role, p.level, p.fte, r2(p.base), r2(p.bonus), r2(p.other), p.start || "", p.end || "", r2(costOf(A, p))])] },
    { name: t("x_hires"), widths: [24, 12, 24, 10, 8, 14, 12, 12, 16, 16], rows: [[t("role"), t("country"), t("department"), t("people"), t("fte"), t("salary"), t("bonus"), t("from"), t("inYear"), t("fullYear")],
      ...sc.hires.filter((h) => live(A, h, true)).map((h) => { const o = A.oneHire(h); return [h.role, A.country(h.country), h.department, h.count, h.fte, h.base, h.bonus, A.month(h.month), r2(A.total(A.runWith({ ...sc, hires: [h] }, ["hires"], []))), r2((o.gross + o.on) * h.count)]; })] },
    { name: t("x_raises"), widths: [36, 14, 12], rows: [[t("rWho"), t("rHow"), t("from")], ...sc.raises.filter((r) => live(A, r)).map((r) => [raiseFor(A, r), raiseHow(A, r), A.month(r.month)])] },
    { name: t("x_scenarios"), widths: [30, 18, 18, 14, 18, 18], rows: [[t("scenario"), t("kpYear"), t("kpVs"), t("kpHeads"), t("kpNext"), t("kpRecruit")], ...S.scenarios.map((k) => { const y = A.calc(k); return [k.name, r2(y.year), r2(y.year - y.today), r2(y.heads), r2(y.next - y.year), r2(y.recruiting)]; })] },
  ];
  if (A.approved()) {
    const c = compare(A);
    if (c.closed) sheets.push({ name: t("x_actuals"), widths: [24, 16, 16, 16, 16, 16, 16], rows: [[t("department"), t("hBudgetYtd"), t("hActualYtd"), t("hDiff"), t("hBudgetYear"), t("hOutlook"), t("hDiff")], ...[...c.rows, { ...c, d: t("total") }].map((r) => [r.d, r2(r.budgetSoFar), r2(r.soFar), r2(r.soFar - r.budgetSoFar), r2(r.budget), r2(r.outlook), r2(r.outlook - r.budget)])] });
  }
  const all = note(A), assumed = all.slice(all.findIndex((b) => b.h2 === t("nAssume")));
  sheets.push({ name: t("x_assumptions"), widths: [110], rows: assumed.map((b) => [b.h2 ?? b.li]) });
  return sheets;
}

export function csv(A) {
  const it = A.i18n.lang === "it", sep = it ? ";" : ",", num = (x) => (it ? x.toFixed(2).replace(".", ",") : x.toFixed(2));
  const text = (s) => { const v = /^[=+\-@\t]/.test(s) ? `'${s}` : s; return /[",;\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  const rows = A.calc().res.cells.flatMap((c) => c.months.map((m, k) => [k, c.country, c.department, m.cost])).sort((a, b) => a[0] - b[0]);
  return `\ufeff${["month", "country", "department", "cost_eur"].join(sep)}\r\n${rows.map(([k, c, d, v]) => [A.iso(k + 1).slice(0, 7), text(c), text(d), num(v)].join(sep)).join("\r\n")}\r\n`;
}

export function render(A) {
  const { t, esc, $ } = A, file = (ext, name) => `${name}_${A.yearName().replace("/", "-")}.${ext}`, it = A.i18n.lang === "it";
  const card = (k, sub, buttons) => `<div class="doc"><h3>${esc(t(k))}</h3><p>${esc(t(sub))}</p><div class="s-actions">${buttons.map(([id, label]) => `<button type="button" class="s-btn is-small" id="${id}">${esc(t(label))}</button>`).join("")}</div></div>`;
  $("view-documents").innerHTML = `<div class="s-card"><h2>${esc(t("doTitle"))}</h2><p class="s-sub">${esc(t("doSub"))} ${esc(t("confidential"))}</p>
    <div class="docs">${card("dNote", "dNoteSub", [["d-read", "read"], ["d-word", "word"]])}${card("dExcel", "dExcelSub", [["d-excel", "download"]])}${card("dCsv", "dCsvSub", [["d-csv", "download"]])}${card("dPrint", "dPrintSub", [["d-print", "print"]])}</div>
    <div class="sheet" id="sheet" ${open ? "" : "hidden"}>${open ? toHtml(note(A)) : ""}</div></div>`;
  const base = it ? "budget_personale" : "people_budget";
  $("d-read").setAttribute("aria-expanded", String(open));
  $("d-read").addEventListener("click", () => { open = !open; render(A); $("d-read").focus(); if (open) $("sheet").scrollIntoView({ block: "start", behavior: "smooth" }); });
  $("d-word").addEventListener("click", () => A.download(writeDocx(note(A), { title: t("nTitle", { y: A.yearName() }), lang: it ? "it-IT" : "en-GB" }), file("docx", base), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
  $("d-excel").addEventListener("click", () => A.download(writeXlsx(workbook(A)), file("xlsx", base), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"));
  $("d-csv").addEventListener("click", () => A.download(new TextEncoder().encode(csv(A)), file("csv", base), "text/csv"));
  $("d-print").addEventListener("click", () => { A.go("budget"); setTimeout(() => print(), 60); });
}
