// Reads staff lists and actuals the way employers export them, and checks what the tool understands.
import assert from "node:assert/strict";
import { decodeText, parseCsv } from "../../web/design/table.js";
import { countryOf, readActuals, readStaff } from "../../web/staff.js";

const how = { country: "IT", multiplier: 1, paid: false, eurPln: 0, flat: {}, exclude: new Set() };
const all = { employee_id: "id", country: "country", department: "dep", fte: "fte", base_salary: "pay", bonus: "bonus", hire_date: "from", contract_end: "to" };
const file = (rows, more = {}) => ({ headers: Object.values(all), rows: rows.map((r, i) => ({ id: `E${i}`, country: "IT", dep: "Sales", fte: "1", pay: "30000", bonus: "", from: "", to: "", ...r })), ...more });
const codes = (r) => r.issues.map((i) => i.code);
let n = 0;
const test = (name, fn) => { try { fn(); n++; } catch (e) { console.error(`failed: ${name}\n${e.message}`); process.exitCode = 1; } };

test("pay and part-time as Italians, Poles and Americans write them, each column on its own", () => {
  const read = (rows, decimalComma) => { const r = readStaff(file(rows, { decimalComma }), all, how); assert.deepEqual(codes(r).filter((c) => c === "notNumber" || c === "badFte"), []); return r.people.map((p) => [p.base, p.fte]); };
  assert.deepEqual(read([{ pay: "32.500,50 €", fte: "0,8" }, { pay: "32 500,50 zł", fte: "100%" }], true), [[32500.5, 0.8], [32500.5, 1]]);
  assert.deepEqual(read([{ pay: "32,500.50" }, { pay: "1'200.5" }], false), [[32500.5, 1], [1200.5, 1]]);
  assert.deepEqual(read([{ pay: "32.500,50", fte: "0.8" }, { pay: "30.000", fte: "1.000" }], true), [[32500.5, 0.8], [30000, 1]], "a share written with a point in a file with commas");
  assert.ok(codes(readStaff(file([{ pay: "n/a" }]), all, how)).includes("notNumber"));
});
test("countries in several languages", () => assert.deepEqual(["Italia", "PL", "Deutschland", "España", "France"].map(countryOf), ["IT", "PL", "DE", "ES", "France"]));
test("dates: the day comes first unless the column says otherwise", () => {
  const starts = (...from) => readStaff(file(from.map((x) => ({ from: x }))), all, how).people.map((p) => p.start);
  assert.deepEqual(starts("03/04/2027"), ["2027-04-03"]);
  assert.deepEqual(starts("03/14/2027", "03/04/2027"), ["2027-03-14", "2027-03-04"]);
  assert.deepEqual(starts("31.12.9999", "2027-06-30 00:00:00", "1 marzo 2027"), [null, "2027-06-30", "2027-03-01"]);
  assert.ok(codes(readStaff(file([{ from: "31/02/2027" }]), all, how)).includes("badDate"));
});
test("a clean file", () => {
  const r = readStaff(file([{}, { fte: "80", country: "Polska" }]), all, how);
  assert.deepEqual(codes(r), []);
  assert.deepEqual(r.people.map((p) => [p.country, p.fte, p.base]), [["IT", 1, 30000], ["PL", 0.8, 30000]]);
});
test("monthly pay, 14 payments, part-timers at what they are paid", () => {
  const r = readStaff(file([{ pay: "1000", fte: "0.5" }]), all, { ...how, multiplier: 14, paid: true });
  assert.equal(r.people[0].base, 28000);
});
test("zloty convert Polish rows only", () => {
  const r = readStaff(file([{ pay: "85136", country: "PL", bonus: "4256.8" }, {}]), all, { ...how, eurPln: 4.2568 });
  assert.ok(Math.abs(r.people[0].base - 20000) < 1e-6 && Math.abs(r.people[0].bonus - 1000) < 1e-6 && r.people[1].base === 30000);
});
test("every stopping error in one pass, with its row, and going on without them", () => {
  const f = file([{}, { pay: "abc" }, { pay: "" }, { fte: "x" }, { from: "2027-05-01", to: "2027-01-01" }, { to: "32/13/2027" }, { country: "" }, { id: "E0" }]);
  const r = readStaff(f, all, how);
  for (const c of ["notNumber", "noPay", "badFte", "endBeforeStart", "badDate", "noCountry", "doubleId"]) assert.ok(codes(r).includes(c), c);
  assert.deepEqual([...r.bad].sort(), [3, 4, 5, 6, 7, 8, 9]);
  const again = readStaff(f, all, { ...how, exclude: new Set(r.bad) });
  assert.equal(again.people.length, 1);
  assert.deepEqual(again.issues, []);
});
test("a country without rules asks for its rate", () => {
  assert.ok(codes(readStaff(file([{ country: "France" }]), all, how)).includes("flatMissing"));
  assert.equal(readStaff(file([{ country: "France" }]), all, { ...how, flat: { France: 0.42 } }).people.length, 1);
});
test("things worth a look", () => {
  const f = file([{ pay: "1500" }, { pay: "1600" }, { dep: "" }, { pay: "1400", fte: "0" }]);
  f.headers = [...f.headers, "Codice fiscale", "Cognome"];
  const got = codes(readStaff(f, all, how));
  for (const c of ["payLooksMonthly", "noDepartment", "zeroFte", "personal"]) assert.ok(got.includes(c), c);
  assert.ok(codes(readStaff(file([{}, {}, {}, {}, {}, { pay: "300000" }]), all, how)).includes("outlier"));
});
test("an Excel CSV in Windows-1252 keeps its accents", () => {
  const bytes = Uint8Array.from("reparto;retribuzione\r\nQualit\u00e0;30.000,00\r\n", (c) => c.charCodeAt(0));
  const x = parseCsv(decodeText(bytes.buffer));
  assert.equal(x.rows[0].reparto, "Qualità");
});
test("actuals: month forms, sums, outside and unreadable rows", () => {
  const f = { rows: [["2027-01", 10], ["01/2027", 5], ["31/01/2027", 1], ["2026-12", 9], ["hello", 3], ["2027-02", "x"]].map(([m, c]) => ({ m, d: "Sales", c })) };
  const r = readActuals(f, { month: "m", department: "d", cost: "c" }, (y, m) => (y === 2027 ? m : 0));
  assert.equal(r.values.Sales[0], 16);
  assert.equal(r.outside, 1);
  assert.deepEqual(r.wrong, [6, 7]);
});
console.log(`${n} of 11 file-reading checks pass`);
