// The model's engine in the browser: a line-by-line twin of src/employer_cost.py and of forecast() and summary() in
// src/model.py. tests/js/check_engine.mjs runs it on the cases the model computed (tests/fixtures/js_vectors.json)
// and CI fails at the first difference. Nothing here touches the page or the network.

// ---- What one employee costs (employer_cost.items / total) ---------------------------------------------------
export function employerItems(country, gross, base, R) {
  base = base ?? gross;
  if (country === "IT") return { social: gross * R.IT_IVS + gross * R.IT_OTHER, tfr: base / R.TFR_DIVISOR };
  if (country === "PL") {
    const capped = Math.min(gross, R.PL_CAP_PLN / R.EUR_PLN);
    return { pension_disability: capped * R.PL_PENSION + capped * R.PL_DISABILITY, accident: gross * R.PL_ACCIDENT,
      funds: gross * R.PL_LABOUR_FUND + gross * R.PL_FGSP, ppk: gross * R.PL_PPK * R.PPK_PARTICIPATION };
  }
  if (country === "DE") {
    const rv = Math.min(gross, R.DE_CAP_PENSION), kv = Math.min(gross, R.DE_CAP_HEALTH);
    return { pension_unemployment: rv * R.DE_PENSION + rv * R.DE_UNEMPLOYMENT,
      health_care: kv * (R.DE_HEALTH + R.DE_HEALTH_EXTRA) + kv * R.DE_CARE,
      levies: rv * R.DE_INSOLVENCY + rv * R.DE_U2, accident: gross * R.DE_ACCIDENT };
  }
  if (country === "ES") {
    const b = Math.min(gross, R.ES_CAP), bands = R.ES_SOLIDARITY;
    let solidarity = 0;
    bands.forEach(([floor, rate], k) => {
      const top = k + 1 < bands.length ? bands[k + 1][0] : Infinity;
      solidarity += Math.max(0, Math.min(gross, top) - floor) * rate;
    });
    return { common_mei: b * R.ES_COMMON + b * R.ES_MEI,
      unemployment_funds: b * R.ES_UNEMPLOYMENT + b * R.ES_FOGASA + b * R.ES_TRAINING,
      accident: b * R.ES_ACCIDENT, solidarity };
  }
  throw new Error(`no employer-cost rules for ${country}`);
}

export function employerTotal(country, gross, base, R) {
  let out = gross;
  for (const v of Object.values(employerItems(country, gross, base, R))) out += v;
  return out;
}

export function marginalRemediationCost(country, amount, roster, R, bonusTargets) {
  if (!amount) return 0;
  if (!Array.isArray(roster) || !roster.length) throw new Error("employee roster is required to price remediation");
  const employees = roster.filter((r) => r.country === country);
  const grossTotal = employees.reduce((sum, r) => sum + r.gross, 0);
  if (!employees.length || grossTotal <= 0) throw new Error("cannot allocate remediation for " + country);
  return employees.reduce((sum, r) => {
    const grossDelta = amount * r.gross / grossTotal;
    const bonusRate = bonusTargets[r.job_level] ?? 0;
    const baseDelta = grossDelta / (1 + bonusRate);
    return sum + employerTotal(country, r.gross + grossDelta, r.base + baseDelta, R)
      - employerTotal(country, r.gross, r.base, R);
  }, 0);
}

// ---- A client's roster: cells of country and department, with FTE and loaded cost per FTE ---------------------
// rows: { country, department, fte, base (annual salary at full time), bonus (annual) }
export function cellsFromRoster(rows, R) {
  const cells = new Map();
  for (const r of rows) {
    const gross = r.base * r.fte + r.bonus;
    const loaded = employerTotal(r.country, gross, r.base * r.fte, R);
    const k = `${r.country}\u0000${r.department}`;
    if (!cells.has(k)) cells.set(k, { country: r.country, department: r.department, fte: 0, cost: 0 });
    const c = cells.get(k);
    c.fte += r.fte; c.cost += loaded;
  }
  return [...cells.values()].map((c) => ({ ...c, rate: c.cost / c.fte }));
}

// ---- FY2027 month by month (model.forecast) -----------------------------------------------------------------------
// cells: { country, department, fte, rate, attrition (a year), growth (a year) }
// scenario: { attrition_x, replacement, growth_x, freeze_from, remediation_from, renewal (0/1), eur_pln }
// p: { months, merit: {country}, merit_month, time_to_hire, cost_per_hire: {country}, remediation: {country},
//      remediation_roster, bonus_target, rules, eur_pln, renewal: {country: [rise, from month]} }
// Polish pay is set in zloty, so its euro cost scales with the exchange rate (model.fx_factor).
const fxFactor = (country, eurPln, p) => (country === "PL" && eurPln ? p.eur_pln / eurPln : 1);
const renewalOf = (country, on, p) => {
  const [rise, month] = (p.renewal && p.renewal[country]) || [0, 0];
  return on ? [rise, month] : [0, month];
};

export function forecast(cells, scenario, p) {
  const months = [];
  for (const s of cells) {
    const a = (s.attrition * scenario.attrition_x) / 12;
    const g = s.growth * scenario.growth_x;
    const fx = fxFactor(s.country, scenario.eur_pln, p);
    const [rise, riseFrom] = renewalOf(s.country, scenario.renewal, p);
    let prev = s.fte;
    const hist = [];
    for (let m = 1; m <= p.months; m++) {
      const leavers = prev * a;
      const backfill = m > p.time_to_hire ? hist[m - 1 - p.time_to_hire] : s.fte * a;
      const frozen = scenario.freeze_from > 0 && m >= scenario.freeze_from;
      const hires = frozen ? 0 : backfill * scenario.replacement + (s.fte * g) / 12;
      const fte = prev - leavers + hires;
      const rate = s.rate * fx * (1 + (p.merit[s.country] ?? 0) * (m >= p.merit_month ? 1 : 0))
        * (1 + rise * (riseFrom > 0 && m >= riseFrom ? 1 : 0));
      months.push({ country: s.country, department: s.department, month: m, leavers, hires, fte,
        cost: (fte * rate) / 12, hiring_cost: hires * (p.cost_per_hire[s.country] ?? 0) });
      hist.push(leavers);
      prev = fte;
    }
  }
  const countries = [...new Set(cells.map((c) => c.country))];
  const remediation = [];
  for (const c of countries) {
    const marginalCost = marginalRemediationCost(c, p.remediation[c] ?? 0, p.remediation_roster ?? [],
      p.rules, p.bonus_target ?? {});
    for (let m = 1; m <= p.months; m++) {
      remediation.push({ country: c, month: m, remediation: scenario.remediation_from > 0 && m >= scenario.remediation_from
        ? (marginalCost * fxFactor(c, scenario.eur_pln, p)) / 12 : 0 });
    }
  }
  return { months, remediation };
}

// ---- The year by entity, with the bridge from the baseline (model.summary) ---------------------------------------
// baseline: { country: { fte (average), cost (a year) } }
const sum = (xs) => xs.reduce((s, x) => s + x, 0);
export function summary({ months, remediation }, baseline, p) {
  const countries = [...new Set(months.map((r) => r.country))];
  return countries.map((c) => {
    const fy = months.filter((r) => r.country === c);
    const byMonth = [];
    for (let m = 1; m <= p.months; m++) byMonth.push(sum(fy.filter((r) => r.month === m).map((r) => r.fte)));
    const a_fte = baseline[c].fte, a_cost = baseline[c].cost;
    const f_fte = sum(byMonth) / p.months, f_cost = sum(fy.map((r) => r.cost));
    const rem = sum(remediation.filter((r) => r.country === c).map((r) => r.remediation));
    const a_rate = a_cost / a_fte, f_rate = f_cost / f_fte;
    return { country: c, fy26_fte: a_fte, fy26_cost: a_cost, fy27_fte: f_fte, closing_fte: byMonth[p.months - 1],
      fy27_payroll: f_cost, fy27_remediation: rem, fy27_cost: f_cost + rem, fy27_hires: sum(fy.map((r) => r.hires)),
      fy27_hiring_cost: sum(fy.map((r) => r.hiring_cost)), bridge_volume: (f_fte - a_fte) * a_rate,
      bridge_rate: (f_rate - a_rate) * f_fte, bridge_remediation: rem };
  });
}

// ---- FY2027 after the closed months (model.outlook) ---------------------------------------------------------------
// closed: [{ country, department, month, fte, leavers, hires, cost }], the months that have closed (none: the base case)
// base: the base scenario. Attrition becomes the closed months' leavers over FTE, cost per FTE the last month's run-rate.
export function outlook(cells, closed, base, p) {
  const k = closed.length ? Math.max(...closed.map((r) => r.month)) : 0;
  const months = [], out = [];
  for (const s of cells) {
    const y = new Map(closed.filter((r) => r.country === s.country && r.department === s.department).map((r) => [r.month, r]));
    let a, rate0;
    if (k > 0) {
      const ys = [...y.values()].sort((u, v) => u.month - v.month);
      a = sum(ys.map((r) => r.leavers)) / sum(ys.map((r) => r.fte));
      rate0 = (y.get(k).cost * 12) / y.get(k).fte;
    } else {
      a = (s.attrition * base.attrition_x) / 12;
      rate0 = s.rate;
    }
    const g = s.growth * base.growth_x;
    const merit = p.merit[s.country] ?? 0;
    out.push({ country: s.country, department: s.department, opening: s.fte, attrition: a, rate0 });
    let prev = s.fte;
    const hist = [];
    for (let m = 1; m <= p.months; m++) {
      let leavers, hires, fte, cost;
      if (m <= k) ({ leavers, hires, fte, cost } = y.get(m));
      else {
        leavers = prev * a;
        const backfill = m > p.time_to_hire ? hist[m - 1 - p.time_to_hire] : s.fte * a;
        hires = backfill * base.replacement + (s.fte * g) / 12;
        fte = prev - leavers + hires;
        cost = (fte * ((rate0 * (1 + merit * (m >= p.merit_month ? 1 : 0))) / (1 + merit * (k >= p.merit_month ? 1 : 0)))) / 12;
      }
      months.push({ country: s.country, department: s.department, month: m, actual: m <= k, leavers, hires, fte, cost,
        hiring_cost: hires * (p.cost_per_hire[s.country] ?? 0) });
      hist.push(leavers);
      prev = fte;
    }
  }
  return { months, cells: out, k };
}

// ---- The headcount plan (model.plan) ------------------------------------------------------------------------------
// targets: { department: change in FTE by June 2027 against June 2026 }. The outlook's hires until a search started
// now can fill a post, then h a month: h = (target - F x q^n) x a / (1 - q^n), q = 1 - a; none if FTE stays at or above target without hiring.
export function plan(ol, targets, p) {
  const k = ol.k, first = k + p.time_to_hire, n = p.months - first;
  const key = (r) => `${r.country}\u0000${r.department}\u0000${r.month}`;
  const om = new Map(ol.months.map((r) => [key(r), r]));
  const months = [], cells = [];
  for (const c of ol.cells) {
    const target = c.opening * (1 + (targets[c.department] ?? 0));
    const a = c.attrition;
    const fp = first > 0 ? om.get(key({ ...c, month: Math.min(first, p.months) })).fte : c.opening;
    let h;
    if (n <= 0) h = 0;
    else if (a > 0) h = Math.max(0, ((target - fp * (1 - a) ** n) * a) / (1 - (1 - a) ** n));
    else h = Math.max(0, (target - fp) / n);
    const merit = p.merit[c.country] ?? 0;
    cells.push({ country: c.country, department: c.department, target, monthly_hires: h, first_month: first + 1 });
    let prev = c.opening;
    for (let m = 1; m <= p.months; m++) {
      const o = om.get(key({ ...c, month: m }));
      let leavers, hires, fte, cost;
      if (m <= first) ({ leavers, hires, fte, cost } = o);
      else {
        leavers = prev * a;
        hires = h;
        fte = prev - leavers + hires;
        cost = (fte * ((c.rate0 * (1 + merit * (m >= p.merit_month ? 1 : 0))) / (1 + merit * (k >= p.merit_month ? 1 : 0)))) / 12;
      }
      months.push({ country: c.country, department: c.department, month: m, leavers, hires, fte, cost,
        hiring_cost: hires * (p.cost_per_hire[c.country] ?? 0) });
      prev = fte;
    }
  }
  return { months, cells };
}

// ---- Outlook against budget, and what the plan adds (model.outlook_summary) --------------------------------------
export function outlookSummary(budgetMonths, ol, pl, p) {
  const countries = [...new Set(ol.cells.map((c) => c.country))];
  const avgFte = (rows) => {
    const by = [];
    for (let m = 1; m <= p.months; m++) by.push(sum(rows.filter((r) => r.month === m).map((r) => r.fte)));
    return sum(by) / p.months;
  };
  const closing = (rows) => sum(rows.filter((r) => r.month === p.months).map((r) => r.fte));
  return countries.map((c) => {
    const b = budgetMonths.filter((r) => r.country === c), o = ol.months.filter((r) => r.country === c);
    const pm = pl.months.filter((r) => r.country === c);
    const bFte = avgFte(b), oFte = avgFte(o), pFte = avgFte(pm);
    const bCost = sum(b.map((r) => r.cost)), oCost = sum(o.map((r) => r.cost)), pCost = sum(pm.map((r) => r.cost));
    const bRate = bCost / bFte, oRate = oCost / oFte;
    return { country: c, budget_fte: bFte, budget_payroll: bCost, budget_closing: closing(b),
      budget_hiring_cost: sum(b.map((r) => r.hiring_cost)),
      ytd_budget: sum(b.filter((r) => r.month <= ol.k).map((r) => r.cost)),
      ytd_actual: sum(o.filter((r) => r.month <= ol.k).map((r) => r.cost)),
      outlook_fte: oFte, outlook_payroll: oCost, outlook_closing: closing(o),
      outlook_hiring_cost: sum(o.map((r) => r.hiring_cost)),
      variance: oCost - bCost, volume: (oFte - bFte) * bRate, rate: (oRate - bRate) * oFte,
      plan_target: sum(pl.cells.filter((r) => r.country === c).map((r) => r.target)), plan_closing: closing(pm),
      plan_fte: pFte, plan_hires: sum(pm.map((r) => r.hires)), plan_hiring_cost: sum(pm.map((r) => r.hiring_cost)),
      plan_payroll: pCost, plan_vs_outlook: pCost - oCost };
  });
}

// The month totals a chart needs: FTE at month end and cost in the month, across every entity.
export function monthly({ months, remediation }, p) {
  const out = [];
  for (let m = 1; m <= p.months; m++) {
    const rows = months.filter((r) => r.month === m);
    out.push({ month: m, fte: sum(rows.map((r) => r.fte)),
      cost: sum(rows.map((r) => r.cost)) + sum(remediation.filter((r) => r.month === m).map((r) => r.remediation)) });
  }
  return out;
}

export function number(v, decimalComma) {
  if (typeof v === "number") return v;
  let t = String(v ?? "").replace(/[\s€$£%]|zł|PLN|EUR/gi, "");
  if (t === "") return 0;
  if (decimalComma) t = t.replace(/\./g, "").replace(",", ".");
  else if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(t)) t = t.replace(/,/g, "");
  const n = Number(t);
  if (Number.isNaN(n)) throw new Error(`not a number: "${v}"`);
  return n;
}
