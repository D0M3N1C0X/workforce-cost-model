// Recomputes with web/plan.js every case staff_plan.py computed, and exits with 1 at the first difference.
import { readFileSync } from "node:fs";
import { run, bridge, withActuals, total } from "../../web/plan.js";

const V = JSON.parse(readFileSync(new URL("../fixtures/plan_vectors.json", import.meta.url)));
const FIELDS = ["cost", "fte", "heads", "left", "hired", "recruiting"];
let checks = 0, failures = 0;
const expect = (ok, what) => { checks++; if (!ok) { failures++; if (failures <= 20) console.error("difference:", what); } };
const close = (a, b) => typeof a === "number" && Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b)) / 1000;

V.cases.forEach(({ people, plan, year, actuals, expect: e }, n) => {
  const r = run(people, plan, year, V.rules);
  expect(r.cells.length === e.cells.length, `case ${n}: ${r.cells.length} cells vs ${e.cells.length}`);
  e.cells.forEach(([country, department, months], i) => {
    const c = r.cells[i] || { months: [] };
    expect(c.country === country && c.department === department, `case ${n} cell ${i} key`);
    months.forEach((want, m) => FIELDS.forEach((f, k) => expect(close(c.months[m]?.[f], want[k]), `case ${n} ${country} ${department} m${m + 1} ${f}: ${c.months[m]?.[f]} vs ${want[k]}`)));
  });
  const o = withActuals(r, actuals);
  expect(o.closed === e.outlook.closed, `case ${n} closed ${o.closed} vs ${e.outlook.closed}`);
  for (const [d, row] of Object.entries(e.outlook.rows)) row.forEach((v, m) => expect(close(o.rows[d]?.[m], v), `case ${n} outlook ${d} m${m + 1}`));
  const b = bridge(people, plan, year, V.rules);
  e.bridge.forEach(([k, v], i) => expect(b[i][0] === k && Math.abs(b[i][1] - v) < 1e-4, `case ${n} bridge ${k}: ${b[i][1]} vs ${v}`));
  expect(Math.abs(b.reduce((s, [, v]) => s + v, 0) - total(r)) < 1e-4, `case ${n}: the bridge does not add up`);
});
console.log(`${checks - failures} of ${checks} values agree with staff_plan.py in ${V.cases.length} employers`);
process.exit(failures ? 1 : 0);
