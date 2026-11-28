// Chart builders for the relief engine. Each takes data and returns build(W, B, theme) → { H, prisms, labels, flat }.
// B is the bleed above and below the drawing, so prisms can rise past the edge without being cut.
import { mix, rect } from "./relief.js";
import { MON, WEEKDAY, RING, day, fmt, hour, maxOf } from "./format.js";

const mono = (w = 500, s = 12) => `${w} ${s}px 'DM Mono', ui-monospace, monospace`;
const display = (s = 15) => `760 ${s}px 'Bricolage Grotesque Variable', system-ui, sans-serif`;

/** The year ring: one spike per day around a circle, coloured by month; your 24 hours lie flat in the middle. */
export const yearRing = (days, hours) => (W, B, t) => {
  const H = Math.round(Math.min(760, Math.max(380, W * 0.68))), cx = W / 2, cy = B + H / 2;
  const R0 = Math.min(W, H) * 0.19, n = days.length, dw = Math.PI / n * 0.8, top = maxOf(days.map(d => d.v));
  const m0 = days[0]?.m ?? 0, col = d => RING[((d.m - m0) % 12 + 12) % RING.length];
  const prisms = [], labels = [], flat = [];
  days.forEach((d, i) => {
    const a = (i / n) * 2 * Math.PI - Math.PI / 2, f = Math.sqrt(d.v / top), r1 = R0 + 4 + R0 * 1.05 * f;
    const pt = (r, th) => [cx + r * Math.cos(th), cy + r * Math.sin(th)];
    prisms.push({
      pts: [pt(R0, a - dw), pt(r1, a - dw), pt(r1, a + dw), pt(R0, a + dw)],
      e: d.v ? 6 + 120 * f : 1, col: d.v ? col(d) : t.dim, glow: d.v === top ? 1.18 : 1,
      tip: `${day(d.k)}: ${d.v ? fmt(d.v) + " prompts" : "no prompts"}`,
    });
  });
  const hmax = maxOf(hours), blob = [];
  for (let i = 0; i < 96; i++) {
    const h = i / 4, h0 = Math.floor(h) % 24, h1 = (h0 + 1) % 24, f = h - Math.floor(h);
    const v = hours[h0] * (1 - f) + hours[h1] * f, a = (h / 24) * 2 * Math.PI - Math.PI / 2, r = R0 * (0.18 + 0.7 * v / hmax);
    blob.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
  }
  flat.push({ pts: blob, fill: "rgba(255,92,168,.22)", stroke: t.alt, lw: 2 });
  // month names outside the ring, only for months with enough days to own an arc
  const seen = new Map();
  days.forEach((d, i) => { const k = d.k.slice(0, 7); seen.set(k, [...(seen.get(k) || []), i]); });
  if (seen.size <= 14) for (const [k, idx] of seen) {
    if (idx.length < 12) continue;
    const mid = (idx[0] + idx.at(-1)) / 2, a = (mid / n) * 2 * Math.PI - Math.PI / 2, r = R0 * 2.38;
    labels.push({ t: MON[+k.slice(5) - 1], x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) + 4, col: col(days[idx[0]]), font: mono(500, 13) });
  }
  labels.push({ t: "your 24 hours", x: cx, y: cy + 4, alpha: 0.85 });
  return { H, prisms, labels, flat };
};

/** Vertical towers. rows: [{label, v, shown?, hl?}]. The highlighted tower is solid ink, the rest a quieter tone. */
export const towers = (rows, opt = {}) => (W, B, t) => {
  const H = opt.H || Math.round(Math.min(320, Math.max(220, W * 0.3))), pad = opt.pad ?? 36, top = opt.max || maxOf(rows.map(r => r.v));
  const slot = (W - 2 * pad) / rows.length, bw = slot * (opt.bw || 0.56), base = B + H - 36, maxh = H - 92;
  const prisms = [], labels = [];
  rows.forEach((r, i) => {
    const h = Math.max(3, maxh * r.v / top), x = pad + i * slot + (slot - bw) / 2, e = 8 + (opt.lift || 70) * r.v / top;
    prisms.push({ pts: rect(x, base - h, bw, h), e, col: r.hl ? (opt.hlCol || t.fg) : (opt.col || mix(t.ground, t.fg, 0.32)), tip: r.tip || `${r.label}: ${r.shown ?? fmt(r.v)}` });
    labels.push({ t: r.label, x: x + bw / 2, y: base + 22, z: e, font: mono(r.hl ? 700 : 500, rows.length > 9 ? 11 : 12) });
    if (r.hl || opt.values !== false) labels.push({ t: r.shown ?? fmt(r.v), x: x + bw / 2, y: base - h - 10, z: e, font: mono(r.hl ? 700 : 500, 13) });
  });
  return { H, prisms, labels };
};

/** Horizontal bars with the label above each one. rows: [{label, v, shown?, hl?}]. `log` spaces values on a log scale. */
export const bars = (rows, opt = {}) => (W, B, t) => {
  const pad = 4, row = opt.row || 46, bh = opt.bh || 16, H = rows.length * row + 8;
  const scale = opt.log ? v => Math.log10(Math.max(1, v)) / Math.log10(opt.max || maxOf(rows.map(r => r.v))) : v => v / (opt.max || maxOf(rows.map(r => r.v)));
  const prisms = [], labels = [], flat = [];
  rows.forEach((r, i) => {
    const y = B + i * row + 22, w = Math.max(4, (W - 2 * pad) * Math.max(0, Math.min(1, scale(r.v))));
    if (r.ghost) flat.push({ pts: rect(pad, y, w, bh), stroke: t.fg, lw: 1.5 });
    else prisms.push({ pts: rect(pad, y, w, bh), e: 10 + 26 * scale(r.v), col: r.hl ? t.fg : mix(t.ground, t.fg, 0.38), tip: `${r.label}: ${r.shown ?? fmt(r.v)}` });
    labels.push({ t: r.label, x: pad, y: y - 8, align: "start", font: display(15) });
    labels.push({ t: r.shown ?? fmt(r.v), x: W - pad, y: y - 8, align: "end", font: mono(r.hl ? 700 : 500, 13) });
  });
  return { H, prisms, labels, flat };
};

/** A streak drawn as a sound wave: one slab per day, mirrored round a centre line. */
export const wave = (run, opt = {}) => (W, B, t) => {
  const H = Math.round(Math.min(320, Math.max(220, W * 0.28))), pad = 30, top = maxOf(run.map(d => d.v));
  const slot = (W - 2 * pad) / run.length, bw = Math.max(1.5, slot * 0.62), mid = B + H / 2 - 8, prisms = [], labels = [];
  const first = run.findIndex(d => d.v === top);  // ties: label only the first peak day
  run.forEach((d, i) => {
    const peak = i === first, f = Math.sqrt(d.v / top), hh = 3 + (H / 2 - 44) * f, x = pad + i * slot;
    prisms.push({ pts: rect(x, mid - hh, bw, hh * 2), e: 6 + 80 * d.v / top, col: peak ? t.fg : t.alt, tip: `${day(d.k)}, day ${i + 1}: ${fmt(d.v)} prompts` });
    if (peak) labels.push({ t: `${day(d.k)}: ${fmt(d.v)}`, x: x + bw / 2, y: mid - hh - 10, z: 86, font: mono(700) });
  });
  if (run.length) labels.push(
    { t: `${day(run[0].k)}, day 1`, x: pad, y: B + H - 8, align: "start", alpha: 0.75 },
    { t: `${day(run.at(-1).k)}, day ${run.length}`, x: W - pad, y: B + H - 8, align: "end", alpha: 0.75 });
  return { H, prisms, labels };
};

/** Calendar: one block per day, weeks left to right, rising by how much you typed. */
export const calendar = days => (W, B, t) => {
  const lead = days[0]?.wd || 0;
  const weeks = Math.ceil((days.length + lead) / 7), x0 = 58, cell = Math.min(40, (W - x0 - 8) / weeks), cs = cell * 0.8, y0 = B + 10;
  const top = maxOf(days.map(d => d.v)), base = mix(t.ground, t.fg, 0.1), prisms = [], labels = [];
  let lastM = -1;
  days.forEach((d, i) => {
    const w = Math.floor((i + lead) / 7), f = Math.sqrt(d.v / top);
    if (d.m !== lastM && d.wd === 0) { lastM = d.m; labels.push({ t: MON[d.m], x: x0 + w * cell, y: y0 + 7 * cell + 18, align: "start" }); }
    prisms.push({ pts: rect(x0 + w * cell, y0 + d.wd * cell, cs, cs), e: d.v ? 4 + 70 * f : 1, col: d.v ? mix(base, t.alt, 0.25 + 0.75 * f) : base, tip: `${day(d.k)}: ${d.v ? fmt(d.v) + " prompts" : "no prompts"}` });
  });
  ["Mon", "Wed", "Fri"].forEach((s, i) => labels.push({ t: s, x: x0 - 18, y: y0 + i * 2 * cell + cs * 0.65, align: "end", alpha: 0.7 }));
  return { H: Math.round(7 * cell + 40), prisms, labels };
};

/** 24-hour clock: a wedge per hour, rising by prompts. Midnight at the top. */
export const clockFace = (hours, peak) => (W, B, t) => {
  const H = Math.round(Math.min(460, Math.max(300, W * 0.9))), cx = W / 2, cy = B + H / 2, r0 = H * 0.13, r1 = H * 0.44, top = maxOf(hours);
  const prisms = [], labels = [];
  hours.forEach((v, h) => {
    const a0 = (h / 24) * 2 * Math.PI - Math.PI / 2 + 0.03, a1 = ((h + 1) / 24) * 2 * Math.PI - Math.PI / 2 - 0.03, r = r0 + (r1 - r0) * v / top;
    const pts = [];
    for (let k = 0; k <= 4; k++) { const a = a0 + (a1 - a0) * k / 4; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
    for (let k = 4; k >= 0; k--) { const a = a0 + (a1 - a0) * k / 4; pts.push([cx + r0 * Math.cos(a), cy + r0 * Math.sin(a)]); }
    const night = h < 5;
    prisms.push({ pts, e: 6 + 70 * v / top, col: h === peak ? t.fg : night ? mix(t.ground, t.fg, 0.55) : mix(t.ground, t.fg, 0.3), tip: `${hour(h)}: ${fmt(v)} prompts` });
  });
  [0, 6, 12, 18].forEach(h => { const a = (h / 24) * 2 * Math.PI - Math.PI / 2; labels.push({ t: String(h).padStart(2, "0"), x: cx + (r0 - 16) * Math.cos(a), y: cy + (r0 - 16) * Math.sin(a) + 4, alpha: 0.75 }); });
  return { H, prisms, labels };
};

/** Two squares sized by area: your words against Claude's. */
export const squares = (a, b, la, lb) => (W, B, t) => {
  const H = Math.round(Math.min(300, Math.max(200, W * 0.5))), big = Math.max(a, b) || 1, side = v => (H - 40) * Math.sqrt(v / big);
  const sb = side(b), sa = Math.max(6, side(a)), base = B + H - 30, x = (W - sb - sa - 24) / 2;
  return {
    H,
    prisms: [
      { pts: rect(x, base - sa, sa, sa), e: 12, col: t.fg, tip: `${la}: ${fmt(a)} words` },
      { pts: rect(x + sa + 24, base - sb, sb, sb), e: 40, col: t.mark === t.fg ? mix(t.ground, t.fg, 0.4) : t.mark, tip: `${lb}: ${fmt(b)} words` },
    ],
    labels: [{ t: la, x: x + sa / 2, y: base + 20 }, { t: lb, x: x + sa + 24 + sb / 2, y: base + 20 }],
  };
};

export { WEEKDAY };
