// Section 2: single people. A new salary or a last day changes the scenario in use, never the file.
const state = { q: "", show: "all", shown: 50 };
const plain = (s) => String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");

export function costOf(A, p, sc = A.plan()) {
  return A.runWith(sc, ["dates", "raises"], [p]).cells.reduce((s, c) => s + c.months.reduce((x, m) => x + m.cost, 0), 0);
}
export const monthOptions = (A, value, from = A.S.settings.snapshot + 1) => Array.from({ length: 12 - from + 1 }, (_, k) => k + from)
  .map((k) => `<option value="${k}" ${k === value ? "selected" : ""}>${A.esc(A.month(k))}</option>`).join("");

function found(A) {
  const last = A.iso(12, true), changes = A.plan().changes, words = plain(state.q).split(/\s+/).filter(Boolean), [country, department] = [state.country, state.department];
  return A.staff.people.filter((p) => (!country || p.country === country) && (!department || p.department === department)
    && (state.show === "all" || state.show === "changed" ? state.show === "all" || changes[p.id] : p.end && p.end <= last && p.end >= A.iso(1))
    && (!words.length || words.every((w) => plain(`${p.id} ${p.role} ${p.level}`).includes(w))));
}

export function render(A) {
  const { t, esc, $ } = A, all = A.staff.people, x = A.calc();
  if (state.country && !all.some((p) => p.country === state.country)) state.country = "";
  if (state.department && !all.some((p) => p.department === state.department)) state.department = "";
  const pick = (id, label, list, value) => `<div class="s-field"><label for="${id}">${esc(label)}</label><select id="${id}">${list.map(([v, l]) => `<option value="${esc(v)}" ${v === (value ?? "") ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>`;
  $("view-people").innerHTML = `<div class="s-card"><h2>${esc(t("peTitle"))}</h2><p class="s-sub">${esc(t("peSub", { n: A.n(x.startHeads), fte: A.n(x.startFte, 1), s: A.plan().name }))}</p>
    <div class="row"><div class="s-field"><label for="p-q">${esc(t("peSearch"))}</label><input type="search" id="p-q" value="${esc(state.q)}" autocomplete="off"></div>
    ${pick("p-country", t("country"), [["", t("all")], ...[...new Set(all.map((p) => p.country))].sort().map((c) => [c, A.country(c)])], state.country)}
    ${pick("p-department", t("department"), [["", t("all")], ...[...new Set(all.map((p) => p.department))].sort().map((d) => [d, d])], state.department)}
    ${pick("p-show", t("peFilter"), [["all", t("peAll")], ["changed", t("peChanged")], ["ending", t("peEnding")]], state.show)}</div>
    <div id="p-list"></div></div>`;
  const again = () => { state.shown = 50; list(A); };
  $("p-q").addEventListener("input", (e) => { state.q = e.target.value; again(); });
  for (const k of ["country", "department", "show"]) $(`p-${k}`).addEventListener("change", (e) => { state[k] = e.target.value; again(); });
  list(A);
}

function list(A) {
  const { t, esc, $ } = A, sc = A.plan(), hit = found(A), some = hit.slice(0, state.shown), snap = A.S.settings.snapshot;
  const effect = Object.keys(sc.changes).length ? A.calc().year - A.runTotal({ ...sc, changes: {} }) : 0;
  const row = (p) => {
    const c = sc.changes[p.id] || {}, notes = [p.role, p.level, A.country(p.country), p.department].filter(Boolean).join(" · ");
    const dates = [p.start > A.iso(1) ? t("peStarts", { d: A.date(p.start) }) : "", p.end && p.end <= A.iso(12, true) ? t("peEnds", { d: A.date(p.end) }) : ""].filter(Boolean).join(", ");
    const who = esc(p.id);
    return `<tr data-id="${who}"><td class="l" data-l="${esc(t("pePerson"))}"><span><b>${who}</b><small>${esc(notes)}</small>${dates ? `<small>${esc(dates)}</small>` : ""}</span></td>
      <td data-l="${esc(t("peSalary"))}"><span>${A.E(p.base)}${p.fte === 1 ? "" : `<small>${A.pct(p.fte, 0)}</small>`}</span></td>
      <td data-l="${esc(t("peNew"))}"><input type="number" class="num" data-f="salary" min="1" step="100" value="${c.salary ?? ""}" aria-label="${esc(t("peNew"))}, ${who}"></td>
      <td data-l="${esc(t("from"))}"><select data-f="month" aria-label="${esc(t("from"))}, ${who}" ${c.salary ? "" : "disabled"}>${monthOptions(A, c.month ?? snap + 1)}</select></td>
      <td data-l="${esc(t("peLast"))}"><span><input type="date" data-f="end" min="${A.iso(snap + 1)}" max="${A.iso(12, true)}" value="${c.end && c.end !== "stay" ? c.end : ""}" aria-label="${esc(t("peLast"))}, ${who}">${p.end && p.end <= A.iso(12, true) ? `<label class="stay"><input type="checkbox" data-f="stay" ${c.end === "stay" ? "checked" : ""}> ${esc(t("peStay"))}</label>` : ""}</span></td>
      <td data-l="${esc(t("peYear"))}"><b>${A.E(costOf(A, p))}</b></td>
      <td>${sc.changes[p.id] ? `<button type="button" class="s-btn is-link" data-undo aria-label="${esc(t("peUndo"))}, ${who}">${esc(t("peUndo"))}</button>` : ""}</td></tr>`;
  };
  $("p-list").innerHTML = `${effect ? `<p class="warn" role="status">${esc(t("peTotal", { x: A.signed(effect, A.E) }))}</p>` : ""}
    ${hit.length ? `<p class="note">${esc(t("peShown", { a: A.n(some.length), b: A.n(hit.length) }))}</p><div class="s-table-wrap"><table class="s-table cards"><tr><th class="l">${esc(t("pePerson"))}</th><th>${esc(t("peSalary"))}</th><th>${esc(t("peNew"))}</th><th>${esc(t("from"))}</th><th>${esc(t("peLast"))}</th><th>${esc(t("peYear"))}</th><th></th></tr>${some.map(row).join("")}</table></div>
    ${hit.length > some.length ? `<button type="button" class="s-btn" id="p-more">${esc(t("more"))}</button>` : ""}` : `<p>${esc(t("peNobody"))}</p>`}`;
  $("p-more")?.addEventListener("click", () => { state.shown += 100; list(A); });
  $("p-list").querySelectorAll("tr[data-id]").forEach((tr) => {
    const id = tr.dataset.id, get = (f) => tr.querySelector(`[data-f="${f}"]`);
    tr.querySelector("[data-undo]")?.addEventListener("click", () => { delete sc.changes[id]; done(A, id, "salary"); });
    tr.addEventListener("change", (e) => {
      const c = { ...sc.changes[id] }, f = e.target.dataset.f, pay = +get("salary").value;
      if (pay > 0) Object.assign(c, { salary: pay, month: +get("month").value }); else { delete c.salary; delete c.month; }
      if (f === "end") { const d = e.target.value; if (d && d >= A.iso(snap + 1) && d <= A.iso(12, true)) c.end = d; else delete c.end; }
      if (f === "stay") { if (e.target.checked) c.end = "stay"; else delete c.end; }
      if (Object.keys(c).length) sc.changes[id] = c; else delete sc.changes[id];
      done(A, id, f);
    });
  });
}
function done(A, id, f) { A.changed(); list(A); document.querySelector(`#p-list tr[data-id="${CSS.escape(id)}"] [data-f="${f}"]`)?.focus(); }
