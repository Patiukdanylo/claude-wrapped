// Page-wide behaviours: one tooltip for anything with data-tip, numbers that count up once when they come into view.
import { motion } from "./motion.js";

export function tooltips(tip) {
  const show = (t, x, y) => {
    tip.textContent = t.dataset.tip; tip.hidden = false;
    const w = tip.offsetWidth || 120;
    tip.style.left = Math.max(8, Math.min(x + 14, innerWidth - w - 8)) + "px";
    tip.style.top = Math.max(8, y - 40) + "px";
  };
  const onPoint = e => { const t = e.target.closest?.("[data-tip]"); if (!t) { tip.hidden = true; return; } show(t, e.clientX, e.clientY); };
  const onFocus = e => { const t = e.target.closest?.("[data-tip]"); if (!t) { tip.hidden = true; return; } const r = t.getBoundingClientRect(); show(t, r.left + r.width / 2, r.top); };
  const hide = () => { tip.hidden = true; };
  document.addEventListener("pointermove", onPoint);
  document.addEventListener("pointerdown", onPoint);
  document.addEventListener("focusin", onFocus);
  document.addEventListener("focusout", hide);
  addEventListener("scroll", hide, { passive: true });
}

/** Svelte action: count from 0 to the element's number the first time it is seen. Keeps the final text exact. */
export function countUp(node) {
  const final = node.textContent, m = final.match(/[\d,]+(\.\d+)?/);
  if (!m || motion.reduced || motion.settled) return;
  const target = parseFloat(m[0].replace(/,/g, "")), digits = (m[1] || "").length - 1;
  if (!(target > 9)) return;
  const io = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    io.disconnect();
    const t0 = performance.now(), dur = 1400;
    const step = t => {
      const k = Math.min(1, (t - t0) / dur), v = target * (1 - Math.pow(1 - k, 4));
      const shown = digits > 0 ? v.toFixed(digits) : Math.round(v).toLocaleString("en-US");
      node.textContent = k < 1 ? final.replace(m[0], shown) : final;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, { threshold: 0.4 });
  io.observe(node);
  return { destroy: () => io.disconnect() };
}
