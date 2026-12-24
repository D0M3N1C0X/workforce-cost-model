// Section 1: the staff file, its columns, the year, the employer's own rates and the check.
import { readTable, matchColumns, savedMapping, rememberMapping, parseCsv } from "../design/table.js";
import { readStaff } from "../staff.js";
import { view } from "../shelf/shelf.js";
import { shelfStrip } from "../shelf/strip.js";

const FIELDS = [
  ["employee_id", false, ["matricola", "id", "codice dipendente", "employee number", "personnel number", "worker id", "numero", "personalnummer", "id empleado", "nr ewidencyjny"]],
  ["country", false, ["paese", "nazione", "country code", "kraj", "land", "pais"]],
  ["department", true, ["reparto", "dipartimento", "centro di costo", "cost centre", "cost center", "cdc", "funzione", "area", "ufficio", "dzial", "abteilung", "departamento", "unit", "team"]],
  ["role", false, ["mansione", "ruolo", "job title", "job", "position", "qualifica", "stanowisko", "puesto", "posizione"]],
  ["level", false, ["livello", "grade", "job level", "inquadramento", "categoria", "band"]],
  ["fte", false, ["full time equivalent", "part time", "percentuale part time", "part time %", "% part time", "etat", "wymiar etatu", "arbeitszeitanteil", "jornada", "tempo pieno"]],
  ["base_salary", true, ["salary", "base", "base pay", "annual salary", "base salary eur", "ral", "retribuzione", "retribuzione base", "retribuzione annua", "retribuzione annua lorda", "retribuzione mensile", "stipendio", "stipendio base", "grundgehalt", "salario base", "wynagrodzenie", "wynagrodzenie zasadnicze"]],
  ["bonus", false, ["premio", "variable", "variable pay", "variabile", "bonus annuo", "premi", "mbo", "premia", "pramie"]],
  ["other_costs", false, ["altri costi", "benefit", "benefits", "welfare", "fringe benefit", "buoni pasto", "other cost"]],
  ["hire_date", false, ["data assunzione", "data di assunzione", "assunto il", "start date", "data zatrudnienia", "eintrittsdatum", "fecha de alta"]],
  ["contract_end", false, ["scadenza", "scadenza contratto", "data scadenza", "fine contratto", "contract end date", "end date", "data fine", "termination date", "exit date", "data cessazione", "vertragsende", "fecha fin"]],
].map(([key, required, aliases]) => ({ key, required, aliases }));
const SHARE = new Set(["IT_IVS", "IT_OTHER", "PL_ACCIDENT", "PPK_PARTICIPATION", "DE_HEALTH_EXTRA", "DE_U2", "DE_ACCIDENT", "ES_UNEMPLOYMENT", "ES_ACCIDENT"]);
let editColumns = false, strip;

export function reread(A) {
  const { S } = A;
  if (!S.file || FIELDS.some((f) => f.required && !S.mapping[f.key])) { A.staff = null; return; }
  const s = S.settings;
  A.staff = readStaff(S.file, S.mapping, { country: s.country, multiplier: s.multiplier, paid: s.paid, eurPln: s.pln ? s.eurPln : 0, flat: s.flat, exclude: new Set(S.exclude) });
}

function take(A, table, name) {
  if (!table.rows.length) throw new Error(A.t("k_empty"));
  A.reset();
  A.S.file = { name, headers: table.headers, rows: table.rows, lines: table.lines, decimalComma: table.decimalComma };
  A.S.mapping = matchColumns(table.headers, FIELDS, savedMapping("staff", table.headers)).mapping;
  editColumns = false;
}

export function start(A) {
  const { $, t } = A, input = $("file-staff"), drop = $("drop-staff");
  const load = async (f) => {
    try { take(A, await readTable(f, { fields: FIELDS }), f.name); A.fail(""); A.changed(true); A.render(); $("data-steps").scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e) { A.fail(t("eFile", { f: f.name, e: e.message })); }
    input.value = "";
  };
  input.addEventListener("change", () => input.files[0] && load(input.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (!input.disabled && e.dataTransfer.files[0]) load(e.dataTransfer.files[0]); });
  $("sample").addEventListener("click", async () => {
    const table = parseCsv(await fetch("./sample_staff.csv").then((r) => r.text()), FIELDS), ex = A.CFG.sample;
    take(A, table, "sample_staff.csv");
    const one = { ...A.copy(ex.plan), name: t("scBase") }, two = { ...A.copy(ex.plan), name: t("scFreeze"), freeze: ex.freeze };
    Object.assign(A.S, { sample: true, scenarios: [one, two], actuals: A.copy(ex.actuals) });
    A.S.settings.start = [...ex.start];
    A.fail("");
    A.changed(true);
    A.approve();
    A.go("budget");
  });
  shelf(A);
}

// The staff list kept on this device for all the HR tools: people who have left stay out, and the pay is read the way
// the person already said.
const SHARED = ["multiplier", "paid", "country", "pln", "eurPln", "own", "flat"];
function shelf(A) {
  strip = shelfStrip({ at: A.$("shelf"), i18n: A.i18n,
    current: () => A.S.file && { table: A.S.file, name: A.S.file.name, company: A.S.company, mapping: A.S.mapping, sample: A.S.sample, answers: Object.fromEntries(SHARED.map((k) => [k, A.S.settings[k]])) },
    use: (list) => {
      const v = view(list, { keys: FIELDS.map((f) => f.key), others: false }), from = v.answers;
      A.reset();
      A.S.company = A.$("company").value = v.company || A.S.company;
      A.S.file = { name: v.name, ...v.table };
      A.S.mapping = v.mapping;
      for (const k of SHARED) if (from[k] !== undefined && !(k === "eurPln" && !(from[k] > 0))) A.S.settings[k] = A.copy(from[k]);
      editColumns = false;
      A.fail("");
      A.changed(true);
      A.render();
      A.$("data-steps").scrollIntoView({ block: "start", behavior: "smooth" });
    } });
}

const options = (list, value) => list.map(([v, label]) => `<option value="${v}" ${String(v) === String(value) ? "selected" : ""}>${label}</option>`).join("");

export function render(A) {
  const { S, t, esc, $ } = A, s = S.settings;
  $("staff-name").textContent = S.file ? `${S.file.name} · ${A.n(S.file.rows.length)}` : "";
  $("drop-staff").classList.toggle("is-done", Boolean(S.file));
  $("sample-note").hidden = !S.sample;
  strip.refresh();
  if (!S.file) { $("data-steps").innerHTML = ""; return; }
  const missing = FIELDS.filter((f) => f.required && !S.mapping[f.key]), edit = editColumns || missing.length;
  const field = (id, label, control, sub = "") => `<div class="s-field"><label for="${id}">${esc(label)}</label>${control}${sub ? `<small>${esc(sub)}</small>` : ""}</div>`;
  const monthName = (m) => new Date(Date.UTC(2026, m - 1, 1)).toLocaleDateString(A.i18n.lang === "it" ? "it-IT" : "en-GB", { month: "long", timeZone: "UTC" });

  const columns = `<div class="s-card"><h2><span class="s-step">2</span>${esc(t("s2"))}</h2><p class="s-sub">${esc(missing.length ? t("colMissing", { n: missing.length }) : t("colSub"))}</p>
    ${edit ? `<div class="s-map">${FIELDS.map((f) => `<div class="s-map-row${f.required && !S.mapping[f.key] ? " is-missing" : ""}"><label class="need" for="m-${f.key}">${esc(t(`f_${f.key}`))}${f.required ? "" : `<small>${esc(t("optional"))}</small>`}</label>
      <select class="s-select" id="m-${f.key}" data-map="${f.key}"><option value="">${esc(t("notInFile"))}</option>${S.file.headers.filter(Boolean).map((h) => `<option ${h === S.mapping[f.key] ? "selected" : ""}>${esc(h)}</option>`).join("")}</select></div>`).join("")}</div>`
      : `<span class="s-pill is-ok">${esc(t("colOk", { n: FIELDS.filter((f) => S.mapping[f.key]).length }))}</span> <button type="button" class="s-btn is-small" id="edit-columns">${esc(t("change"))}</button>`}</div>`;
  if (missing.length) { $("data-steps").innerHTML = columns; wire(A); return; }

  const found = A.staff ? [...new Set([...A.staff.people.map((p) => p.country), ...A.staff.issues.filter((i) => i.code === "flatMissing").map((i) => i.detail)])].sort() : [];
  const listed = [...new Set([...found, ...A.plan().hires.map((h) => h.country)])];
  const year = `<div class="s-card"><h2><span class="s-step">3</span>${esc(t("s3"))}</h2><div class="s-fields">
    ${field("y-month", t("yStart"), `<select id="y-month">${options(Array.from({ length: 12 }, (_, k) => [k + 1, esc(monthName(k + 1))]), s.start[1])}</select>`)}
    ${field("y-year", t("yYear"), `<input type="number" id="y-year" min="2026" max="2035" value="${s.start[0]}">`)}
    ${field("y-snapshot", t("ySnapshot"), `<select id="y-snapshot">${options([[0, esc(t("snapBefore"))], ...Array.from({ length: 11 }, (_, k) => [k + 1, esc(t("snapEnd", { m: A.month(k + 1, "long") }))])], s.snapshot)}</select>`, t("ySnapshotSub"))}
    ${field("y-period", t("yPeriod"), `<select id="y-period">${options([[1, esc(t("p1"))], [12, esc(t("p12"))], [13, esc(t("p13"))], [14, esc(t("p14"))]], s.multiplier)}</select>`)}
    ${S.mapping.fte ? field("y-basis", t("yBasis"), `<select id="y-basis">${options([[0, esc(t("bFull"))], [1, esc(t("bPaid"))]], +s.paid)}</select>`) : ""}
    ${S.mapping.country ? "" : field("y-country", t("yCountry"), `<select id="y-country">${options(["IT", "PL", "DE", "ES"].map((c) => [c, esc(t(c))]), s.country)}</select>`, t("yCountrySub"))}
    ${listed.includes("PL") ? field("y-pln", t("yPln"), `<select id="y-pln">${options([[0, "EUR €"], [1, "PLN zł"]], +s.pln)}</select>`) + field("y-fx", t("yFx"), `<input type="number" id="y-fx" min="1" max="10" step="0.0001" value="${s.eurPln}">`, t("yFxSub")) : ""}
    </div>${S.mapping.bonus ? `<label class="check"><input type="checkbox" id="y-bonus" ${s.bonusFollows ? "checked" : ""}><span>${esc(t("bonusFollows"))}</span></label>` : ""}</div>`;

  const R = A.CFG.rules[2026], shown = (x) => Math.round(x * 10000) / 100;
  const rates = `<div class="s-card"><h2><span class="s-step">4</span>${esc(t("s4"))}</h2><p class="s-sub">${esc(t("s4sub"))}</p>${listed.map((c) => `<h3>${esc(A.country(c))}</h3><div class="s-fields">
    ${(A.CFG.own_rates[c] ?? []).map((k) => field(`r-${k}`, t(`r_${k}`), `<span class="unit"><input type="number" id="r-${k}" data-rate="${k}" min="0" max="100" step="0.01" value="${shown(s.own[k] ?? R[k])}"><span>%</span></span>`)).join("")}
    ${A.CFG.own_rates[c] ? "" : field(`flat-${esc(c)}`, t("rFlat"), `<span class="unit"><input type="number" id="flat-${esc(c)}" data-flat="${esc(c)}" min="0" max="200" step="0.1" value="${s.flat[c] >= 0 ? shown(s.flat[c]) : ""}"><span>%</span></span>`)}
    ${field(`hire-${esc(c)}`, t("rHire"), `<span class="unit"><input type="number" id="hire-${esc(c)}" data-hire="${esc(c)}" min="0" step="100" value="${s.costPerHire[c] ?? 0}"><span>€</span></span>`)}</div>
    ${c === "IT" ? `<label class="check"><input type="checkbox" id="it-cap" ${s.itCap ? "checked" : ""}><span>${esc(t("itCap", { x: A.E(A.CFG.it_cap) }))}<small>${esc(t("itCapSub"))}</small></span></label>` : ""}`).join("")}
    <p class="note">${listed.some((c) => c === "ES" || c === "IT") ? `${esc(t("rProvisional"))} ` : ""}${esc(t("rNote"))} <a href="https://github.com/D0M3N1C0X/workforce-cost-model/blob/main/docs/verification.md">${esc(t("register"))}</a>.</p></div>`;

  const { issues, bad, people } = A.staff, stop = issues.some((i) => i.level === "stop");
  const line = (r) => (r.length ? `<br><small>${esc(t("kRows", { r: r.slice(0, 8).join(", ") }))}${r.length > 8 ? ` ${esc(t("kMore", { n: A.n(r.length - 8) }))}` : ""}</small>` : "");
  const check = `<div class="s-card" id="check"><h2><span class="s-step">5</span>${esc(t("s5"))}</h2><p class="s-sub" role="status">${esc(bad.length ? t("kStop", { n: A.n(bad.length) }) : stop ? t("kStopFile") : issues.length ? t("kLook", { n: A.n(people.length) }) : t("kNone", { n: A.n(people.length) }))}${S.exclude.length ? ` ${esc(t("kExcluded", { n: A.n(S.exclude.length) }))}` : ""}</p>
    <ul class="checks">${issues.map((i) => `<li><span class="s-pill is-${i.level === "stop" ? "high" : "medium"}">${esc(t(i.level))}</span><p>${esc(t(`k_${i.code}`, { d: i.detail ?? "" }))}${line(i.rows)}</p></li>`).join("")}</ul>
    <div class="s-actions">${bad.length ? `<button type="button" class="s-btn is-small" id="exclude">${esc(t("exclude"))}</button>` : ""}${S.exclude.length ? `<button type="button" class="s-btn is-small" id="include">${esc(t("include"))}</button>` : ""}</div></div>
    <div class="run"><button type="button" class="s-btn is-primary" id="go" ${A.ready() ? "" : "disabled"}>${esc(t("go"))}</button></div>`;
  $("data-steps").innerHTML = columns + year + rates + check;
  wire(A);
}

function wire(A) {
  const { S, $ } = A, s = S.settings;
  const on = (id, fn) => $(id)?.addEventListener("change", (e) => { fn(e.target); redraw(A); });
  $("edit-columns")?.addEventListener("click", () => { editColumns = true; A.render(); });
  document.querySelectorAll("[data-map]").forEach((x) => x.addEventListener("change", () => {
    editColumns = true;
    S.mapping = { ...S.mapping, [x.dataset.map]: x.value };
    S.exclude = [];
    rememberMapping("staff", S.file.headers, S.mapping);
    redraw(A);
  }));
  on("y-month", (e) => { s.start = [s.start[0], +e.value]; });
  on("y-year", (e) => { const y = Math.round(+e.value); if (y >= 2026 && y <= 2035) s.start = [y, s.start[1]]; });
  on("y-snapshot", (e) => { s.snapshot = +e.value; });
  on("y-period", (e) => { s.multiplier = +e.value; });
  on("y-basis", (e) => { s.paid = e.value === "1"; });
  on("y-country", (e) => { s.country = e.value; });
  on("y-pln", (e) => { s.pln = e.value === "1"; });
  on("y-fx", (e) => { if (+e.value > 0) s.eurPln = +e.value; });
  on("y-bonus", (e) => { s.bonusFollows = e.checked; });
  on("it-cap", (e) => { s.itCap = e.checked; });
  document.querySelectorAll("[data-rate]").forEach((x) => x.addEventListener("change", () => { if (x.value !== "" && +x.value >= 0 && SHARE.has(x.dataset.rate)) s.own[x.dataset.rate] = +x.value / 100; redraw(A); }));
  document.querySelectorAll("[data-flat]").forEach((x) => x.addEventListener("change", () => { if (x.value !== "" && +x.value >= 0) s.flat[x.dataset.flat] = +x.value / 100; else delete s.flat[x.dataset.flat]; redraw(A); }));
  document.querySelectorAll("[data-hire]").forEach((x) => x.addEventListener("change", () => { if (+x.value >= 0) s.costPerHire[x.dataset.hire] = +x.value; redraw(A); }));
  $("exclude")?.addEventListener("click", () => { S.exclude = [...S.exclude, ...A.staff.bad]; redraw(A); });
  $("include")?.addEventListener("click", () => { S.exclude = []; redraw(A); });
  $("go")?.addEventListener("click", () => A.go("budget"));
}
// Recompute and draw again, leaving the keyboard where it was.
function redraw(A) { const at = document.activeElement?.id; A.changed(true); A.render(); if (at) A.$(at)?.focus(); }
