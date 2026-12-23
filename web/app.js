// The page: what the user loaded and decided, kept in one object, and the seven sections that show it. The arithmetic
// is in plan.js (checked against src/staff_plan.py), the reading of files in staff.js. Nothing here talks to a server.
import { createI18n } from "./design/i18n.js";
import { download, clearMappings } from "./design/table.js";
import { run, bridge, withActuals, total, byMonth, monthOf, onCosts, rulesFor, ALL } from "./plan.js";
import { TEXT } from "./text.js";
import * as wf from "./workfile.js";
import * as data from "./ws/data.js";
import * as people from "./ws/people.js";
import * as plan from "./ws/plan.js";
import * as budget from "./ws/budget.js";
import * as actuals from "./ws/actuals.js";
import * as scenarios from "./ws/scenarios.js";
import * as documents from "./ws/documents.js";

// The page before this one had other addresses for its views: they now live in fy2027/.
if (["#costo", "#piano", "#scenari"].includes(location.hash)) location.replace(`fy2027/${location.hash}`);

const CFG = await fetch("./tool.json").then((r) => r.json());
const VIEWS = { data, people, plan, budget, actuals, scenarios, documents };
const i18n = createI18n(TEXT, "en"), t = i18n.t, $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const copy = (x) => JSON.parse(JSON.stringify(x));

const emptyPlan = (name) => ({ name, raises: [], hires: [], changes: {}, freeze: 0,
  turnover: { rate: CFG.client.turnover, rates: {}, replace: CFG.client.replace, lag: CFG.client.lag } });
function fresh() {
  const now = new Date(), year = now.getFullYear() + (now.getMonth() >= 6 ? 1 : 0);
  return { company: "", sample: false, file: null, mapping: {}, exclude: [], scenarios: [emptyPlan(t("scBase"))], current: 0, cap: null, approved: null, actuals: {},
    settings: { start: [year, 1], snapshot: 0, multiplier: 1, paid: false, country: "IT", pln: false, eurPln: CFG.rules[2026].EUR_PLN, itCap: false, bonusFollows: true,
      own: {}, flat: {}, costPerHire: { ...CFG.client.cost_per_hire } } };
}

const A = { CFG, i18n, t, $, esc, copy, download, emptyPlan, S: null, staff: null, view: "data" };
A.S = fresh();

// ---- words and figures ------------------------------------------------------------------------------------------
A.E = (x, d = 0) => i18n.money(Math.abs(x) < 0.5 * 10 ** -d ? 0 : x, d).replace(/ /g, "\u00a0");
A.M = (x) => {
  const a = Math.abs(x), s = x < 0 ? "−" : "", it = i18n.lang === "it";
  if (a >= 999_500) { const v = i18n.number(a / 1e6, a >= 1e8 ? 1 : 2); return it ? `${s}${v}\u00a0mln\u00a0€` : `${s}€${v}M`; }
  if (a >= 1e5) { const v = i18n.number(a / 1e3, 0); return it ? `${s}${v}\u00a0mila\u00a0€` : `${s}€${v}k`; }
  return A.E(x);
};
A.signed = (x, f = A.M) => (Math.abs(x) < 0.5 ? f(0) : x > 0 ? `+${f(x)}` : f(x));
A.signedPct = (x) => (x > 0.00005 ? "+" : "") + A.pct(x);
A.axisMonths = () => Array.from({ length: 12 }, (_, k) => { const [y, m] = monthOf(A.S.settings.start, k + 1); return [new Date(Date.UTC(y, m - 1, 1)).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-US", { month: "short", timeZone: "UTC" }), !k || m === 1 ? String(y) : ""]; });
A.pct = (x, d = 1) => i18n.percent(Math.abs(x) < 0.5 * 10 ** (-d - 2) ? 0 : x, d).replace(/^-/, "−");
A.n = (x, d = 0) => i18n.number(Math.abs(x) < 0.5 * 10 ** -d ? 0 : x, d);
A.country = (c) => (["IT", "PL", "DE", "ES"].includes(c) ? t(c) : c);
A.date = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
A.month = (k, style = "short") => {
  const [y, m] = monthOf(A.S.settings.start, k);
  return new Date(Date.UTC(y, m - 1, 1)).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { month: style, timeZone: "UTC", ...(style === "long" ? { year: "numeric" } : A.S.settings.start[1] === 1 ? {} : { year: "2-digit" }) });
};
A.yearName = () => { const [y, m] = A.S.settings.start; return m === 1 ? String(y) : `${y}/${String(y + 1).slice(2)}`; };
A.monthIndex = (y, m) => { const [a, b] = A.S.settings.start, k = (y - a) * 12 + m - b + 1; return k >= 1 && k <= 12 ? k : 0; };
A.fail = (text) => { const m = $("error"); m.textContent = text || ""; m.className = `s-msg is-error${text ? " is-shown" : ""}`; if (text) m.scrollIntoView({ block: "center" }); };

// ---- the budget ---------------------------------------------------------------------------------------------------
A.plan = () => A.S.scenarios[A.S.current];
A.year = () => {
  const s = A.S.settings, own = { ...s.own, FLAT: s.flat, EUR_PLN: s.eurPln };
  if (s.itCap) own.IT_CAP = CFG.it_cap;
  return { start: s.start, snapshot: s.snapshot, overrides: own, cost_per_hire: s.costPerHire, bonus_follows: s.bonusFollows };
};
A.departments = () => [...new Set([...(A.staff?.people ?? []).map((p) => p.department), ...A.plan().hires.map((h) => h.department)])].filter(Boolean).sort((a, b) => a.localeCompare(b));
A.countries = () => [...new Set([...(A.staff?.people ?? []).map((p) => p.country), ...A.plan().hires.map((h) => h.country)])].sort((a, b) => a.localeCompare(b));
A.oneHire = (h) => {
  const y = A.year(), base = h.base * h.fte, gross = base + h.bonus, R = (k) => rulesFor(CFG.rules, monthOf(y.start, k)[0], y.overrides);
  return { gross, on: onCosts(h.country, gross, base, R(12)) };
};
let memo = new Map();
// Everything the sections show about one scenario, computed once until something changes.
A.calc = (sc = A.plan()) => {
  if (memo.has(sc)) return memo.get(sc);
  const y = A.year(), staff = A.staff.people, res = run(staff, sc, y, CFG.rules), months = byMonth(res), yearCost = total(res);
  const here = staff.filter((p) => (!p.start || p.start <= A.iso(1)) && (!p.end || p.end >= A.iso(1)));
  const steps = bridge(staff, sc, y, CFG.rules), start = steps[0][1];
  const x = { res, months, year: yearCost, fte: total(res, "fte") / 12, heads: byMonth(res, "heads")[11], steps, today: start,
    recruiting: total(res, "recruiting"), hired: total(res, "hired"), left: total(res, "left"), next: months[11] * 12,
    headsBy: byMonth(res, "heads"), startHeads: here.length, startFte: here.reduce((s, p) => s + p.fte, 0) };
  memo.set(sc, x);
  return x;
};
A.iso = (k, last) => { const [y, m] = monthOf(A.S.settings.start, k); return new Date(Date.UTC(y, last ? m : m - 1, last ? 0 : 1)).toISOString().slice(0, 10); };
A.runWith = (sc, use = ALL, staff = A.staff.people) => run(staff, sc, A.year(), CFG.rules, use);
A.total = total;
A.runTotal = (sc) => total(A.runWith(sc));
A.approved = () => (A.S.approved && String(A.S.approved.start) === String(A.S.settings.start) ? A.S.approved : null);
A.sumBy = (res, key, f = "cost") => {
  const out = new Map();
  for (const c of res.cells) { const v = out.get(c[key]) || out.set(c[key], Array(12).fill(0)).get(c[key]); c.months.forEach((m, i) => { v[i] += m[f]; }); }
  return new Map([...out].sort((a, b) => a[0].localeCompare(b[0])));
};
A.outlook = () => withActuals(A.calc().res, A.S.actuals);
A.approve = () => {
  const x = A.calc();
  A.S.approved = { date: new Date().toISOString().slice(0, 10), scenario: A.plan().name, start: A.S.settings.start, total: x.year,
    rows: Object.fromEntries(A.sumBy(x.res, "department")) };
};

// ---- what the page shows ------------------------------------------------------------------------------------------
let dirty = false, fileName = "";
A.ready = () => Boolean(A.staff?.people.length && !A.staff.issues.some((i) => i.level === "stop"));
A.changed = (settings = false) => { memo = new Map(); dirty = true; if (settings) data.reread(A); chrome(); };
A.render = () => { VIEWS[A.view].render(A); chrome(); };
function chrome() {
  const ok = A.ready();
  document.querySelectorAll("#line button").forEach((b) => {
    b.disabled = b.dataset.v !== "data" && !ok;
    if (b.dataset.v === A.view) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
  document.querySelectorAll("[data-view]").forEach((v) => { v.hidden = v.dataset.view !== A.view; });
  $("use").hidden = !ok || !["people", "plan", "budget", "documents"].includes(A.view);
  if (!$("use").hidden) {
    $("use-scenario").innerHTML = A.S.scenarios.map((s, k) => `<option value="${k}" ${k === A.S.current ? "selected" : ""}>${esc(s.name)}</option>`).join("");
    $("use-total").textContent = `${A.yearName()}: ${A.E(A.calc().year)}`;
  }
  $("save").disabled = $("clear").disabled = !A.S.file;
  $("save-state").textContent = !A.S.file || A.S.sample ? "" : dirty ? t("unsaved") : fileName ? t("saved") : "";
  document.title = A.S.company ? `${A.S.company} · ${t("docTitle")}` : t("docTitle");
}
A.go = (view, push = true) => {
  if (!VIEWS[view] || (view !== "data" && !A.ready())) view = "data";
  A.view = view;
  A.render();
  if (push) { history.pushState({ view }, "", `#${view}`); scrollTo({ top: 0 }); }
  document.querySelector(`#line [data-v="${view}"]`).scrollIntoView({ block: "nearest", inline: "center" });
};
document.querySelectorAll("#line button").forEach((b) => b.addEventListener("click", () => A.go(b.dataset.v)));
addEventListener("popstate", () => A.go(location.hash.slice(1) || "data", false));
$("use-scenario").addEventListener("change", (e) => { A.S.current = +e.target.value; A.changed(); A.render(); });
$("company").addEventListener("input", (e) => { A.S.company = e.target.value.trim(); dirty = true; chrome(); });

// a small label beside the pointer, for the charts
const tip = $("tip");
document.addEventListener("pointermove", (e) => {
  const at = e.target.closest?.("[data-tip]");
  tip.hidden = !at;
  if (!at) return;
  tip.textContent = at.dataset.tip;
  const r = tip.getBoundingClientRect();
  tip.style.left = `${Math.min(innerWidth - r.width - 8, e.clientX + 14)}px`;
  tip.style.top = `${e.clientY + 20 + r.height > innerHeight ? e.clientY - r.height - 12 : e.clientY + 20}px`;
});

// ---- the working file ---------------------------------------------------------------------------------------------
const dialog = $("dialog");
let onPassword = null;
function ask(title, text, twice, action) {
  $("dialog-title").textContent = $("dialog-ok").textContent = title;
  $("dialog-text").textContent = text;
  $("twice").hidden = $("password-help").hidden = !twice;
  $("password").value = $("password-2").value = "";
  $("password").autocomplete = twice ? "new-password" : "current-password";
  $("dialog-error").className = "s-msg is-error";
  onPassword = action;
  dialog.showModal();
}
$("dialog-cancel").addEventListener("click", () => dialog.close());
$("dialog-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("dialog-ok").disabled = true;
  try { await onPassword($("password").value); dialog.close(); } catch (err) {
    $("dialog-error").textContent = { short: t("eShort"), different: t("eDifferent"), format: t("e_format"), version: t("e_version"), password: t("e_password") }[err.message] || err.message;
    $("dialog-error").className = "s-msg is-error is-shown";
  } finally { $("dialog-ok").disabled = false; }
});
$("save").addEventListener("click", () => ask(t("lSaveT"), t("lSaveP"), true, async (pw) => {
  if (pw.length < wf.MIN_PASSWORD) throw new Error("short");
  if (pw !== $("password-2").value) throw new Error("different");
  fileName = `${i18n.lang === "it" ? "budget_personale" : "people_budget"}_${A.yearName().replace("/", "-")}.budget`;
  download(await wf.lock({ state: A.S }, pw), fileName, "application/json");
  dirty = false;
  chrome();
}));
$("open").addEventListener("click", () => $("file-work").click());
$("file-work").addEventListener("change", async (e) => {
  const f = e.target.files[0];
  e.target.value = "";
  if (!f) return;
  const text = await f.text();
  ask(t("lOpenT"), t("lOpenP"), false, async (pw) => {
    const { state } = await wf.unlock(text, pw), base = fresh();
    A.S = { ...base, ...state, settings: { ...base.settings, ...state.settings } };
    fileName = f.name;
    A.fail("");
    A.changed(true);
    dirty = false;
    $("company").value = A.S.company;
    A.go(A.ready() ? "budget" : "data");
  });
});
A.reset = () => { A.S = { ...fresh(), company: A.S.company }; A.staff = null; fileName = ""; memo = new Map(); };
$("clear").addEventListener("click", () => {
  if (!confirm(t("clearAsk"))) return;
  A.S.company = $("company").value = "";
  A.reset(); clearMappings(); A.fail(""); dirty = false;
  A.go("data");
});
addEventListener("beforeunload", (e) => { if (dirty && A.S.file && !A.S.sample) e.preventDefault(); });

// ---- start --------------------------------------------------------------------------------------------------------
i18n.apply();
i18n.onChange(() => A.render());
matchMedia("(max-width: 599px)").addEventListener("change", () => A.render());
data.start(A);
document.querySelectorAll("[data-wait]").forEach((b) => { b.disabled = false; });
A.render();
if (location.protocol === "https:" && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
