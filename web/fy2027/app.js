// The simulator's page: levers in, FY2027 out, scenarios saved and compared, one employee's cost in four countries.
// The calculations are in engine.js, verified against the Python model on every change; this file only moves data
// between the user and them. Nothing here talks to a server: inputs.json comes from this same page.
import { employerItems, employerTotal, forecast, summary, monthly, outlook, plan, outlookSummary }
  from "./engine.js";
import { createI18n } from "../design/i18n.js";
import { download } from "../design/table.js";
import { writeXlsx } from "../design/xlsx.js";

const { cfg: CFG, sample: SAMPLE } = await fetch("./inputs.json").then((r) => r.json());
const R = CFG.rules;

const UI = {
  en: {
    brand: "Workforce Cost Model", eyebrow: "People budget · FY2027", title: "What will next year's people cost be?",
    lead: "Move the levers - leavers, backfills, growth, a hiring freeze, the pay review, collective renewals, the zloty, closing pay gaps - and see FY2027 cost, month by month, with the sentence for the CFO; then the outlook after the closed months and the hires a headcount target takes.",
    privacy: "The calculations run in this page: nothing is sent anywhere.", ownStaff: "Budget your own staff: load the list in the People budget tool",
    vistaLabel: "View", vScenari: "Scenarios for FY2027", vCosto: "What one employee costs",
    step1: "The staff", datiEsempio: "The sample company: {n} FTE in Milan, Kraków, Munich and Barcelona at 30 June 2026, with the leavers and growth plan of the model.",
    step2: "The scenario", nome: "Name", lUscite: "Leavers", lUsciteSub: "× today's rate: 1.3 means 30% more people leave.",
    lSostituzioni: "Leavers replaced", lSostituzioniSub: "Share of leavers backfilled, after the time to hire.",
    lCrescita: "Growth", lCrescitaSub: "× the growth plan: 0 means no new roles.",
    lBlocco: "Hiring freeze from", lBloccoSub: "No hires at all, not even backfills, from this month.",
    lTth: "Time to hire", lTthSub: "Months between a leaver and the backfill starting.", mesiN: "{n} months", mese1: "1 month",
    lMeseMerito: "Pay review from", lEquita: "Close pay gaps from",
    lEquitaSub: "Annual pay to add per country, before employer on-costs: the cost ceiling from the pay transparency tool.",
    lRinnovi: "Collective renewals", lRinnoviSub: "A rise on the whole payroll on top of the pay review, by country, from the month chosen.",
    da: "from", lCambio: "Zloty to the euro", lCambioSub: "Polish pay is set in zloty: fewer zloty to the euro make it cost more in euro.",
    vPiano: "Outlook and hiring plan", pianoTitolo: "FY2027 after the closed months, and the hires the plan takes",
    pianoSubEsempio: "Sample company: July to {m} 2026 have closed. Those actuals are synthetic: more leavers in Customer Service, Tech hiring below plan, pay drifting up in Kraków.",
    obiettiviTitolo: "Headcount wanted at 30 June 2027, against 30 June 2026",
    pianoNota: "Budget: the base case. Outlook: the closed months, then the base case's rules with the closed months' attrition and the last month's cost per FTE. Plan: the outlook's hires until a search opened now can fill a post, then the same hires each month, enough to land on the target. Hires are counted in FTE.",
    kpBudget: "FY2027 budget", kpOutlook: "Outlook", kpScarto: "Against budget", kpObiettivo: "Target FTE, June 2027",
    kpAssMese: "Plan hires a month", kpPiano: "The plan adds",
    hBudget: "Budget", hOutlook: "Outlook", hScarto: "Variance", hObiettivo: "Target FTE", hFteOutlook: "Outlook FTE, June", hAssMese: "Hires a month",
    hPianoCosto: "Plan against outlook",
    frasePiano: "After {m}, FY2027 is heading for {o}, {v} {sopra} budget: headcount {vv} {vol}, cost per FTE {rv} {rate}. Landing on {f} FTE in June 2027 takes {h} hires a month from {da} and adds {x} to payroll.",
    frasePianoNessuna: "After {m}, FY2027 is heading for {o}, {v} {sopra} budget: headcount {vv} {vol}, cost per FTE {rv} {rate}. Even without hiring, headcount stays at or above the targets: the plan needs no hires.",
    sopra: "over", sotto: "under", oggi: "today",
    nessuno: "Never", salva: "Save this scenario to compare", salvato: "Saved", nomeNuovo: "My scenario",
    stampaTitolo: "FY2027 people cost", perCfo: "For the CFO", mesi: "Month by month", mCosto: "Cost", mFte: "FTE",
    confronto: "Scenarios side by side", confrontoSub: "The scenario on screen and the ones you saved. Saved scenarios stay on this computer.",
    confrontoVuoto: "Save a scenario to compare it with others.",
    scaricaXlsx: "Download in Excel", stampa: "Print for the budget meeting", elimina: "Remove",
    kCosto: "FY2027 cost", kDelta: "Against {b}", kFte: "Average FTE", kChiusura: "FTE at 30 June 2027", kAssunzioni: "Hires and their cost",
    base26: "FY2026", 
    hPaese: "Entity", hBase: "Starting point", hVolume: "Headcount", hTariffa: "Pay rates", hEquita: "Pay gaps", hFy27: "FY2027", hTotale: "Total",
    hScenario: "Scenario", hCosto: "FY2027 cost", hDelta: "Change", hFteMedi: "Average FTE", hFteFine: "Closing FTE", hAssunzioni: "Hires",
    hCostoAss: "Hiring cost", hEquitaC: "Pay gaps",
    frase: "{s}: FY2027 costs {c}, {d} {pm} than {b} ({cb}). Headcount {vv} {v}, pay rates {rv} {r}{e}. The year closes with {f} FTE, {df} {mf} than today{h}.",
    fraseEquita: ", closing pay gaps adds {x}", fraseAss: "; {n} hires cost {x} to recruit", fraseAss1: "; one hire costs {x} to recruit",
    fraseUguale: "{s}: FY2027 costs {c}, the same as {b}. Headcount {vv} {v}, pay rates {rv} {r}{e}. The year closes with {f} FTE, {df} {mf} than today{h}.",
    piu: "more", meno: "less", piuFte: "more", menoFte: "fewer", aggiunge: "adds", toglie: "saves", aggiungono: "add", tolgono: "save",
    costoTitolo: "What one employee costs the employer", costoSub: "The same pay in four countries: gross pay plus every employer contribution, for a year of 2026.",
    kcRal: "Annual base salary, full time", kcBonus: "Annual bonus", kcFte: "Full-time share",
    rLordo: "Gross pay", rContributi: "Employer contributions", rTotale: "Total cost to the employer", rPct: "On top of gross pay",
    lordo: "Gross pay", oneri: "Employer contributions",
    costoNota: "Annual pay against annual ceilings, an approximation that is exact when pay is spread evenly over the year. Italy: other INPS contributions and INAIL at 6%, illustrative. Poland: PPK for half of pay, converted at the ECB rate. Germany: average additional health contribution and accident insurance at the 2025 trade-association average. Spain: open-ended contract, accident tariff for office work. Every rate and its source is in the verification register.",
    voci: { social: "INPS and INAIL", tfr: "TFR (severance accrual)", pension_disability: "ZUS pension and disability (capped)",
      accident: "Workplace accident insurance", funds: "Labour Fund and FGŚP", ppk: "PPK (employee capital plan)",
      pension_unemployment: "Pension and unemployment (capped)", health_care: "Health and long-term care (capped)",
      levies: "Insolvency and maternity levies", common_mei: "Common contingencies and MEI (capped)",
      unemployment_funds: "Unemployment, FOGASA and training (capped)", solidarity: "Solidarity contribution above the ceiling" },
    paesi: { IT: "Italy", PL: "Poland", DE: "Germany", ES: "Spain" },
    stampaMeta: "{s} · {d} · {oggi}",
    footer: "The same calculations as the model's Python pipeline, checked against it on every change. Not payroll or tax advice.",
    memo: "Memo", registro: "Verification register", codice: "Code",
    x_scenari: "Scenarios", x_sintesi: "Summary", x_mesi: "Months", x_costo: "One employee", xMese: "Month", xLeve: "Lever",
    preset: { Base: "Base", "Hiring freeze": "Hiring freeze", "High attrition": "High attrition", "Pay equity first": "Pay equity first",
      "Cost pressure": "Cost pressure" },
  },
  it: {
    brand: "Workforce Cost Model", eyebrow: "Budget del personale · FY2027", title: "Quanto costerà il personale l'anno prossimo?",
    lead: "Muovi le leve - uscite, sostituzioni, crescita, blocco delle assunzioni, aumenti, rinnovi contrattuali, lo zloty, chiusura dei divari retributivi - e vedi il costo del FY2027, mese per mese, con la frase per il CFO; poi l'outlook dopo i mesi chiusi e le assunzioni che un obiettivo di organico richiede.",
    privacy: "I calcoli girano in questa pagina: niente viene inviato.", ownStaff: "Prepara il budget del tuo personale: carica l'elenco nello strumento Budget del personale",
    vistaLabel: "Vista", vScenari: "Scenari per il FY2027", vCosto: "Quanto costa un dipendente",
    step1: "Il personale", datiEsempio: "L'azienda di esempio: {n} FTE a Milano, Cracovia, Monaco di Baviera e Barcellona al 30 giugno 2026, con le uscite e il piano di crescita del modello.",
    step2: "Lo scenario", nome: "Nome", lUscite: "Uscite", lUsciteSub: "× il tasso di oggi: 1,3 vuol dire il 30% di uscite in più.",
    lSostituzioni: "Uscite sostituite", lSostituzioniSub: "Quota di uscite rimpiazzate, dopo il tempo di assunzione.",
    lCrescita: "Crescita", lCrescitaSub: "× il piano di crescita: 0 vuol dire nessun ruolo nuovo.",
    lBlocco: "Blocco delle assunzioni da", lBloccoSub: "Nessuna assunzione, neanche le sostituzioni, da questo mese.",
    lTth: "Tempo di assunzione", lTthSub: "Mesi tra un'uscita e l'arrivo del sostituto.", mesiN: "{n} mesi", mese1: "1 mese",
    lMeseMerito: "Aumenti da", lEquita: "Chiudere i divari retributivi da",
    lRinnovi: "Rinnovi contrattuali", lRinnoviSub: "Un aumento su tutta la retribuzione oltre agli aumenti individuali, per paese, dal mese scelto.",
    da: "da", lCambio: "Zloty per un euro", lCambioSub: "Le retribuzioni polacche sono in zloty: meno zloty per euro le rendono più care in euro.",
    vPiano: "Outlook e piano assunzioni", pianoTitolo: "Il FY2027 dopo i mesi chiusi, e le assunzioni che il piano richiede",
    pianoSubEsempio: "Azienda di esempio: da luglio a {m} 2026 i mesi sono chiusi. Quei consuntivi sono sintetici: più uscite nel Customer Service, assunzioni Tech sotto il piano, retribuzioni in crescita a Cracovia.",
    obiettiviTitolo: "Organico voluto al 30 giugno 2027, rispetto al 30 giugno 2026",
    pianoNota: "Budget: lo scenario base. Outlook: i mesi chiusi, poi le regole dello scenario base con le uscite dei mesi chiusi e il costo per FTE dell'ultimo mese. Piano: le assunzioni dell'outlook finché una ricerca aperta oggi non può coprire un posto, poi lo stesso numero ogni mese, quanto basta per arrivare all'obiettivo. Le assunzioni sono in FTE.",
    kpBudget: "Budget FY2027", kpOutlook: "Outlook", kpScarto: "Rispetto al budget", kpObiettivo: "FTE obiettivo, giugno 2027",
    kpAssMese: "Assunzioni del piano al mese", kpPiano: "Il piano aggiunge",
    hBudget: "Budget", hOutlook: "Outlook", hScarto: "Scostamento", hObiettivo: "FTE obiettivo", hFteOutlook: "FTE outlook, giugno", hAssMese: "Assunzioni al mese",
    hPianoCosto: "Piano rispetto all'outlook",
    frasePiano: "Dopo {m}, il FY2027 va verso {o}, {v} {sopra} il budget: l'organico {vv} {vol}, il costo per FTE {rv} {rate}. Arrivare a {f} FTE a giugno 2027 richiede {h} assunzioni al mese da {da} e aggiunge {x} al costo.",
    frasePianoNessuna: "Dopo {m}, il FY2027 va verso {o}, {v} {sopra} il budget: l'organico {vv} {vol}, il costo per FTE {rv} {rate}. Anche senza assumere l'organico resta pari o sopra agli obiettivi: il piano non richiede assunzioni.",
    sopra: "sopra", sotto: "sotto", oggi: "oggi",
    lEquitaSub: "Retribuzione annua da aggiungere per paese, prima degli oneri: il tetto del costo dallo strumento sulla trasparenza retributiva.",
    nessuno: "Mai", salva: "Salva lo scenario per confrontarlo", salvato: "Salvato", nomeNuovo: "Il mio scenario",
    stampaTitolo: "Costo del personale FY2027", perCfo: "Per il CFO", mesi: "Mese per mese", mCosto: "Costo", mFte: "FTE",
    confronto: "Scenari a confronto", confrontoSub: "Lo scenario sullo schermo e quelli salvati. Gli scenari salvati restano su questo computer.",
    confrontoVuoto: "Salva uno scenario per confrontarlo con gli altri.",
    scaricaXlsx: "Scarica in Excel", stampa: "Stampa per la riunione di budget", elimina: "Elimina",
    kCosto: "Costo FY2027", kDelta: "Rispetto al {b}", kFte: "FTE medi", kChiusura: "FTE al 30 giugno 2027", kAssunzioni: "Assunzioni e loro costo",
    base26: "FY2026", 
    hPaese: "Società", hBase: "Partenza", hVolume: "Organico", hTariffa: "Retribuzioni", hEquita: "Divari", hFy27: "FY2027", hTotale: "Totale",
    hScenario: "Scenario", hCosto: "Costo FY2027", hDelta: "Variazione", hFteMedi: "FTE medi", hFteFine: "FTE a fine anno", hAssunzioni: "Assunzioni",
    hCostoAss: "Costo delle assunzioni", hEquitaC: "Divari",
    frase: "{s}: il FY2027 costa {c}, il {d} in {pm} rispetto al {b} ({cb}). L'organico {vv} {v}, le retribuzioni {rv} {r}{e}. L'anno chiude con {f} FTE, {df} in {mf} di oggi{h}.",
    fraseEquita: ", chiudere i divari retributivi aggiunge {x}", fraseAss: "; {n} assunzioni costano {x} di selezione", fraseAss1: "; un'assunzione costa {x} di selezione",
    fraseUguale: "{s}: il FY2027 costa {c}, come il {b}. L'organico {vv} {v}, le retribuzioni {rv} {r}{e}. L'anno chiude con {f} FTE, {df} in {mf} di oggi{h}.",
    piu: "più", meno: "meno", piuFte: "più", menoFte: "meno", aggiunge: "aggiunge", toglie: "toglie", aggiungono: "aggiungono", tolgono: "tolgono",
    costoTitolo: "Quanto costa un dipendente all'azienda", costoSub: "La stessa retribuzione in quattro paesi: lordo più tutti i contributi a carico dell'azienda, per un anno del 2026.",
    kcRal: "Retribuzione base annua, a tempo pieno", kcBonus: "Bonus annuo", kcFte: "Quota di tempo pieno",
    rLordo: "Retribuzione lorda", rContributi: "Contributi a carico dell'azienda", rTotale: "Costo totale per l'azienda", rPct: "In più rispetto al lordo",
    lordo: "Retribuzione lorda", oneri: "Contributi a carico dell'azienda",
    costoNota: "Retribuzione annua contro massimali annui: un'approssimazione esatta quando la retribuzione è distribuita in modo uniforme. Italia: altri contributi INPS e INAIL al 6%, indicativi. Polonia: PPK per metà della retribuzione, convertita al cambio BCE. Germania: contributo aggiuntivo sanitario medio e assicurazione infortuni alla media 2025 delle Berufsgenossenschaften. Spagna: contratto a tempo indeterminato, tariffa infortuni per il lavoro d'ufficio. Ogni aliquota e la sua fonte sono nel registro delle verifiche.",
    voci: { social: "INPS e INAIL", tfr: "TFR", pension_disability: "ZUS pensione e invalidità (con massimale)",
      accident: "Assicurazione infortuni", funds: "Fondo del lavoro e FGŚP", ppk: "PPK (piano di accumulo)",
      pension_unemployment: "Pensione e disoccupazione (con massimale)", health_care: "Sanità e non autosufficienza (con massimale)",
      levies: "Contributi per insolvenza e maternità", common_mei: "Contingenze comuni e MEI (con massimale)",
      unemployment_funds: "Disoccupazione, FOGASA e formazione (con massimale)", solidarity: "Contributo di solidarietà oltre il massimale" },
    paesi: { IT: "Italia", PL: "Polonia", DE: "Germania", ES: "Spagna" },
    stampaMeta: "{s} · {d} · {oggi}",
    footer: "Gli stessi calcoli della pipeline Python del modello, verificati a ogni modifica. Non è consulenza paghe o fiscale.",
    memo: "Memo", registro: "Registro delle verifiche", codice: "Codice",
    x_scenari: "Scenari", x_sintesi: "Sintesi", x_mesi: "Mesi", x_costo: "Un dipendente", xMese: "Mese", xLeve: "Leva",
    preset: { Base: "Base", "Hiring freeze": "Blocco assunzioni", "High attrition": "Più uscite", "Pay equity first": "Prima l'equità",
      "Cost pressure": "Costi in salita" },
  },
};

const COLORI = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)", "var(--s5)"];

const i18n = createI18n(UI, "en");
const t = i18n.t;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const L = () => UI[i18n.lang];
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: fine */ } },
};
const pct = (x, d = 1) => i18n.percent(x, d).replace(/^-/, "−");
// money in the units a budget speaks: millions, thousands, euro
function M(x) {
  const a = Math.abs(x), s = x < 0 ? "−" : "";
  if (a >= 1e6) return i18n.lang === "it" ? `${s}${i18n.number(a / 1e6, 1)} mln €` : `${s}€${i18n.number(a / 1e6, 1)}M`;
  if (a >= 1e4) return i18n.lang === "it" ? `${s}${i18n.number(a / 1e3, 0)} mila €` : `${s}€${i18n.number(a / 1e3, 0)}k`;
  return i18n.money(x, 0);
}
const meseNome = (m) => new Date(Date.UTC(2026, 5 + m, 1)).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { month: "short", year: "2-digit", timeZone: "UTC" });

// ---- the sample company; an employer's own staff list has its own tool, one folder up ----------------------------------------------------------------------------
const dati = { cells: SAMPLE.cells, baseline: SAMPLE.baseline,
  countries: Object.keys(CFG.entities), remediation: SAMPLE.remediation, merit: CFG.merit, cost_per_hire: CFG.cost_per_hire };

// ---- the scenario ----------------------------------------------------------------------------------------------
function preset(s) {
  return { name: L().preset[s.name] || s.name, attrition_x: s.attrition_x, replacement: s.replacement, growth_x: s.growth_x,
    freeze_from: s.freeze_from, remediation_from: s.remediation_from, time_to_hire: CFG.time_to_hire, merit_month: CFG.merit_month,
    merit: Object.fromEntries(dati.countries.map((c) => [c, dati.merit[c]])),
    remediation: Object.fromEntries(dati.countries.map((c) => [c, dati.remediation[c] ?? 0])),
    renewals: Object.fromEntries(dati.countries.map((c) => [c, [s.renewal ? CFG.renewal[c][0] : 0, CFG.renewal[c][1]]])),
    eur_pln: s.eur_pln };
}
let scenario = preset(CFG.scenarios[0]);
const chiaveSalvati = () => "strumenti.wcm.scenari.sample";
let salvati = store.get(chiaveSalvati(), []);

function calcola(s) {
  const merit = Object.fromEntries(dati.countries.map((c) => [c, s.merit[c] ?? dati.merit[c]]));
  const p = { months: CFG.months, merit, merit_month: s.merit_month, time_to_hire: s.time_to_hire,
    cost_per_hire: Object.fromEntries(dati.countries.map((c) => [c, dati.cost_per_hire[c]])),
    remediation: Object.fromEntries(dati.countries.map((c) => [c, s.remediation[c] ?? 0])),
    remediation_roster: SAMPLE.remediation_roster, bonus_target: CFG.bonus_target, rules: R,
    eur_pln: CFG.eur_pln, renewal: s.renewals ?? {} };
  // saved before renewals and the exchange rate were levers: neither moves the cost
  const f = forecast(dati.cells, { ...s, renewal: 1, eur_pln: s.eur_pln ?? CFG.eur_pln }, p);
  const rows = summary(f, dati.baseline, p).sort((x, y) => CFG.countries.indexOf(x.country) - CFG.countries.indexOf(y.country));
  const tot = {};
  for (const r of rows) for (const [k, v] of Object.entries(r)) if (typeof v === "number") tot[k] = (tot[k] || 0) + v;
  return { rows, tot, mesi: monthly(f, p), opening: dati.cells.reduce((x, c) => x + c.fte, 0) };
}

// ---- inputs on the page -------------------------------------------------------------------------------------------
const LEVE = [["l-uscite", "attrition_x", (v) => `× ${i18n.number(v, 2)}`], ["l-sostituzioni", "replacement", (v) => pct(v, 0)],
  ["l-crescita", "growth_x", (v) => `× ${i18n.number(v, 2)}`], ["l-tth", "time_to_hire", (v) => (v === 1 ? t("mese1") : t("mesiN", { n: v }))]];
function selectMesi(id, val, conNessuno) {
  $(id).innerHTML = (conNessuno ? `<option value="0">${esc(t("nessuno"))}</option>` : "") +
    Array.from({ length: CFG.months }, (_, k) => `<option value="${k + 1}" ${k + 1 === val ? "selected" : ""}>${esc(meseNome(k + 1))}</option>`).join("");
}
function scriviLeve() {
  $("nome").value = scenario.name;
  for (const [id, k, f] of LEVE) { $(id).value = scenario[k]; $(`o-${id}`).textContent = f(scenario[k]); }
  selectMesi("l-blocco", scenario.freeze_from, true);
  selectMesi("l-mese-merito", scenario.merit_month, false);
  selectMesi("l-equita", scenario.remediation_from, true);
  $("meriti").innerHTML = dati.countries.map((c) => `<label><span>${esc(L().paesi[c])} %</span><input type="number" data-merito="${c}" step="0.5" min="-10" max="20" value="${Math.round(scenario.merit[c] * 1000) / 10}" aria-label="${esc(`${t("lMeseMerito")} · ${L().paesi[c]}`)}"></label>`).join("");
  $("equita").innerHTML = dati.countries.map((c) => `<label><span>${esc(L().paesi[c])} €</span><input type="number" data-equita="${c}" step="1000" min="0" value="${Math.round(scenario.remediation[c])}" aria-label="${esc(`${t("lEquita")} · ${L().paesi[c]}`)}"></label>`).join("");
  const rin = scenario.renewals ?? {};
  $("rinnovi").innerHTML = dati.countries.map((c) => {
    const [rise, month] = rin[c] ?? [0, CFG.renewal[c]?.[1] ?? 7];
    return `<label><span>${esc(L().paesi[c])} %</span><input type="number" data-rinnovo="${c}" step="0.5" min="0" max="20" value="${Math.round(rise * 1000) / 10}" aria-label="${esc(`${t("lRinnovi")} · ${L().paesi[c]}`)}">
      <select data-rinnovo-mese="${c}" aria-label="${esc(`${t("lRinnovi")} · ${L().paesi[c]} · ${t("da")}`)}">${Array.from({ length: CFG.months }, (_, k) => `<option value="${k + 1}" ${k + 1 === month ? "selected" : ""}>${esc(t("da"))} ${esc(meseNome(k + 1))}</option>`).join("")}</select></label>`;
  }).join("");
  $("leva-cambio").style.display = dati.countries.includes("PL") ? "" : "none";
  $("l-cambio").value = scenario.eur_pln ?? CFG.eur_pln;
  document.querySelectorAll("[data-merito], [data-equita], [data-rinnovo], [data-rinnovo-mese]").forEach((i) => i.addEventListener("input", leggiLeve));
  $("preset").innerHTML = CFG.scenarios.map((s, k) => `<button type="button" class="s-btn is-small" data-p="${k}">${esc(L().preset[s.name] || s.name)}</button>`).join("");
  $("preset").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { scenario = preset(CFG.scenarios[b.dataset.p]); scriviLeve(); mostra(); }));
}
function leggiLeve() {
  scenario = { ...scenario, name: $("nome").value || t("nomeNuovo") };
  for (const [id, k, f] of LEVE) { scenario[k] = Number($(id).value); $(`o-${id}`).textContent = f(scenario[k]); }
  scenario.freeze_from = Number($("l-blocco").value);
  scenario.merit_month = Number($("l-mese-merito").value);
  scenario.remediation_from = Number($("l-equita").value);
  // the boxes show rounded values: a value changes only when the user changes its box
  const tieni = (vecchio, mostrato, letto, nuovo) => (letto === mostrato ? vecchio : nuovo);
  scenario.merit = Object.fromEntries([...document.querySelectorAll("[data-merito]")].map((i) => {
    const c = i.dataset.merito, v = scenario.merit[c] ?? 0;
    return [c, tieni(v, Math.round(v * 1000) / 10, Number(i.value), Number(i.value) / 100)];
  }));
  scenario.remediation = Object.fromEntries([...document.querySelectorAll("[data-equita]")].map((i) => {
    const c = i.dataset.equita, v = scenario.remediation[c] ?? 0;
    return [c, tieni(v, Math.round(v), Number(i.value), Number(i.value))];
  }));
  scenario.renewals = Object.fromEntries([...document.querySelectorAll("[data-rinnovo]")].map((i) => {
    const c = i.dataset.rinnovo, [v] = scenario.renewals?.[c] ?? [0];
    const month = Number(document.querySelector(`[data-rinnovo-mese="${c}"]`).value);
    return [c, [tieni(v, Math.round(v * 1000) / 10, Number(i.value), Number(i.value) / 100), month]];
  }));
  const cambio = Number($("l-cambio").value);
  scenario.eur_pln = cambio > 0 ? cambio : CFG.eur_pln;
  mostra();
}
["nome", "l-uscite", "l-sostituzioni", "l-crescita", "l-tth", "l-blocco", "l-mese-merito", "l-equita", "l-cambio"].forEach((id) => $(id).addEventListener("input", leggiLeve));

function scriviDati() {
  $("dati-sub").textContent = t("datiEsempio", { n: i18n.number(dati.cells.reduce((s, c) => s + c.fte, 0), 0) });
}

// ---- results ------------------------------------------------------------------------------------------------------
let metrica = "cost";
const nomeBase = () => t("base26");

function frase(s, r) {
  const { tot } = r, d = tot.fy27_cost / tot.fy26_cost - 1, df = tot.closing_fte - r.opening;
  const hires = Math.round(tot.fy27_hires);
  return t(Math.abs(d) < 0.0005 ? "fraseUguale" : "frase", { s: s.name, c: M(tot.fy27_cost), d: pct(Math.abs(d)), pm: d >= 0 ? t("piu") : t("meno"), b: nomeBase(), cb: M(tot.fy26_cost),
    vv: tot.bridge_volume >= 0 ? t("aggiunge") : t("toglie"), v: M(Math.abs(tot.bridge_volume)),
    rv: tot.bridge_rate >= 0 ? t("aggiungono") : t("tolgono"), r: M(Math.abs(tot.bridge_rate)),
    e: tot.fy27_remediation > 0 ? t("fraseEquita", { x: M(tot.fy27_remediation) }) : "",
    f: i18n.number(tot.closing_fte, 0), df: i18n.number(Math.abs(df), 0), mf: df >= 0 ? t("piuFte") : t("menoFte"),
    h: hires === 0 ? "" : t(hires === 1 ? "fraseAss1" : "fraseAss", { n: i18n.number(hires, 0), x: M(tot.fy27_hiring_cost) }) });
}

function mostra() {
  const r = calcola(scenario), { tot } = r;
  const d = tot.fy27_cost / tot.fy26_cost - 1;
  $("kpis").innerHTML = [[t("kCosto"), M(tot.fy27_cost), ""], [t("kDelta", { b: nomeBase() }), `${d >= 0 ? "+" : "−"}${pct(Math.abs(d))}`, d > 0 ? "is-bad" : "is-good"],
    [t("kFte"), i18n.number(tot.fy27_fte, 0), ""], [t("kChiusura"), i18n.number(tot.closing_fte, 0), ""],
    [t("kAssunzioni"), `${i18n.number(tot.fy27_hires, 0)} · ${M(tot.fy27_hiring_cost)}`, ""]]
    .map(([k, v, c]) => `<div class="s-kpi ${c}"><div class="k">${esc(k)}</div><div class="v" style="font-size:26px">${v}</div></div>`).join("");
  $("frase").textContent = frase(scenario, r);
  $("stampa-meta").textContent = t("stampaMeta", { s: scenario.name, d: "Milan · Kraków · Munich · Barcelona", oggi: new Date().toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB") });
  const riga = (label, x, cls = "") => `<tr class="${cls}"><td class="l">${esc(label)}</td><td>${M(x.fy26_cost)}</td><td>${M(x.bridge_volume)}</td><td>${M(x.bridge_rate)}</td><td>${M(x.bridge_remediation)}</td><td><b>${M(x.fy27_cost)}</b></td></tr>`;
  $("ponte").innerHTML = `<tr><th class="l">${esc(t("hPaese"))}</th><th>${esc(t("hBase"))} (${esc(nomeBase())})</th><th>${esc(t("hVolume"))}</th><th>${esc(t("hTariffa"))}</th><th>${esc(t("hEquita"))}</th><th>${esc(t("hFy27"))}</th></tr>` +
    r.rows.map((x) => riga(CFG.entities[x.country], x)).join("") + (r.rows.length > 1 ? riga(t("hTotale"), tot, "tot") : "");
  grafico(r);
  confronto(r);
}

function serie(r) {
  const all = [{ name: scenario.name, mesi: r.mesi }, ...altri().map((s) => ({ name: s.name, mesi: calcola(s).mesi }))];
  return all.slice(0, 5);
}
// the saved scenarios other than the one on screen (the same levers, whatever the name)
const ordina = (x) => (x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, ordina(x[k])])) : x);
const leve = (s) => JSON.stringify(ordina({ ...s, name: "" }));
const altri = () => salvati.filter((s) => leve(s) !== leve(scenario));
function grafico(r) {
  const S = serie(r), W = 720, H = 260, l = 64, b = 28, top = 12, right = 12;
  const vals = S.flatMap((s) => s.mesi.map((m) => m[metrica]));
  let lo = Math.min(...vals), hi = Math.max(...vals);
  const pad = (hi - lo) * 0.15 || hi * 0.05 || 1; lo -= pad; hi += pad;
  const x = (m) => l + ((m - 1) / (CFG.months - 1)) * (W - l - right), y = (v) => top + (1 - (v - lo) / (hi - lo)) * (H - top - b);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((k) => lo + k * (hi - lo));
  const fmt = (v) => (metrica === "cost" ? M(v) : i18n.number(v, 0));
  const grid = ticks.map((v) => `<line x1="${l}" x2="${W - right}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line-soft)"/><text x="${l - 6}" y="${y(v) + 4}" text-anchor="end">${esc(fmt(v))}</text>`).join("");
  const xs = Array.from({ length: CFG.months }, (_, k) => k % 2 === 0 ? `<text x="${x(k + 1)}" y="${H - 8}" text-anchor="middle">${esc(meseNome(k + 1))}</text>` : "").join("");
  const lines = S.map((s, k) => `<polyline fill="none" stroke="${COLORI[k]}" stroke-width="${k ? 2 : 3}" ${k ? 'stroke-dasharray="6 4"' : ""} points="${s.mesi.map((m) => `${x(m.month)},${y(m[metrica])}`).join(" ")}"/>`).join("");
  $("grafico").innerHTML = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("mesi"))}">${grid}${xs}${lines}</svg>`;
  $("legenda").innerHTML = S.map((s, k) => `<span><i style="background:${COLORI[k]}"></i>${esc(s.name)}</span>`).join("");
}
document.querySelectorAll("#metrica button").forEach((bt) => bt.addEventListener("click", () => {
  metrica = bt.dataset.m;
  document.querySelectorAll("#metrica button").forEach((x) => x.setAttribute("aria-pressed", String(x === bt)));
  mostra();
}));

function confronto(r) {
  const righe = [{ s: scenario, r, corrente: true }, ...salvati.map((s, i) => ({ s, r: calcola(s), i })).filter(({ s }) => leve(s) !== leve(scenario))];
  $("confronto-sub").textContent = salvati.length ? t("confrontoSub") : t("confrontoVuoto");
  $("tab-confronto").innerHTML = `<tr><th class="l">${esc(t("hScenario"))}</th><th>${esc(t("hCosto"))}</th><th>${esc(t("hDelta"))}</th><th>${esc(t("hFteMedi"))}</th><th>${esc(t("hFteFine"))}</th><th>${esc(t("hAssunzioni"))}</th><th>${esc(t("hCostoAss"))}</th><th>${esc(t("hEquitaC"))}</th><th></th></tr>` +
    righe.map(({ s, r: x, corrente, i }) => {
      const d = x.tot.fy27_cost / x.tot.fy26_cost - 1;
      return `<tr><td class="l"><b>${esc(s.name)}</b>${corrente ? ` <span class="s-pill is-medium">●</span>` : ""}</td><td><b>${M(x.tot.fy27_cost)}</b></td><td>${d >= 0 ? "+" : "−"}${pct(Math.abs(d))}</td>
        <td>${i18n.number(x.tot.fy27_fte, 0)}</td><td>${i18n.number(x.tot.closing_fte, 0)}</td><td>${i18n.number(x.tot.fy27_hires, 0)}</td><td>${M(x.tot.fy27_hiring_cost)}</td><td>${M(x.tot.fy27_remediation)}</td>
        <td class="no-print">${corrente ? "" : `<button type="button" class="s-btn is-small" data-del="${i}">${esc(t("elimina"))}</button>`}</td></tr>`;
    }).join("");
  $("tab-confronto").querySelectorAll("[data-del]").forEach((b) => b.addEventListener("click", () => {
    salvati.splice(Number(b.dataset.del), 1); store.set(chiaveSalvati(), salvati); mostra();
  }));
}
$("salva").addEventListener("click", () => {
  // the same levers replace the saved copy; a different scenario with a name already used gets a number
  let nome = scenario.name, k = 2;
  while (salvati.some((s) => s.name === nome && leve(s) !== leve(scenario))) nome = `${scenario.name} (${k++})`;
  salvati = [...salvati.filter((s) => leve(s) !== leve(scenario)), JSON.parse(JSON.stringify({ ...scenario, name: nome }))].slice(-4);
  store.set(chiaveSalvati(), salvati);
  $("salva").textContent = `✓ ${t("salvato")}`;
  setTimeout(() => { $("salva").textContent = t("salva"); }, 1500);
  mostra();
});
$("stampa").addEventListener("click", () => print());

$("scarica-xlsx").addEventListener("click", () => {
  const tutti = [scenario, ...altri()];
  const ris = tutti.map((s) => ({ s, r: calcola(s) }));
  const leve = [[t("xLeve"), ...tutti.map((s) => s.name)],
    [t("lUscite"), ...tutti.map((s) => s.attrition_x)], [t("lSostituzioni"), ...tutti.map((s) => s.replacement)],
    [t("lCrescita"), ...tutti.map((s) => s.growth_x)], [t("lBlocco"), ...tutti.map((s) => (s.freeze_from ? meseNome(s.freeze_from) : t("nessuno")))],
    [t("lTth"), ...tutti.map((s) => s.time_to_hire)], [t("lMeseMerito"), ...tutti.map((s) => meseNome(s.merit_month))],
    ...dati.countries.map((c) => [`${t("lMeseMerito")} · ${L().paesi[c]} (%)`, ...tutti.map((s) => Math.round((s.merit[c] ?? dati.merit[c]) * 1000) / 10)]),
    [t("lEquita"), ...tutti.map((s) => (s.remediation_from ? meseNome(s.remediation_from) : t("nessuno")))],
    ...dati.countries.map((c) => [`${t("lEquita")} · ${L().paesi[c]} (€)`, ...tutti.map((s) => s.remediation[c] || 0)]),
    ...dati.countries.map((c) => [`${t("lRinnovi")} · ${L().paesi[c]} (%)`, ...tutti.map((s) => Math.round((s.renewals?.[c]?.[0] ?? 0) * 1000) / 10)]),
    ...dati.countries.map((c) => [`${t("lRinnovi")} · ${L().paesi[c]} · ${t("da")}`, ...tutti.map((s) => meseNome(s.renewals?.[c]?.[1] ?? CFG.renewal[c][1]))]),
    ...(dati.countries.includes("PL") ? [[t("lCambio"), ...tutti.map((s) => s.eur_pln ?? CFG.eur_pln)]] : [])];
  const sintesi = [[t("hScenario"), t("hPaese"), `${t("hBase")} (${nomeBase()})`, t("hVolume"), t("hTariffa"), t("hEquita"), t("hFy27"), t("hFteMedi"), t("hFteFine"), t("hAssunzioni"), t("hCostoAss")],
    ...ris.flatMap(({ s, r }) => [...r.rows.map((x) => ({ ...x, label: L().paesi[x.country] })), { ...r.tot, label: t("hTotale") }].map((x) =>
      [s.name, x.label, Math.round(x.fy26_cost), Math.round(x.bridge_volume), Math.round(x.bridge_rate), Math.round(x.bridge_remediation),
        Math.round(x.fy27_cost), Math.round(x.fy27_fte * 10) / 10, Math.round(x.closing_fte * 10) / 10, Math.round(x.fy27_hires * 10) / 10, Math.round(x.fy27_hiring_cost)]))];
  const mesi = [[t("hScenario"), t("xMese"), t("mFte"), t("mCosto")],
    ...ris.flatMap(({ s, r }) => r.mesi.map((m) => [s.name, meseNome(m.month), Math.round(m.fte * 10) / 10, Math.round(m.cost)]))];
  const frasi = ris.map(({ s, r }) => [frase(s, r)]);
  download(writeXlsx([
    { name: t("x_sintesi"), rows: sintesi, widths: [24, 14, 18, 14, 14, 12, 16, 12, 12, 12, 14] },
    { name: t("x_scenari"), rows: [...leve, [], [t("perCfo")], ...frasi], widths: [44, ...tutti.map(() => 22)] },
    { name: t("x_mesi"), rows: mesi, widths: [24, 12, 12, 16] },
    { name: t("x_costo"), rows: tabellaCosto().xlsx, widths: [46, 16, 16, 16, 16] },
  ]), `${i18n.lang === "it" ? "costo_personale" : "people_cost"}_FY2027.xlsx`, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
});

// ---- one employee -------------------------------------------------------------------------------------------------
function tabellaCosto() {
  const ral = Number($("k-ral").value) || 0, bonus = Number($("k-bonus").value) || 0, fte = Number($("k-fte").value) || 1;
  const gross = ral * fte + bonus, base = ral * fte;
  const per = CFG.countries.map((c) => ({ c, items: employerItems(c, gross, base, R), total: employerTotal(c, gross, base, R) }));
  const head = [t("rLordo"), ...per.map((p) => L().paesi[p.c])];
  const xlsx = [[`${t("kcRal")}: ${ral} · ${t("kcBonus")}: ${bonus} · ${t("kcFte")}: ${fte}`, ...per.map((p) => L().paesi[p.c])],
    [t("rLordo"), ...per.map(() => Math.round(gross * 100) / 100)],
    ...[...new Set(per.flatMap((p) => Object.keys(p.items)))].map((k) => [L().voci[k], ...per.map((p) => (k in p.items ? Math.round(p.items[k] * 100) / 100 : ""))]),
    [t("rTotale"), ...per.map((p) => Math.round(p.total * 100) / 100)]];
  return { per, gross, head, xlsx };
}
function mostraCosto() {
  const { per, gross } = tabellaCosto();
  $("tab-costo").innerHTML = `<tr><th class="l"></th>${per.map((p) => `<th>${esc(L().paesi[p.c])}</th>`).join("")}</tr>
    <tr><td class="l">${esc(t("rLordo"))}</td>${per.map(() => `<td>${i18n.money(gross, 0)}</td>`).join("")}</tr>
    <tr><td class="l">${esc(t("rContributi"))}</td>${per.map((p) => `<td><b>${i18n.money(p.total - gross, 0)}</b>${Object.entries(p.items).map(([k, v]) => `<div class="s-why">${esc(L().voci[k])}: ${i18n.money(v, 0)}</div>`).join("")}</td>`).join("")}</tr>
    <tr class="tot"><td class="l">${esc(t("rTotale"))}</td>${per.map((p) => `<td>${i18n.money(p.total, 0)}</td>`).join("")}</tr>
    <tr><td class="l">${esc(t("rPct"))}</td>${per.map((p) => `<td>${gross ? `+${pct(p.total / gross - 1)}` : "–"}</td>`).join("")}</tr>`;
  const W = 720, row = 40, lab = 90, H = per.length * row + 6, max = Math.max(...per.map((p) => p.total), 1), sc = (W - lab - 110) / max;
  $("grafico-costo").innerHTML = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("costoTitolo"))}">${per.map((p, i) => {
    const y = i * row + 4, g = gross * sc, o = (p.total - gross) * sc;
    return `<text x="0" y="${y + 19}" style="font-weight:600;fill:var(--ink)">${esc(L().paesi[p.c])}</text>
      <rect x="${lab}" y="${y}" width="${g}" height="28" rx="5" fill="var(--line)"/>
      <rect x="${lab + g}" y="${y}" width="${o}" height="28" rx="5" fill="var(--accent)"/>
      <text x="${lab + g + o + 8}" y="${y + 19}" style="font-weight:600;fill:var(--ink)">${esc(i18n.money(p.total, 0))}</text>`;
  }).join("")}</svg>`;
  $("legenda-costo").innerHTML = `<span><i style="background:var(--line);height:12px;width:12px"></i>${esc(t("lordo"))}</span><span><i style="background:var(--accent);height:12px;width:12px"></i>${esc(t("oneri"))}</span>`;
}
["k-ral", "k-bonus", "k-fte"].forEach((id) => $(id).addEventListener("input", mostraCosto));

// ---- the outlook and the headcount plan -----------------------------------------------------------------------
let obiettivi = { ...CFG.plan_target };
const reparti = () => [...new Set(dati.cells.map((c) => c.department))];
function scriviObiettivi() {
  $("obiettivi").innerHTML = reparti().map((d) => `<label><span>${esc(d)} %</span><input type="number" data-obiettivo="${esc(d)}" step="1" min="-50" max="100" value="${Math.round((obiettivi[d] ?? 0) * 1000) / 10}" aria-label="${esc(`${t("obiettiviTitolo")} · ${d}`)}"></label>`).join("");
  document.querySelectorAll("[data-obiettivo]").forEach((i) => i.addEventListener("input", () => {
    obiettivi = { ...obiettivi, [i.dataset.obiettivo]: Number(i.value) / 100 };
    mostraPiano();
  }));
}
function calcolaPiano() {
  const base = CFG.scenarios[0];
  const p = { months: CFG.months, merit_month: CFG.merit_month, time_to_hire: CFG.time_to_hire,
    merit: Object.fromEntries(dati.countries.map((c) => [c, dati.merit[c]])),
    cost_per_hire: Object.fromEntries(dati.countries.map((c) => [c, dati.cost_per_hire[c]])),
    remediation: {}, eur_pln: CFG.eur_pln, renewal: {} };
  const closed = SAMPLE.closed;
  const budget = forecast(dati.cells, base, p).months;
  const ol = outlook(dati.cells, closed, base, p);
  const pl = plan(ol, obiettivi, p);
  const rows = outlookSummary(budget, ol, pl, p).sort((x, y) => CFG.countries.indexOf(x.country) - CFG.countries.indexOf(y.country));
  const tot = {};
  for (const r of rows) for (const [k, v] of Object.entries(r)) if (typeof v === "number") tot[k] = (tot[k] || 0) + v;
  return { rows, tot, ol, pl, hMese: pl.cells.reduce((s, c) => s + c.monthly_hires, 0), primo: pl.cells[0]?.first_month ?? 1 };
}
function mostraPiano() {
  const { rows, tot, ol, pl, hMese, primo } = calcolaPiano();
  const meseChiuso = ol.k ? new Date(Date.UTC(2026, 5 + ol.k, 1)).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { month: "long", timeZone: "UTC" }) : t("oggi");
  $("piano-sub").textContent = t("pianoSubEsempio", { m: meseChiuso });
  const segno = (x) => `${x > 0 ? "+" : x < 0 ? "−" : ""}${M(Math.abs(x))}`;
  $("kpi-piano").innerHTML = [[t("kpBudget"), M(tot.budget_payroll), ""], [t("kpOutlook"), M(tot.outlook_payroll), ""],
    [t("kpScarto"), segno(tot.variance), tot.variance > 0 ? "is-bad" : "is-good"], [t("kpObiettivo"), i18n.number(tot.plan_target, 0), ""],
    [t("kpAssMese"), i18n.number(hMese, 1), ""], [t("kpPiano"), segno(tot.plan_vs_outlook), ""]]
    .map(([k, v, c]) => `<div class="s-kpi ${c}"><div class="k">${esc(k)}</div><div class="v" style="font-size:26px">${v}</div></div>`).join("");
  const args = { m: meseChiuso, o: M(tot.outlook_payroll), v: M(Math.abs(tot.variance)), sopra: tot.variance >= 0 ? t("sopra") : t("sotto"),
    vv: tot.volume >= 0 ? t("aggiunge") : t("toglie"), vol: M(Math.abs(tot.volume)), rv: tot.rate >= 0 ? t("aggiunge") : t("toglie"),
    rate: M(Math.abs(tot.rate)), f: i18n.number(tot.plan_target, 0), h: i18n.number(hMese, 1), da: new Date(Date.UTC(2026, 5 + Math.min(primo, CFG.months), 1)).toLocaleDateString(i18n.lang === "it" ? "it-IT" : "en-GB", { month: "long", year: "numeric", timeZone: "UTC" }),
    x: M(tot.plan_vs_outlook) };
  $("frase-piano").textContent = t(hMese > 0.05 ? "frasePiano" : "frasePianoNessuna", args);
  const assMese = (c) => pl.cells.filter((x) => x.country === c).reduce((s, x) => s + x.monthly_hires, 0);
  const riga = (label, x, h, cls = "") => `<tr class="${cls}"><td class="l">${esc(label)}</td><td>${M(x.budget_payroll)}</td><td><b>${M(x.outlook_payroll)}</b></td><td>${segno(x.variance)}</td><td>${segno(x.volume)}</td><td>${segno(x.rate)}</td><td>${i18n.number(x.plan_target, 0)}</td><td>${i18n.number(x.outlook_closing, 0)}</td><td>${i18n.number(h, 1)}</td><td>${segno(x.plan_vs_outlook)}</td></tr>`;
  $("tab-piano").innerHTML = `<tr><th class="l">${esc(t("hPaese"))}</th><th>${esc(t("hBudget"))}</th><th>${esc(t("hOutlook"))}</th><th>${esc(t("hScarto"))}</th><th>${esc(t("hVolume"))}</th><th>${esc(t("hTariffa"))}</th><th>${esc(t("hObiettivo"))}</th><th>${esc(t("hFteOutlook"))}</th><th>${esc(t("hAssMese"))}</th><th>${esc(t("hPianoCosto"))}</th></tr>` +
    rows.map((x) => riga(CFG.entities[x.country], x, assMese(x.country))).join("") +
    (rows.length > 1 ? riga(t("hTotale"), tot, hMese, "tot") : "");
}

// ---- views --------------------------------------------------------------------------------------------------------
document.querySelectorAll("#viste button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("#viste button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  $("vista-scenari").style.display = b.dataset.v === "scenari" ? "block" : "none";
  $("vista-costo").style.display = b.dataset.v === "costo" ? "block" : "none";
  $("vista-piano").style.display = b.dataset.v === "piano" ? "block" : "none";
  history.replaceState(null, "", b.dataset.v === "scenari" ? location.pathname + location.search : `#${b.dataset.v}`);
}));
const vistaDaHash = () => (["#costo", "#piano"].includes(location.hash) ? location.hash.slice(1) : "scenari");
const daHash = () => document.querySelector(`#viste button[data-v="${vistaDaHash()}"]`).click();
addEventListener("hashchange", daHash);
if (vistaDaHash() !== "scenari") daHash();

i18n.apply();
function tutto() {
  const nomeAttuale = scenario.name, preimpostato = CFG.scenarios.find((s) => Object.values(UI).some((u) => u.preset[s.name] === nomeAttuale));
  if (preimpostato) scenario.name = L().preset[preimpostato.name];
  scriviDati(); scriviLeve(); mostra(); mostraCosto(); scriviObiettivi(); mostraPiano();
}
i18n.onChange(tutto);
tutto();
