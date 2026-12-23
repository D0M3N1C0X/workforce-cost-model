// Section 4: what the year costs, month by month, and why.
import { columns, waterfall } from "../charts.js";

const article = (A, p) => (A.i18n.lang === "it" ? (/^(1|11|8\d?)(\D|$)/.test(p) ? `l'${p}` : `il ${p}`) : p);
export function sentence(A, x = A.calc()) {
  const { t } = A, d = x.year / x.today - 1, p = article(A, A.pct(Math.abs(d)));
  const vs = Math.abs(d) < 0.0005 ? t("same1") : t(d > 0 ? "vsMore" : "vsLess", { d: p });
  const parts = x.steps.slice(1).filter(([, v]) => Math.abs(v) >= Math.max(1, x.year * 0.0005)).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 3)
    .map(([k, v]) => t(v > 0 ? "adds" : "saves", { k: t(`b_${k}`), x: A.M(Math.abs(v)) })).join(" ");
  return t("say", { y: A.yearName(), c: A.M(x.year), vs, parts, h: A.n(x.heads), n: A.M(x.next) }).replace(/ {2,}/g, " ");
}
export const kpi = (A, k, v, sub = "", lead = false, cls = "") => `<div class="s-kpi${lead ? " is-lead" : ""}"><span class="k">${A.esc(k)}</span><div class="v ${cls}">${A.esc(v)}</div>${sub ? `<small>${A.esc(sub)}</small>` : ""}</div>`;
export const axis = (A) => (v) => (Math.abs(v) >= 1e6 ? A.M(v).replace(/[.,](\d)0(?=\D)/, (m, a) => (a === "0" ? "" : `${m[0]}${a}`)) : v >= 1e4 ? A.M(v >= 1e5 ? v : Math.round(v)) : A.E(v));

export function table(A, rows, first) {
  const { t, esc } = A, sum = Array(12).fill(0);
  const line = (name, v, cls = "") => `<tr class="${cls}"><td class="l sticky">${esc(name)}</td><td class="sum"><b>${A.n(v.reduce((a, b) => a + b, 0))}</b></td>${v.map((x) => `<td>${A.n(x)}</td>`).join("")}</tr>`;
  const body = rows.map(([name, v]) => { v.forEach((x, i) => { sum[i] += x; }); return line(name, v); }).join("");
  return `<div class="s-table-wrap"><table class="s-table tight"><tr><th class="l sticky">${esc(first)}</th><th class="sum">${esc(t("total"))}</th>${sum.map((_, i) => `<th>${esc(A.month(i + 1))}</th>`).join("")}</tr>${body}${line(t("total"), sum, "tot")}</table></div>`;
}

export function render(A) {
  const { t, esc, $, S } = A, x = A.calc(), ap = A.approved(), vs = x.year - x.today;
  const budget = ap && Array.from({ length: 12 }, (_, m) => Object.values(ap.rows).reduce((s, r) => s + r[m], 0));
  const chart = columns({ labels: A.axisMonths(), values: x.months, budget, fmt: axis(A), title: t("chMonths"), esc,
    tip: (i) => [A.month(i + 1, "long"), `${t("lgForecast")}: ${A.E(x.months[i])}`, budget ? `${t("lgBudget")}: ${A.E(budget[i])}` : ""].filter(Boolean).join("\n") });
  const steps = [{ label: t("b_start"), value: x.today, whole: true }, ...x.steps.slice(1).map(([k, v]) => ({ label: t(`b_${k}`), value: v })), { label: t("b_end"), value: x.year, whole: true }];
  const cap = S.cap;
  $("view-budget").innerHTML = `<h1 class="view-title">${esc(t("buTitle", { y: A.yearName() }))}</h1>
    <div class="s-kpis is-six">${kpi(A, t("kpYear"), A.M(x.year), A.E(x.year), true)}${kpi(A, t("kpVs"), A.signed(vs), t("kpVsSub", { x: A.M(x.today) }))}${kpi(A, t("kpNext"), A.signed(x.next - x.year), t("kpNextSub"))}
      ${kpi(A, t("kpHeads"), A.n(x.heads), t("kpHeadsSub", { n: A.n(x.startHeads) }))}${kpi(A, t("kpFte"), A.n(x.fte, 1))}${kpi(A, t("kpRecruit"), A.M(x.recruiting))}</div>
    <div class="s-card"><p class="say" id="say">${esc(sentence(A, x))}</p>
      <div class="row cap ${cap ? "" : "no-print"}"><div class="s-field"><label for="cap">${esc(t("cap"))}</label><span class="unit"><input type="number" id="cap" min="0" step="1000" value="${cap ?? ""}"><span>€</span></span><small>${esc(t("capSub"))}</small></div>
      ${cap ? `<p class="s-pill is-${x.year > cap ? "high" : "ok"}" role="status" id="cap-say">${esc(t(x.year > cap ? "capOver" : "capLeft", { x: A.E(Math.abs(cap - x.year)) }))}</p>` : ""}</div></div>
    <div class="split"><div class="s-card"><h2>${esc(t("chMonths"))}</h2>${chart}${budget ? legend(A, [["forecast", t("lgForecast")], ["budget", t("lgBudget")]]) : ""}</div>
      <div class="s-card"><h2>${esc(t("chBridge"))}</h2>${waterfall({ steps, fmt: A.M, signed: (v) => A.signed(v), title: t("chBridge"), esc })}<p class="note">${esc(t("chBridgeNote"))}</p></div></div>
    <div class="s-card"><h2>${esc(t("tbDept"))}</h2>${table(A, [...A.sumBy(x.res, "department")], t("department"))}
      ${A.sumBy(x.res, "country").size > 1 ? `<h3>${esc(t("tbCountry"))}</h3>${table(A, [...A.sumBy(x.res, "country")].map(([c, v]) => [A.country(c), v]), t("country"))}` : ""}</div>
    <div class="s-card no-print"><h2>${esc(t(ap ? "reapprove" : "approve"))}</h2><p class="s-sub">${esc(ap ? t("approved", { d: A.date(ap.date), x: A.E(ap.total), s: ap.scenario }) : t("approveSub"))}</p>
      <button type="button" class="s-btn ${ap ? "" : "is-primary"}" id="approve">${esc(t(ap ? "reapprove" : "approve"))}</button></div>`;
  $("cap").addEventListener("change", (e) => { S.cap = +e.target.value > 0 ? +e.target.value : null; A.changed(); A.render(); $("cap").focus(); });
  $("approve").addEventListener("click", () => {
    if (ap && !confirm(t("reapproveAsk", { x: A.E(ap.total), y: A.E(x.year) }))) return;
    A.approve(); A.changed(); A.render(); $("approve").focus();
  });
}
export const legend = (A, items) => `<div class="legend">${items.map(([k, label]) => `<span><i ${k === "budget" ? 'class="ln is-1" style="color:var(--ink-2)"' : `style="background:var(--${k})"`}></i>${A.esc(label)}</span>`).join("")}</div>`;
