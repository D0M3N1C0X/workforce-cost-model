import { expect, test } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { readXlsx, writeXlsx } from "../../web/design/xlsx.js";
import { parseCsv } from "../../web/design/table.js";

const csv = (text, name = "staff.csv") => ({ name, mimeType: "text/csv", buffer: Buffer.from(text, "latin1") });
const ITALIAN = "Matricola;Reparto;Mansione;Part time %;RAL;Premio;Data assunzione;Scadenza contratto\r\n"
  + "101;Qualit\u00e0;Tecnico;100;30.000,00;1.000,00;01/02/2019;\r\n102;Qualit\u00e0;Tecnico;50;28.000,00;0;15/09/2021;\r\n103;Vendite;Agente;100;35.000,00;2.500,00;01/01/2025;31/03/2027\r\n";
let errors;

test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request", (r) => { const u = new URL(r.url()); if (/^http/.test(u.protocol) && u.origin !== "http://127.0.0.1:4173") errors.push(`left the page: ${r.url()}`); if (r.method() !== "GET") errors.push(r.method()); });
});
test.afterEach(() => expect(errors).toEqual([]));

const open = async (page, lang = "en") => { await page.goto(`/index.html?lang=${lang}`); await expect(page.locator("#sample")).toBeEnabled(); };
const go = (page, view) => page.locator(`#line [data-v="${view}"]`).click();
const sample = async (page, lang) => { await open(page, lang); await page.locator("#sample").click(); await expect(page.locator("#say")).toBeVisible(); };
const total = async (page) => Number((await page.locator("#use-total").innerText()).split(":")[1].replace(/\D/g, ""));
const own = async (page, text = ITALIAN, lang = "en") => { await open(page, lang); await page.locator("#file-staff").setInputFiles(csv(text)); await expect(page.locator("#y-year")).toBeVisible(); await page.locator("#y-month").selectOption("1"); await page.locator("#y-year").fill("2027"); await page.locator("#y-year").press("Tab"); };

test("the sample company goes through all seven sections in both languages", async ({ page }) => {
  for (const lang of ["en", "it"]) {
    await sample(page, lang);
    for (const v of ["data", "people", "plan", "budget", "actuals", "scenarios", "documents"]) {
      await go(page, v);
      if (v === "documents") await page.locator("#d-read").click();
      expect(await page.locator("main").innerText()).not.toMatch(/\{\w+\}|undefined|NaN|\[object/);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
    }
  }
});

test("an Italian Excel CSV becomes a budget that a hand calculation confirms", async ({ page }) => {
  await own(page);
  await expect(page.locator("#check")).toContainText("3 employees read");
  await page.locator("#go").click();
  const cost = (base, bonus, fte, share) => { const b = base * fte, g = b + bonus; return (g * (1 + 0.2381 + 0.06) + b / 13.5) * share; };
  expect(await total(page)).toBe(Math.round(cost(30000, 1000, 1, 1) + cost(28000, 0, 0.5, 1) + cost(35000, 2500, 1, 0.25)));
  await expect(page.locator("#view-budget")).toContainText("Qualità");
});

test("wrong rows are named, and the budget goes on without them", async ({ page }) => {
  await own(page, `${ITALIAN}104;Vendite;;100;boh;0;;\r\n104;Vendite;;100;30.000,00;0;31/02/2020;\r\n`);
  await expect(page.locator("#go")).toBeDisabled();
  await expect(page.locator("#check")).toContainText("Rows: 5");
  await expect(page.locator('#line [data-v="budget"]')).toBeDisabled();
  await page.locator("#exclude").click();
  await expect(page.locator("#go")).toBeEnabled();
  await expect(page.locator("#check")).toContainText("2 rows left out");
});

test("columns the tool does not know are chosen by hand", async ({ page }) => {
  await open(page);
  await page.locator("#file-staff").setInputFiles(csv("who,where,gives\nA,Lab,40000\nB,Lab,41000\n"));
  await expect(page.locator(".s-map-row.is-missing")).toHaveCount(2);
  await page.locator("#m-department").selectOption("where");
  await page.locator("#m-base_salary").selectOption("gives");
  await expect(page.locator("#go")).toBeEnabled();
});

test("raises, hires, leavers and single people move the total as they should", async ({ page }) => {
  await own(page);
  const start = await total2(page);
  await go(page, "plan");
  await page.locator("#add-raise").click();
  await page.locator('tr[data-k="raises"] [data-f="value"]').fill("10");
  await page.locator('tr[data-k="raises"] [data-f="value"]').press("Tab");
  const raised = await total(page);
  expect(raised - start).toBeGreaterThan(0);
  expect(raised / start).toBeCloseTo(1.1, 2);
  await page.locator('tr[data-k="raises"] [data-del]').click();
  expect(await total(page)).toBe(start);
  await page.locator("#add-hire").click();
  await page.locator('tr[data-k="hires"] [data-f="base"]').fill("40000");
  await page.locator('tr[data-k="hires"] [data-f="base"]').press("Tab");
  await page.locator('tr[data-k="hires"] [data-f="month"]').selectOption("7");
  const hired = await total(page);
  expect(Math.abs(hired - start - (40000 * 1.2981 + 40000 / 13.5) / 2)).toBeLessThan(2);
  await page.locator("#t-freeze").selectOption("6");
  expect(await total(page)).toBe(start);
  await expect(page.locator("#pl-note")).toBeVisible();
  await page.locator("#t-freeze").selectOption("0");
  await page.locator("#t-rate").fill("20");
  await page.locator("#t-rate").press("Tab");
  expect(await total(page)).toBeLessThan(hired);
  await page.locator("#t-rate").fill("0");
  await page.locator("#t-rate").press("Tab");
  await go(page, "people");
  await page.locator('tr[data-id="103"] [data-f="stay"]').check();
  expect(await total(page)).toBeGreaterThan(hired);
  await page.locator('tr[data-id="103"] [data-undo]').click();
  expect(await total(page)).toBe(hired);
});
async function total2(page) { await go(page, "plan"); return total(page); }

test("actuals from a file replace the forecast and show the gap from the approved budget", async ({ page }) => {
  await own(page);
  await go(page, "actuals");
  await page.locator("#ac-go").click();
  await page.locator("#approve").click();
  await go(page, "actuals");
  await page.locator("#ac-file").setInputFiles(csv("mese;reparto;importo\r\n2027-01;Qualit\u00e0;6.000,00\r\n2027-01;Vendite;5.000,00\r\n2027-02;Vendite;5.000,00\r\n", "a.csv"));
  await expect(page.locator("#ac-msg")).toContainText("2 months read");
  await expect(page.locator("#ac-top")).toContainText("1 / 12");
  await expect(page.locator("#ac-top")).toContainText("is incomplete");
  await expect(page.locator("#ac-top")).toContainText("€11,000");
});

test("the working file opens again with its password and not with another", async ({ page }) => {
  await own(page);
  await page.locator("#company").fill("Prova Srl");
  await go(page, "plan");
  await page.locator("#add-hire").click();
  const before = await total(page);
  await page.locator("#save").click();
  await page.locator("#password").fill("a long password");
  await page.locator("#password-2").fill("a long password");
  const wait = page.waitForEvent("download");
  await page.locator("#dialog-ok").click();
  const path = await (await wait).path(), raw = await readFile(path, "utf8");
  expect(raw).not.toContain("Prova");
  page.on("dialog", (d) => d.accept());
  await page.reload();
  await expect(page.locator("#open")).toBeEnabled();
  await page.locator("#file-work").setInputFiles({ name: "x.budget", mimeType: "application/json", buffer: Buffer.from(raw) });
  await page.locator("#password").fill("another password");
  await page.locator("#dialog-ok").click();
  await expect(page.locator("#dialog-error")).toContainText("Wrong password");
  await page.locator("#password").fill("a long password");
  await page.locator("#dialog-ok").click();
  await expect(page.locator("#say")).toBeVisible();
  await expect(page.locator("#company")).toHaveValue("Prova Srl");
  expect(await total(page)).toBe(before);
});

test("the documents agree with the page", async ({ page }) => {
  await sample(page);
  const shown = await total(page);
  await go(page, "documents");
  const get = async (id) => { const w = page.waitForEvent("download"); await page.locator(id).click(); return readFile(await (await w).path()); };
  const book = await readXlsx((await get("#d-excel")).buffer.slice(0));
  expect(book.length).toBe(8);
  const text = (await get("#d-csv")).toString("utf8"), rows = parseCsv(text).rows;
  expect(rows).toHaveLength(4 * 6 * 12);
  expect(Math.abs(rows.reduce((s, r) => s + Number(r.cost_eur), 0) - shown)).toBeLessThan(2);
  expect((await get("#d-word")).subarray(0, 2).toString()).toBe("PK");
});

test("an Excel staff list with real dates is read", async ({ page }) => {
  await open(page);
  const bytes = writeXlsx([{ name: "Staff", rows: [["Employee number", "Country", "Department", "Base salary", "Contract end date"], ["1", "Germany", "Tech", 60000, "2027-06-30"], ["2", "Spain", "Tech", 40000, ""]] }]);
  await page.locator("#file-staff").setInputFiles({ name: "staff.xlsx", mimeType: "application/octet-stream", buffer: Buffer.from(bytes) });
  await expect(page.locator("#check")).toContainText("2 employees read");
  await page.locator("#go").click();
  await go(page, "people");
  await expect(page.locator('tr[data-id="1"]')).toContainText("contract ends 30 Jun 2027");
});

test("nothing typed in the page or the file runs as code", async ({ page }) => {
  await own(page, 'Matricola;Reparto;RAL\r\n1;<img src=x onerror=alert(1)>;30.000,00\r\n2;"a""b";30.000,00\r\n');
  await go(page, "scenarios");
  await page.locator("#sc-0").fill('<b id="bad">x</b>');
  await page.locator("#sc-0").press("Tab");
  for (const v of ["people", "plan", "budget", "scenarios", "documents"]) { await go(page, v); expect(await page.locator("main img, #bad").count()).toBe(0); }
});

test("the memo's own page still works and points to the tool", async ({ page }) => {
  await page.goto("/fy2027/?lang=it#costo");
  await expect(page.locator("#tab-costo")).toContainText("Italia");
  await page.goto("/fy2027/");
  await expect(page.locator("#kpis .s-kpi").first()).toBeVisible();
  await page.goto("/#costo");
  await expect(page).toHaveURL(/fy2027\/#costo/);
});

test("on a phone no section scrolls sideways", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await sample(page, "it");
  for (const v of ["data", "people", "plan", "budget", "actuals", "scenarios", "documents"]) { await go(page, v); expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth), v).toBeLessThanOrEqual(0); }
});
