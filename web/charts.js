// The page's charts, drawn as SVG from the figures on screen. Every value is also in a table on the same page.
const round = (x) => Math.round(x * 10) / 10;
export function ticks(lo, hi, n = 4) {
  const raw = (hi - lo) / n || 1, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((k) => k * p).find((s) => s >= raw), out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-9; v += step) out.push(v);
  return out;
}
const L = 76, RIGHT = 8;
// Drawn at the width it is shown, so that the letters keep their size on a phone too.
const small = () => innerWidth < 600;
// Month names under the chart; the year goes on a second line, only where it changes.
const under = (labels, x, y, esc) => labels.map(([m, year], i) => (small() && i % 2 ? "" : `<text x="${round(x(i))}" y="${y}" text-anchor="middle">${esc(m)}${year ? `<tspan x="${round(x(i))}" dy="15" class="lab">${esc(year)}</tspan>` : ""}</text>`)).join("");

// Cost of each month as columns, closed months in ink, with the approved budget as a dashed line.
export function columns({ labels, values, closed = 0, budget, fmt, tip, title, esc, wide }) {
  const W = small() ? 340 : wide ? 1040 : 560, H = 290, T = 14, B = 42, hi = Math.max(...values, ...(budget || []), 1) * 1.05, y = (v) => T + (1 - v / hi) * (H - T - B);
  const band = (W - L - RIGHT) / values.length, w = Math.min(wide && !small() ? 40 : 26, band - 6), x = (i) => L + band * i + band / 2;
  const grid = ticks(0, hi).map((v) => `<line x1="${L}" x2="${W - RIGHT}" y1="${round(y(v))}" y2="${round(y(v))}" stroke="var(--line-soft)"/><text x="${L - 8}" y="${round(y(v)) + 4}" text-anchor="end">${esc(fmt(v))}</text>`).join("");
  const bars = values.map((v, i) => { const h = Math.max(0, y(0) - y(v)), r = Math.min(4, h); return `<path fill="var(--${i < closed ? "actual" : "forecast"})" d="M${round(x(i) - w / 2)},${round(y(0))}v${-round(h - r)}q0,${-r} ${r},${-r}h${round(w - 2 * r)}q${r},0 ${r},${r}v${round(h - r)}z"/>`; }).join("");
  const line = budget ? `<path fill="none" stroke="var(--ink-2)" stroke-width="1.5" stroke-dasharray="6 4" d="${budget.map((v, i) => `M${round(L + band * i)},${round(y(v))}h${round(band)}`).join("")}"/>` : "";
  const hit = values.map((_, i) => `<rect data-tip="${esc(tip(i))}" x="${round(L + band * i)}" y="${T}" width="${round(band)}" height="${H - T - B}" fill="transparent"/>`).join("") + under(labels, x, H - 23, esc);
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${grid}${bars}${line}${hit}</svg>`;
}

// From today's staff to the cost of the year: each step starts where the one before ends.
export function waterfall({ steps, fmt, signed, title, esc }) {
  const over = small(), rowH = over ? 54 : 36, lab = over ? 0 : 206, W2 = over ? 340 : 560, H = steps.length * rowH + 6;
  let at = 0;
  const spans = steps.map((s) => { const a = s.whole ? 0 : at, b = s.whole ? s.value : at + s.value; at = b; return { ...s, a, b }; });
  const inner = spans.filter((s) => !s.whole).flatMap((s) => [s.a, s.b]), all = [...inner, ...spans.filter((s) => s.whole).map((s) => s.b)];
  const top = Math.max(...all, 1), low = Math.min(...all), from = Math.max(0, low - (top - low) * 0.6 - top * 0.004), x = (v) => lab + ((Math.max(v, from) - from) / (top - from || 1)) * (W2 - lab - 98);
  return `<svg class="chart" viewBox="0 0 ${W2} ${H}" role="img" aria-label="${esc(title)}">${spans.map((s, i) => {
    const y = i * rowH + (over ? 24 : 7), x1 = Math.min(x(s.a), x(s.b)), x2 = Math.max(x(s.a), x(s.b)), text = s.whole ? fmt(s.value) : signed(s.value);
    const next = i + 1 < spans.length ? `<line x1="${round(x(s.b))}" x2="${round(x(s.b))}" y1="${y + 22}" y2="${y + rowH}" stroke="var(--line)"/>` : "";
    return `<text x="0" y="${y + (over ? -6 : 16)}" class="${s.whole ? "lab" : ""}" style="font-size:14px">${esc(s.label)}</text><rect ${Math.abs(s.value) < 0.5 ? 'opacity="0"' : ""} data-tip="${esc(`${s.label}\n${text}`)}" x="${round(x1)}" y="${y}" width="${round(Math.max(2, x2 - x1))}" height="22" rx="3" fill="var(--${s.whole ? "whole" : s.value >= 0 ? "up" : "down"})"/>${next}<text x="${round(x2 + 8)}" y="${y + 16}" class="lab" style="font-size:14px">${esc(text)}</text>`;
  }).join("")}</svg>`;
}

// One line per scenario. The axis does not start at zero and says so by its labels: the point is the difference.
export function lines({ labels, series, fmt, title, esc }) {
  const W = small() ? 340 : 1040, H = 310, T = 14, B = 42, all = series.flatMap((s) => s.values), pad = (Math.max(...all) - Math.min(...all)) * 0.12 || Math.max(...all) * 0.03 || 1;
  const lo = Math.max(0, Math.min(...all) - pad), hi = Math.max(...all) + pad, band = (W - L - RIGHT) / labels.length, x = (i) => L + band * i + band / 2, y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
  const grid = ticks(lo, hi).map((v) => `<line x1="${L}" x2="${W - RIGHT}" y1="${round(y(v))}" y2="${round(y(v))}" stroke="var(--line-soft)"/><text x="${L - 8}" y="${round(y(v)) + 4}" text-anchor="end">${esc(fmt(v))}</text>`).join("");
  const paths = series.map((s, k) => `<polyline fill="none" stroke="var(--s${k + 1})" stroke-width="${k ? 2 : 3}" ${["", 'stroke-dasharray="8 4"', 'stroke-dasharray="2 4"', 'stroke-dasharray="12 4 2 4"'][k]} stroke-linejoin="round" points="${s.values.map((v, i) => `${round(x(i))},${round(y(v))}`).join(" ")}"/>`).reverse().join("");
  const hit = labels.map((m, i) => `<rect data-tip="${esc([m.join(" "), ...series.map((s) => `${s.name}: ${fmt(s.values[i])}`)].join("\n"))}" x="${round(L + band * i)}" y="${T}" width="${round(band)}" height="${H - T - B}" fill="transparent"/>`).join("") + under(labels, x, H - 23, esc);
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${grid}${paths}${hit}</svg>`;
}
