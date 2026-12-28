// The budget in a few figures, for the page that shows the company across all the HR tools
// (https://d0m3n1c0x.github.io/staff/). app.js starts from the same settings and reads the list in the same way, so the
// figures here are the ones the tool shows when it opens the same list. No page and no text.
//
//   summary(list, { cfg, now }) -> { start, cost, today, heads, fte, departments, countries, leftOut, unpriced }
//   list: as shelf.open() returns it. cfg: tool.json, fetched when missing. The budget is for staff as they are today:
//   no raises, no hires, and only the contract ends in the list.
import { byMonth, run, total } from "./plan.js";
import { view } from "./shelf/shelf.js";
import { readStaff } from "./staff.js";

export const KEYS = ["employee_id", "country", "department", "role", "level", "fte", "base_salary", "bonus", "other_costs", "hire_date", "contract_end"];
export const SHARED = ["multiplier", "paid", "country", "pln", "eurPln", "own", "flat"];
const copy = (x) => JSON.parse(JSON.stringify(x));

export const emptyPlan = (cfg, name = "") => ({ name, raises: [], hires: [], changes: {}, freeze: 0,
  turnover: { rate: cfg.client.turnover, rates: {}, replace: cfg.client.replace, lag: cfg.client.lag } });
export function settings(cfg, now = new Date()) {
  const year = now.getFullYear() + (now.getMonth() >= 6 ? 1 : 0);
  return { start: [year, 1], snapshot: 0, multiplier: 1, paid: false, country: "IT", pln: false, eurPln: cfg.rules[2026].EUR_PLN, itCap: false, bonusFollows: true,
    own: {}, flat: {}, costPerHire: { ...cfg.client.cost_per_hire } };
}
// The answers given once for all the tools take the place of this tool's own.
export function answered(s, answers) {
  for (const k of SHARED) if (answers[k] !== undefined && !(k === "eurPln" && !(answers[k] > 0))) s[k] = copy(answers[k]);
  return s;
}
export const read = (file, mapping, s, exclude = []) => readStaff(file, mapping, { country: s.country, multiplier: s.multiplier, paid: s.paid, eurPln: s.pln ? s.eurPln : 0, flat: s.flat, exclude: new Set(exclude) });
export function yearOf(s, cfg) {
  const own = { ...s.own, FLAT: s.flat, EUR_PLN: s.eurPln };
  if (s.itCap) own.IT_CAP = cfg.it_cap;
  return { start: s.start, snapshot: s.snapshot, overrides: own, cost_per_hire: s.costPerHire, bonus_follows: s.bonusFollows };
}

export async function summary(list, { cfg, now } = {}) {
  cfg ??= await fetch(new URL("./tool.json", import.meta.url)).then((r) => r.json());
  const v = view(list, { keys: KEYS, others: false }), s = answered(settings(cfg, now), v.answers);
  const staff = read(v.table, v.mapping, s), result = run(staff.people, emptyPlan(cfg), yearOf(s, cfg), cfg.rules);
  const by = (k) => {
    const out = new Map();
    for (const c of result.cells) out.set(c[k], (out.get(c[k]) ?? 0) + c.months.reduce((x, m) => x + m.cost, 0));
    return [...out].map(([name, cost]) => ({ name, cost })).sort((a, b) => b.cost - a.cost || (a.name < b.name ? -1 : 1));
  };
  return { start: s.start, cost: total(result), today: staff.people.length, heads: byMonth(result, "heads")[11], fte: total(result, "fte") / 12, departments: by("department"), countries: by("country"),
    leftOut: staff.bad.length, unpriced: staff.issues.filter((x) => x.code === "flatMissing").map((x) => x.detail) };
}
