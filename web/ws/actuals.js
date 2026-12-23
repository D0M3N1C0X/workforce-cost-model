// Section 5: what the months really cost, against the approved budget.
import { readTable, matchColumns, savedMapping } from "../design/table.js";
import { readActuals } from "../staff.js";
import { columns } from "../charts.js";
import { kpi, axis, legend } from "./budget.js";

const FIELDS = [
  { key: "month", required: true, aliases: ["mese", "period", "periodo", "date", "data", "competenza", "miesiac", "monat", "mes"] },
  { key: "department", required: true, aliases: ["reparto", "dipartimento", "centro di costo", "cost centre", "cost center", "cdc", "funzione", "area", "dzial", "abteilung", "departamento"] },
  { key: "cost", required: true, aliases: ["costo", "importo", "amount", "actual", "consuntivo", "costo totale", "total cost", "koszt", "kosten", "coste"] },
];
let message = "";
const sum = (xs) => xs.reduce((a, b) => a + b, 0);

export function compare(A) {
  const ap = A.approved(), o = A.outlook(), n = o.closed, names = [...new Set([...Object.keys(o.rows), ...Object.keys(ap.rows)])].sort((a, b) => a.localeCompare(b)), none = Array(12).fill(0);
  const rows = names.map((d) => { const b = ap.rows[d] || none, a = o.rows[d] || none; return { d, budgetSoFar: sum(b.slice(0, n)), soFar: sum(a.slice(0, n)), budget: sum(b), outlook: sum(a) }; });
  const add = (k) => sum(rows.map((r) => r[k])), months = Array.from({ length: 12 }, (_, m) => sum(Object.values(o.rows).map((r) => r[m])));
  return { closed: n, rows, months, budgetMonths: Array.from({ length: 12 }, (_, m) => sum(Object.values(ap.rows).map((r) => r[m]))), budgetSoFar: add("budgetSoFar"), soFar: add("soFar"), budget: add("budget"), outlook: add("outlook") };
}
export function sentence(A, c) {
  const { t } = A, side = (x) => t(x >= 0 ? "over" : "under"), v1 = c.soFar - c.budgetSoFar, v2 = c.outlook - c.budget;
  return t(c.closed === 1 ? "acSay1" : "acSay", { n: c.closed, a: A.M(c.soFar), d: A.M(Math.abs(v1)), w: side(v1), o: A.M(c.outlook), v: A.M(Math.abs(v2)), z: side(v2), b: A.M(c.budget) });
}

export function render(A) {
  const { t, esc, $, S } = A, box = $("view-actuals");
  if (!A.approved()) {
    box.innerHTML = `<div class="s-card"><h2>${esc(t("acTitle"))}</h2><p class="s-sub">${esc(t("acNeed"))}</p><button type="button" class="s-btn is-primary" id="ac-go">${esc(t("acGo"))}</button></div>`;
    $("ac-go").addEventListener("click", () => A.go("budget"));
    return;
  }
  const names = [...new Set([...A.sumBy(A.calc().res, "department").keys(), ...Object.keys(S.actuals)])].sort((a, b) => a.localeCompare(b));
  box.innerHTML = `<h1 class="view-title">${esc(t("acTitle"))}</h1><div id="ac-top"></div>
    <div class="s-card"><h2>${esc(t("acGrid"))}</h2><p class="s-sub">${esc(t("acSub", { s: A.plan().name }))}</p>
      <div class="s-actions"><button type="button" class="s-btn" id="ac-load">${esc(t("acFile"))}</button><input type="file" id="ac-file" accept=".xlsx,.csv,text/csv" hidden><span class="s-why">${esc(t("acFileSub"))} · <a href="template_actuals.csv" download>${esc(t("templates"))} ${esc(t("tActuals"))}</a></span></div>
      <p class="warn" id="ac-msg" role="status" ${message ? "" : "hidden"}>${esc(message)}</p>
      <div class="s-table-wrap"><table class="s-table tight" id="ac-grid"><tr><th class="l sticky">${esc(t("department"))}</th>${Array.from({ length: 12 }, (_, m) => `<th>${esc(A.month(m + 1))}</th>`).join("")}</tr>
        ${names.map((d) => `<tr><td class="l sticky">${esc(d)}</td>${Array.from({ length: 12 }, (_, m) => `<td><input type="number" class="num" step="0.01" data-d="${esc(d)}" data-m="${m}" value="${S.actuals[d]?.[m] ?? ""}" aria-label="${esc(d)}, ${esc(A.month(m + 1, "long"))}"></td>`).join("")}</tr>`).join("")}</table></div>
      ${Object.keys(S.actuals).length ? `<button type="button" class="s-btn is-small" id="ac-clear">${esc(t("acClear"))}</button>` : ""}</div>`;
  $("ac-load").addEventListener("click", () => $("ac-file").click());
  $("ac-file").addEventListener("change", (e) => e.target.files[0] && load(A, e.target.files[0]));
  $("ac-clear")?.addEventListener("click", () => { S.actuals = {}; message = ""; A.changed(); A.render(); });
  $("ac-grid").addEventListener("change", (e) => {
    const { d, m } = e.target.dataset, row = S.actuals[d] ||= Array(12).fill(null);
    row[m] = e.target.value === "" ? null : +e.target.value;
    if (row.every((x) => x === null)) delete S.actuals[d];
    A.changed();
    top(A);
  });
  top(A);
}

function top(A) {
  const { t, esc, $, S } = A, c = compare(A), v1 = c.soFar - c.budgetSoFar, v2 = c.outlook - c.budget, diff = (x) => `<td class="${x > 0.5 ? "up" : x < -0.5 ? "dn" : ""}">${esc(A.signed(x, A.E))}</td>`;
  const rows = A.outlook().rows, next = c.closed, some = next < 12 && Object.values(S.actuals).some((r) => r[next] !== null), missing = some ? Object.keys(rows).filter((d) => rows[d][next] && (S.actuals[d]?.[next] ?? null) === null) : [];
  const chart = columns({ wide: true, labels: A.axisMonths(), values: c.months, closed: c.closed, budget: c.budgetMonths, fmt: axis(A), title: t("chMonths"), esc,
    tip: (i) => [A.month(i + 1, "long"), `${t(i < c.closed ? "lgActual" : "lgForecast")}: ${A.E(c.months[i])}`, `${t("lgBudget")}: ${A.E(c.budgetMonths[i])}`].join("\n") });
  $("ac-top").innerHTML = `${c.closed ? `<div class="s-kpis">${kpi(A, t("acOutlook"), A.M(c.outlook), A.E(c.outlook), true)}${kpi(A, t("acVar"), A.signed(v2), c.budget ? A.signedPct(v2 / c.budget) : "")}${kpi(A, t("acSoFar"), A.signed(v1))}${kpi(A, t("acClosed"), `${c.closed} / 12`)}</div>
    <div class="s-card"><p class="say">${esc(sentence(A, c))}</p>` : `<div class="s-card"><p>${esc(t("acNone"))}</p>`}
    ${missing.length ? `<p class="warn">${esc(t("acPartial", { m: A.month(next + 1, "long"), d: missing.join(", ") }))}</p>` : ""}${chart}${legend(A, [["actual", t("lgActual")], ["forecast", t("lgForecast")], ["budget", t("lgBudget")]])}</div>
    ${c.closed ? `<div class="s-card"><h2>${esc(t("acTable"))}</h2><div class="s-table-wrap"><table class="s-table"><tr><th class="l">${esc(t("department"))}</th>${["hBudgetYtd", "hActualYtd", "hDiff", "hBudgetYear", "hOutlook", "hDiff"].map((k) => `<th>${esc(t(k))}</th>`).join("")}</tr>
      ${[...c.rows, { ...c, d: t("total"), tot: true }].map((r) => `<tr class="${r.tot ? "tot" : ""}"><td class="l">${esc(r.d)}</td><td>${A.E(r.budgetSoFar)}</td><td>${A.E(r.soFar)}</td>${diff(r.soFar - r.budgetSoFar)}<td>${A.E(r.budget)}</td><td>${A.E(r.outlook)}</td>${diff(r.outlook - r.budget)}</tr>`).join("")}</table></div></div>` : ""}`;
}

async function load(A, file) {
  const { t, S } = A;
  try {
    const table = await readTable(file, { fields: FIELDS }), { mapping } = matchColumns(table.headers, FIELDS, savedMapping("actuals", table.headers)), miss = FIELDS.filter((f) => !mapping[f.key]);
    if (miss.length) throw new Error(t("acFileSub"));
    const known = new Map([...A.sumBy(A.calc().res, "department").keys()].map((d) => [d.toLowerCase().trim(), d]));
    const r = readActuals(table, mapping, A.monthIndex), values = {}, unknown = [];
    for (const [d, v] of Object.entries(r.values)) {
      const name = known.get(d.toLowerCase()) || d, into = values[name] ||= Array(12).fill(null);
      if (!known.has(d.toLowerCase())) unknown.push(d);
      v.forEach((x, m) => { if (x !== null) into[m] = (into[m] ?? 0) + x; });
    }
    for (const [d, v] of Object.entries(values)) S.actuals[d] = v.map((x, m) => x ?? S.actuals[d]?.[m] ?? null);
    const months = new Set(Object.values(values).flatMap((v) => v.map((x, m) => (x === null ? -1 : m)))); months.delete(-1);
    message = [t("acRead", { n: months.size }), r.wrong.length ? t("acWrong", { r: r.wrong.slice(0, 8).join(", ") }) : "", r.outside ? t("acOutside", { n: r.outside }) : "", unknown.length ? t("acUnknown", { d: unknown.join(", ") }) : ""].filter(Boolean).join(" ");
    A.fail("");
  } catch (e) { message = t("eFile", { f: file.name, e: e.message }); }
  A.changed();
  A.render();
}
