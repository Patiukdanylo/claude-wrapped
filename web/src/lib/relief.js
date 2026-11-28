// 3D relief: every mark is a prism rising out of the page toward the viewer. The eye sits at the centre of the
// screen, so as a chart scrolls past you see its walls from a changing angle, and the marks grow as it comes into
// view. One shared scroll loop redraws only the charts on screen. Drag a chart (when `orbit` is on) to move the eye.
import { motion } from "./motion.js";

const EYE = 900, BLEED = 48, LX = -0.38, LY = -0.92;
const charts = new Set();
let raf = 0;
const tick = () => { raf = 0; for (const c of charts) if (c.on) c.draw(); };
const schedule = () => { if (!raf) raf = requestAnimationFrame(tick); };
if (typeof window !== "undefined") {
  addEventListener("scroll", schedule, { passive: true });
  document.fonts?.ready.then(() => charts.forEach(c => c.size()));
}

export const rgbOf = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
const shade = (c, k) => `rgb(${c.map(x => Math.round(Math.max(0, Math.min(255, x * k)))).join(",")})`;
export const mix = (a, b, f) => "#" + rgbOf(a).map((x, j) => Math.round(x + (rgbOf(b)[j] - x) * f).toString(16).padStart(2, "0")).join("");
export const rect = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
const inPoly = (p, x, y) => {
  let c = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const [xi, yi] = p[i], [xj, yj] = p[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
};

/** Read the card's colours so one chart builder works on every ground. */
function themeOf(node) {
  const s = getComputedStyle(node), v = k => s.getPropertyValue(k).trim();
  return { fg: v("--fg") || "#f7f5ef", soft: v("--soft") || "rgba(247,245,239,.66)", mark: v("--mark") || "#c8f53c",
           alt: v("--alt") || "#ff5ca8", ground: v("--ground") || "#09090b", dim: v("--dim") || "#55555a" };
}

/**
 * Svelte action. `build(W, B, theme)` returns { H, prisms: [{pts, e, col, glow?, tip?}], labels?: [...], flat?: [...] }.
 * Options: { orbit: true } lets the viewer drag the eye around; it drifts back when let go.
 */
export function relief(node, params) {
  let build = typeof params === "function" ? params : params.build;
  const orbit = typeof params === "object" && params.orbit;
  const cv = document.createElement("canvas");
  cv.className = "relief";
  cv.style.margin = `-${BLEED}px 0`;
  node.appendChild(cv);
  const ctx = cv.getContext("2d");
  let S = null, W = 0, H = 0, hits = [], theme;
  let off = { x: 0, y: 0 }, drag = null, born = performance.now();

  const trace = pts => { ctx.beginPath(); pts.forEach(([u, v], i) => i ? ctx.lineTo(u, v) : ctx.moveTo(u, v)); ctx.closePath(); };

  function draw() {
    if (!S) return;
    const dpr = Math.min(2, devicePixelRatio || 1);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    const r = cv.getBoundingClientRect(), vw = innerWidth || W, vh = innerHeight || 800;
    const sx = r.width / W || 1, sy = r.height / H || 1;
    let ex = (vw / 2 - r.left) / sx + off.x, ey = (vh / 2 - r.top) / sy + off.y;
    if (motion.settled) { ex = W / 2 + off.x; ey = H * 0.42 + off.y; }  // screenshots: a fixed, flattering eye
    const seen = motion.settled ? 1 : Math.max(0, Math.min(1, (vh - r.top - BLEED) / (vh * 0.6)));
    const g = 1 - Math.pow(1 - seen, 3);
    const P = (x, y, z) => { const k = EYE / (EYE - z * g); return [ex + (x - ex) * k, ey + (y - ey) * k]; };

    for (const f of S.flat || []) {
      trace(f.pts);
      if (f.fill) { ctx.fillStyle = f.fill; ctx.fill(); }
      if (f.stroke) { ctx.strokeStyle = f.stroke; ctx.lineWidth = f.lw || 1.5; ctx.stroke(); }
    }
    hits = [];
    const order = S.prisms.map(o => ({ o, d: Math.hypot(o.cx - ex, o.cy - ey) })).sort((a, b) => b.d - a.d);
    for (const { o } of order) {
      const c = o.rgb || (o.rgb = rgbOf(o.col)), n = o.pts.length, top = o.pts.map(([x, y]) => P(x, y, o.e)), polys = [];
      for (let i = 0; i < n; i++) {
        const a = o.pts[i], b = o.pts[(i + 1) % n], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
        let nx = b[1] - a[1], ny = a[0] - b[0];
        const m = Math.hypot(nx, ny) || 1; nx /= m; ny /= m;
        if (nx * (o.cx - mx) + ny * (o.cy - my) > 0) { nx = -nx; ny = -ny; }
        if (nx * (ex - mx) + ny * (ey - my) <= 0) continue;  // wall faces away from the eye
        const q = [a, b, top[(i + 1) % n], top[i]];
        trace(q);
        ctx.fillStyle = shade(c, (0.52 + 0.3 * (nx * LX + ny * LY)) * (o.glow || 1));
        ctx.fill(); ctx.strokeStyle = ctx.fillStyle; ctx.lineWidth = 0.5; ctx.stroke();
        polys.push(q);
      }
      trace(top); ctx.fillStyle = shade(c, 1.04 * (o.glow || 1)); ctx.fill();
      polys.push(top);
      if (o.tip) hits.push({ tip: o.tip, polys });
    }
    ctx.textBaseline = "alphabetic";
    for (const l of S.labels || []) {
      const [u, v] = P(l.x, l.y, l.z || 0);
      ctx.font = l.font || "500 12px 'DM Mono', ui-monospace, monospace";
      ctx.textAlign = l.align || "center";
      ctx.globalAlpha = l.alpha ?? 1;
      ctx.fillStyle = l.col || theme.fg;
      ctx.fillText(l.t, u, v);
      ctx.globalAlpha = 1;
    }
  }

  function size() {
    theme = themeOf(node);
    W = Math.max(280, Math.round(node.clientWidth || 900));
    S = build(W, BLEED, theme);
    H = S.H + 2 * BLEED;
    for (const o of S.prisms) {
      o.cx = o.pts.reduce((s, p) => s + p[0], 0) / o.pts.length;
      o.cy = o.pts.reduce((s, p) => s + p[1], 0) / o.pts.length;
    }
    const dpr = Math.min(2, devicePixelRatio || 1);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.style.width = W + "px"; cv.style.height = H + "px";
    draw();
  }

  // tooltips: the hit test runs on the drawn faces, so what you point at is what you get
  const point = e => {
    const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width, y = (e.clientY - r.top) * H / r.height;
    let hit = null;
    for (let i = hits.length - 1; i >= 0 && !hit; i--) if (hits[i].polys.some(p => inPoly(p, x, y))) hit = hits[i];
    if (hit) cv.dataset.tip = hit.tip; else delete cv.dataset.tip;
    if (drag) { off = { x: drag.x - (e.clientX - drag.cx) * 2.2, y: drag.y - (e.clientY - drag.cy) * 2.2 }; draw(); }
  };
  const down = e => { if (orbit && e.pointerType === "mouse") drag = { cx: e.clientX, cy: e.clientY, x: off.x, y: off.y }; };
  const up = () => { drag = null; };
  cv.addEventListener("pointermove", point);
  cv.addEventListener("pointerdown", down);
  addEventListener("pointerup", up);
  cv.addEventListener("pointerleave", () => delete cv.dataset.tip);
  if (orbit) cv.classList.add("orbit");

  // idle drift for orbiting charts: the eye circles slowly, and eases home after a drag
  let spin = 0;
  const drift = t => {
    spin = requestAnimationFrame(drift);
    if (!me.on || motion.reduced || motion.settled) return;
    if (!drag) {
      const k = Math.min(1, (t - born) / 2400), a = t / 5200;
      const tx = Math.cos(a) * 160 * k, ty = Math.sin(a) * 90 * k;
      off = { x: off.x + (tx - off.x) * 0.04, y: off.y + (ty - off.y) * 0.04 };
    }
    draw();
  };

  const me = { draw, size, on: true };
  charts.add(me);
  const io = new IntersectionObserver(es => es.forEach(e => { me.on = e.isIntersecting; if (me.on) draw(); }), { rootMargin: "200px" });
  io.observe(node);
  let lastW = -1;
  const ro = new ResizeObserver(() => { const w = Math.round(node.clientWidth); if (w !== lastW) { lastW = w; size(); } });
  ro.observe(node);
  size();
  if (orbit) spin = requestAnimationFrame(drift);

  return {
    update(p) { build = typeof p === "function" ? p : p.build; size(); },
    destroy() { charts.delete(me); io.disconnect(); ro.disconnect(); cancelAnimationFrame(spin); removeEventListener("pointerup", up); },
  };
}
