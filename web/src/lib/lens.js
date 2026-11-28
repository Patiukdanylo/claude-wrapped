// Lens: the page is one stretchy sheet bent round the screen centre. A point at distance s from the centre lands at
// R·sin(s/R), and each block is squeezed by cos(s/R), the local stretch of the curve. Card colours ride on one fixed
// layer with the same mapping, so the surface stays continuous with no seams. Off by default for reduced motion.
const LIM = 1.52;
const map = (s, R) => { const t = Math.max(-LIM, Math.min(LIM, s / R)); return R * Math.sin(t) + (s - t * R) * Math.cos(LIM); };
const SPLIT = ".split-blk";  // containers whose children bend one by one

export function createLens(root) {
  const els = [];
  root.querySelectorAll(".card .in > *").forEach(e => { if (e.matches(SPLIT)) els.push(...e.children); else els.push(e); });
  const cards = [...root.querySelectorAll(".card")];
  const layer = document.createElement("div");
  layer.className = "bands"; layer.setAttribute("aria-hidden", "true");
  const bands = cards.map(c => {
    const d = document.createElement("i");
    d.style.background = getComputedStyle(c).getPropertyValue("--ground").trim();
    layer.appendChild(d);
    return d;
  });
  document.body.prepend(layer);
  let on = false, B = [], Cs = [], raf = 0;
  const hidden = new Array(els.length).fill(false);

  function frame() {
    raf = 0;
    if (!on) return;
    const vh = innerHeight, half = vh / 2, mid = scrollY + half, R = vh * 0.5;
    bands.forEach((d, i) => {
      const b = Cs[i];
      const y0 = half + map(b.t - mid, R), y1 = half + map(b.b - mid, R);
      if (y1 < -2 || y0 > vh + 2) { d.style.display = "none"; return; }
      d.style.display = ""; d.style.transform = `translateY(${y0.toFixed(1)}px)`; d.style.height = (y1 - y0 + 1).toFixed(1) + "px";
    });
    els.forEach((e, i) => {
      const s = B[i] - mid, th = s / R;
      if (Math.abs(th) > LIM) { if (!hidden[i]) { e.style.visibility = "hidden"; hidden[i] = true; } return; }
      if (hidden[i]) { e.style.visibility = ""; hidden[i] = false; }
      const k = Math.max(0.08, Math.cos(th)), sx = 1 - 0.3 * (1 - k);
      e.style.transform = `translate3d(0,${(map(s, R) - s).toFixed(1)}px,0) scale(${sx.toFixed(4)},${k.toFixed(4)})`;
    });
  }
  function measure() {
    els.forEach((e, i) => { e.style.transform = "none"; e.style.visibility = ""; hidden[i] = false; });
    B = els.map(e => { const r = e.getBoundingClientRect(); return r.top + scrollY + r.height / 2; });
    Cs = cards.map(c => { const r = c.getBoundingClientRect(); return { t: r.top + scrollY, b: r.bottom + scrollY }; });
    frame();
  }
  const onScroll = () => { if (on && !raf) raf = requestAnimationFrame(frame); };
  let rt;
  const remeasure = () => { clearTimeout(rt); rt = setTimeout(() => on && measure(), 120); };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", remeasure);
  const ro = new ResizeObserver(remeasure);
  ro.observe(document.body);
  document.fonts?.ready.then(remeasure);

  return {
    set(v) {
      on = v;
      document.documentElement.classList.toggle("lens", on);
      if (on) measure();
      else els.forEach((e, i) => { e.style.transform = ""; e.style.visibility = ""; hidden[i] = false; });
    },
    destroy() { removeEventListener("scroll", onScroll); removeEventListener("resize", remeasure); ro.disconnect(); layer.remove(); },
  };
}
