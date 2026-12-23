// Section 6: up to four plans side by side.
import { lines } from "../charts.js";
import { axis } from "./budget.js";

export function render(A) {
  const { t, esc, $, S } = A, all = S.scenarios.map((s) => ({ s, x: A.calc(s) })), first = all[0].x;
  const row = (label, get, cls = "") => `<tr class="${cls}"><td class="l">${esc(label)}</td>${all.map((c, i) => `<td>${esc(get(c.x, i))}</td>`).join("")}</tr>`;
  $("view-scenarios").innerHTML = `<div class="s-card"><h2>${esc(t("scTitle"))}</h2><p class="s-sub">${esc(t("scSub"))}</p>
    <div class="scs">${all.map(({ s, x }, i) => `<div class="sc${i === S.current ? " is-on" : ""}"><i style="background:var(--s${i + 1})"></i><div class="s-field"><label for="sc-${i}">${esc(t("scName"))}</label><input id="sc-${i}" data-name="${i}" maxlength="40" value="${esc(s.name)}"></div>
      <p class="v">${esc(A.M(x.year))}</p><div class="s-actions">${i === S.current ? `<span class="s-pill is-ok">${esc(t("scActive"))}</span>` : `<button type="button" class="s-btn is-small" data-use="${i}">${esc(t("scUse"))}</button>`}
      ${all.length > 1 ? `<button type="button" class="s-btn is-link" data-drop="${i}" aria-label="${esc(t("remove"))}: ${esc(s.name)}">${esc(t("remove"))}</button>` : ""}</div></div>`).join("")}</div>
    ${all.length < 4 ? `<div class="s-actions"><button type="button" class="s-btn" id="sc-copy">${esc(t("scCopy", { s: A.plan().name }))}</button></div>` : ""}</div>
    ${all.length > 1 ? `<div class="s-card"><h2>${esc(t("scChart"))}</h2>${lines({ labels: A.axisMonths(), series: all.map(({ s, x }) => ({ name: s.name, values: x.months })), fmt: axis(A), title: t("scChart"), esc })}
      <div class="legend">${all.map(({ s }, i) => `<span><i class="ln is-${i}" style="color:var(--s${i + 1})"></i>${esc(s.name)}</span>`).join("")}</div></div>` : ""}
    <div class="s-card"><div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th>${all.map(({ s }) => `<th>${esc(s.name)}</th>`).join("")}</tr>
      ${row(t("kpYear"), (x) => A.E(x.year), "tot")}${all.length > 1 ? row(t("scDiff", { s: S.scenarios[0].name }), (x, i) => (i ? A.signed(x.year - first.year, A.E) : "–")) : ""}${row(t("kpVs"), (x) => A.signed(x.year - x.today, A.E))}
      ${["raises", "hires", "turnover"].map((k) => row(t(`b_${k}`), (x) => A.signed(x.steps.find(([n]) => n === k)[1], A.E))).join("")}
      ${row(t("kpHeads"), (x) => A.n(x.heads))}${row(t("kpFte"), (x) => A.n(x.fte, 1))}${row(t("kpNext"), (x) => A.signed(x.next - x.year, A.E))}${row(t("kpRecruit"), (x) => A.E(x.recruiting))}
      ${Array.from({ length: 12 }, (_, m) => row(A.month(m + 1, "long"), (x) => A.E(x.months[m]))).join("")}</table></div></div>`;
  $("sc-copy")?.addEventListener("click", () => {
    let name = t("scCopyName", { s: A.plan().name }).slice(0, 40);
    for (let k = 2; S.scenarios.some((s) => s.name === name); k++) name = `${t("scCopyName", { s: A.plan().name }).slice(0, 36)} ${k}`;
    S.scenarios.push({ ...A.copy(A.plan()), name }); S.current = S.scenarios.length - 1; A.changed(); A.render(); $(`sc-${S.current}`).focus();
  });
  document.querySelectorAll("[data-use]").forEach((b) => b.addEventListener("click", () => { S.current = +b.dataset.use; A.changed(); A.render(); }));
  document.querySelectorAll("[data-drop]").forEach((b) => b.addEventListener("click", () => { const i = +b.dataset.drop; S.scenarios.splice(i, 1); if (S.current >= i && S.current) S.current--; A.changed(); A.render(); }));
  document.querySelectorAll("[data-name]").forEach((x) => x.addEventListener("change", () => { const i = +x.dataset.name; S.scenarios[i].name = x.value.trim() || `${t("scenario")} ${i + 1}`; A.changed(); A.render(); }));
}
