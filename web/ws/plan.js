// Section 3: raises, hires and the leavers nobody can name yet.
import { monthOptions } from "./people.js";

const opt = (A, list, value) => list.map(([v, l]) => `<option value="${A.esc(v)}" ${v === value ? "selected" : ""}>${A.esc(l)}</option>`).join("");
const levels = (A) => [...new Set(A.staff.people.map((p) => p.level))].filter(Boolean).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
const months = (A, v) => monthOptions(A, v, 1);
const share = (x) => Math.round(x * 1e4) / 100;

export function render(A) {
  const { t, esc, $ } = A, sc = A.plan(), T = sc.turnover, snap = A.S.settings.snapshot;
  const countries = A.countries().map((c) => [c, A.country(c)]), deps = A.departments().map((d) => [d, d]), lev = levels(A).map((l) => [l, l]), all = ["", t("all")];
  const l = (k) => `data-l="${esc(t(k))}"`, name = (k, i) => `aria-label="${esc(t(k))}, ${i + 1}"`;
  const raises = sc.raises.map((r, i) => `<tr data-k="raises" data-i="${i}" class="${r.on ? "" : "is-off"}">
    <td ${l("on")}><input type="checkbox" data-f="on" ${r.on ? "checked" : ""} ${name("on", i)}></td>
    <td class="l" ${l("country")}><select data-f="country" ${name("country", i)}>${opt(A, [all, ...countries], r.country)}</select></td>
    <td class="l" ${l("department")}><select data-f="department" ${name("department", i)}>${opt(A, [all, ...deps], r.department)}</select></td>
    ${lev.length ? `<td class="l" ${l("f_level")}><select data-f="level" ${name("f_level", i)}>${opt(A, [all, ...lev], r.level)}</select></td>` : ""}
    <td ${l("rHow")}><input type="number" class="tiny2" data-f="value" step="${r.kind === "pct" ? 0.1 : 50}" min="0" value="${r.kind === "pct" ? share(r.value) : r.value}" ${name("rHow", i)}></td>
    <td class="l" data-l=""><select data-f="kind" ${name("rHow", i)}>${opt(A, [["pct", t("rPct")], ["eur", t("rEur")]], r.kind)}</select></td>
    <td class="l" ${l("from")}><select data-f="month" ${name("from", i)}>${months(A, r.month)}</select></td>
    <td ${l("inYear")} data-out="year"></td><td ${l("fullYear")} data-out="full"></td>
    <td><button type="button" class="s-btn is-link" data-del aria-label="${esc(t("remove"))}, ${i + 1}" title="${esc(t("remove"))}">✕</button></td></tr>`).join("");
  const known = (list, v) => (list.some(([x]) => x === v) ? list : [...list, [v, A.country(v)]]);
  const hires = sc.hires.map((h, i) => `<tr data-k="hires" data-i="${i}" class="${h.on ? "" : "is-off"}">
    <td ${l("on")}><input type="checkbox" data-f="on" ${h.on ? "checked" : ""} ${name("on", i)}></td>
    <td class="l" ${l("role")}><input type="text" data-f="role" maxlength="60" value="${esc(h.role)}" ${name("role", i)}></td>
    <td class="l" ${l("country")}><select data-f="country" ${name("country", i)}>${opt(A, known(["IT", "PL", "DE", "ES"].map((c) => [c, A.country(c)]).concat(countries.filter(([c]) => !["IT", "PL", "DE", "ES"].includes(c))), h.country), h.country)}</select></td>
    <td class="l" ${l("department")}><input type="text" data-f="department" list="dep-list" maxlength="60" value="${esc(h.department)}" ${name("department", i)}></td>
    <td ${l("people")}><input type="number" class="tiny" data-f="count" min="1" step="1" value="${h.count}" ${name("people", i)}></td>
    <td ${l("fte")}><input type="number" class="tiny" data-f="fte" min="0.05" max="1" step="0.05" value="${h.fte}" ${name("fte", i)}></td>
    <td ${l("salary")}><input type="number" data-f="base" min="0" step="100" value="${h.base}" ${name("salary", i)}></td>
    <td ${l("bonus")}><input type="number" class="tiny2" data-f="bonus" min="0" step="100" value="${h.bonus}" ${name("bonus", i)}></td>
    <td class="l" ${l("from")}><select data-f="month" ${name("from", i)}>${months(A, h.month)}</select></td>
    <td ${l("inYear")} data-out="year"></td><td ${l("fullYear")} data-out="full"></td>
    <td><button type="button" class="s-btn is-link" data-del aria-label="${esc(t("remove"))}, ${i + 1}" title="${esc(t("remove"))}">✕</button></td></tr>`).join("");
  const head = (...k) => `<tr>${k.map(([key, left]) => `<th${left ? ' class="l"' : ""}>${key ? esc(t(key)) : ""}</th>`).join("")}</tr>`;
  const num = (id, label, value, unit, extra, sub = "") => `<div class="s-field"><label for="${id}">${esc(t(label))}</label><span class="unit"><input type="number" id="${id}" value="${value}" ${extra}><span>${unit}</span></span>${sub ? `<small>${esc(t(sub))}</small>` : ""}</div>`;
  $("view-plan").innerHTML = `<datalist id="dep-list">${deps.map(([d]) => `<option value="${esc(d)}">`).join("")}</datalist><p id="pl-note" class="warn" hidden></p>
    <div class="s-card"><h2>${esc(t("raises"))}</h2><p class="s-sub">${esc(t("raisesSub"))}</p>
      ${raises ? `<div class="s-table-wrap"><table class="s-table cards edit">${head(["on"], ["country", 1], ["department", 1], ...(lev.length ? [["f_level", 1]] : []), ["rHow"], [""], ["from", 1], ["inYear"], ["fullYear"], [""])}${raises}</table></div>` : `<p class="note">${esc(t("noRaises"))}</p>`}
      <div class="s-actions"><button type="button" class="s-btn" id="add-raise">${esc(t("addRaise"))}</button></div></div>
    <div class="s-card"><h2>${esc(t("hires"))}</h2><p class="s-sub">${esc(t("hiresSub"))}</p>
      ${hires ? `<div class="s-table-wrap"><table class="s-table cards edit" id="hires">${head(["on"], ["role", 1], ["country", 1], ["department", 1], ["people"], ["fte"], ["salary"], ["bonus"], ["from", 1], ["inYear"], ["fullYear"], [""])}${hires}<tr class="tot"><td></td><td class="l">${esc(t("total"))}</td><td></td><td></td><td id="h-n"></td><td></td><td></td><td></td><td></td><td id="h-year"></td><td id="h-full"></td><td></td></tr></table></div>` : `<p class="note">${esc(t("noHires"))}</p>`}
      <div class="s-actions"><button type="button" class="s-btn" id="add-hire">${esc(t("addHire"))}</button></div></div>
    <div class="s-card"><h2>${esc(t("leavers"))}</h2><p class="s-sub">${esc(t("leaversSub"))}</p><div class="s-fields">
      ${num("t-rate", "lRate", share(T.rate), "%", 'min="0" max="100" step="0.5"')}${num("t-replace", "lReplace", share(T.replace), "%", 'min="0" max="100" step="5"')}${num("t-lag", "lLag", T.lag, "", 'min="0" max="11" step="1"')}
      <div class="s-field"><label for="t-freeze">${esc(t("lFreeze"))}</label><select id="t-freeze"><option value="0">${esc(t("none"))}</option>${monthOptions(A, sc.freeze, Math.min(12, snap + 1))}</select><small>${esc(t("lFreezeSub"))}</small></div></div>
      <details class="more" ${Object.keys(T.rates).length ? "open" : ""}><summary>${esc(t("lByDept"))}</summary><div class="s-fields">${deps.map(([d], i) => `<div class="s-field"><label for="tr-${i}">${esc(d)}</label><span class="unit"><input type="number" id="tr-${i}" data-dep="${esc(d)}" min="0" max="100" step="0.5" value="${T.rates[d] === undefined ? "" : share(T.rates[d])}" placeholder="${esc(t("lBlank", { x: A.pct(T.rate) }))}"><span>%</span></span></div>`).join("")}</div></details></div>
    <div class="run"><button type="button" class="s-btn is-primary" id="pl-go">${esc(t("go"))}</button></div>`;
  wire(A);
  figures(A);
}

// The amounts beside each line, refreshed without touching the fields being typed in.
function figures(A) {
  const { t, $ } = A, sc = A.plan(), snap = A.S.settings.snapshot, late = (m) => m <= snap, cut = (h) => sc.freeze > 0 && h.month >= sc.freeze;
  const sum = { n: 0, year: 0, full: 0 }, set = (k, i, y, f) => { const tr = document.querySelector(`tr[data-k="${k}"][data-i="${i}"]`); tr.querySelector('[data-out="year"]').textContent = y === null ? "–" : A.E(y); tr.querySelector('[data-out="full"]').textContent = f === null ? "–" : A.E(f); };
  let before = A.runWith({ ...sc, raises: [] }, ["dates", "raises"]);
  const order = sc.raises.map((r, i) => [r, i]).sort((a, b) => a[0].month - b[0].month || a[1] - b[1]), used = [];
  for (const [r, i] of order) {
    if (!r.on || late(r.month)) { set("raises", i, null, null); continue; }
    used.push(r);
    const after = A.runWith({ ...sc, raises: used }, ["dates", "raises"]), last = (x) => x.cells.reduce((s, c) => s + c.months[11].cost, 0) * 12;
    set("raises", i, A.total(after) - A.total(before), last(after) - last(before));
    before = after;
  }
  sc.hires.forEach((h, i) => {
    if (!h.on || late(h.month) || cut(h)) { set("hires", i, null, null); return; }
    const x = A.oneHire(h), y = A.total(A.runWith({ ...sc, hires: [h] }, ["hires"], []));
    set("hires", i, y, (x.gross + x.on) * h.count);
    sum.n += h.count; sum.year += y; sum.full += (x.gross + x.on) * h.count;
    document.querySelector(`tr[data-k="hires"][data-i="${i}"] [data-out="full"]`).title = t("oneCost", { x: A.E(x.gross + x.on), g: A.E(x.gross), o: A.E(x.on) });
  });
  if (sc.hires.length) { $("h-n").textContent = A.n(sum.n); $("h-year").textContent = A.E(sum.year); $("h-full").textContent = A.E(sum.full); }
  const notes = [snap && [...sc.raises, ...sc.hires].some((x) => x.on && late(x.month)) ? t("planIgnored", { m: A.month(snap, "long") }) : "", sc.hires.some((h) => h.on && cut(h)) ? t("planFrozen", { m: A.month(sc.freeze, "long") }) : ""].filter(Boolean);
  $("pl-note").textContent = notes.join(" ");
  $("pl-note").hidden = !notes.length;
}

function wire(A) {
  const { $ } = A, sc = A.plan(), first = Math.min(12, A.S.settings.snapshot + 1);
  const again = (focus) => { A.changed(); A.render(); if (focus) document.querySelector(focus)?.focus(); };
  $("add-raise").addEventListener("click", () => { sc.raises.push({ on: true, country: "", department: "", level: "", kind: "pct", value: 0.03, month: first }); again(`tr[data-k="raises"][data-i="${sc.raises.length - 1}"] [data-f="value"]`); });
  $("add-hire").addEventListener("click", () => {
    const c = A.countries()[0] || "IT", d = A.departments()[0] || "—", same = A.staff.people.filter((p) => p.country === c && p.department === d).map((p) => p.base).sort((a, b) => a - b);
    sc.hires.push({ on: true, country: c, department: d, role: "", count: 1, fte: 1, base: Math.round((same[same.length >> 1] || 30000) / 100) * 100, bonus: 0, month: first });
    again(`tr[data-k="hires"][data-i="${sc.hires.length - 1}"] [data-f="role"]`);
  });
  document.querySelectorAll("#view-plan tr[data-k]").forEach((tr) => {
    const list = sc[tr.dataset.k], i = +tr.dataset.i, x = list[i];
    tr.querySelector("[data-del]").addEventListener("click", () => { list.splice(i, 1); again(`#add-${tr.dataset.k === "raises" ? "raise" : "hire"}`); });
    tr.addEventListener("change", (e) => {
      const f = e.target.dataset.f, v = e.target.value;
      if (f === "on") { x.on = e.target.checked; tr.classList.toggle("is-off", !x.on); }
      else if (f === "month") x.month = +v;
      else if (f === "kind") { x.kind = v; x.value = v === "pct" ? 0.03 : 600; again(`tr[data-k="raises"][data-i="${i}"] [data-f="value"]`); return; }
      else if (f === "value") { const n = Math.max(0, +v || 0); x.value = x.kind === "pct" ? n / 100 : n; e.target.value = n; }
      else if (f === "count") { x.count = Math.max(1, Math.round(+v || 1)); e.target.value = x.count; }
      else if (f === "fte") { x.fte = Math.min(1, Math.max(0.05, +v || 1)); e.target.value = x.fte; }
      else if (f === "base" || f === "bonus") { x[f] = Math.max(0, +v || 0); e.target.value = x[f]; }
      else x[f] = v.trim() || (f === "department" ? "—" : "");
      if (f === "country" && tr.dataset.k === "hires" && !["IT", "PL", "DE", "ES"].includes(v) && !(A.S.settings.flat[v] >= 0)) x.country = A.countries()[0];
      A.changed();
      figures(A);
    });
  });
  const T = sc.turnover, field = (id, fn) => $(id).addEventListener("change", (e) => { fn(e.target); A.changed(); figures(A); });
  const part = (el) => { const n = Math.min(100, Math.max(0, +el.value || 0)); el.value = n; return n / 100; };
  field("t-rate", (el) => { T.rate = part(el); document.querySelectorAll("[data-dep]").forEach((x) => { x.placeholder = A.t("lBlank", { x: A.pct(T.rate) }); }); });
  field("t-replace", (el) => { T.replace = part(el); });
  field("t-lag", (el) => { T.lag = Math.min(11, Math.max(0, Math.round(+el.value || 0))); el.value = T.lag; });
  field("t-freeze", (el) => { sc.freeze = +el.value; });
  document.querySelectorAll("[data-dep]").forEach((x) => x.addEventListener("change", () => { if (x.value === "") delete T.rates[x.dataset.dep]; else T.rates[x.dataset.dep] = part(x); A.changed(); }));
  $("pl-go").addEventListener("click", () => A.go("budget"));
}
