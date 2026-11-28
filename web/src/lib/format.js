// Formatting and small data helpers shared by every card.
export const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
export const MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
export const WEEKDAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export const fmt = n => n == null || Number.isNaN(+n) ? "–" : Number(n).toLocaleString("en-US");
export const pct = (x, digits) => {
  if (x == null || Number.isNaN(+x)) return "–";
  const p = x * 100, d = digits ?? (p > 0 && p < 1 ? 1 : 0);
  return p.toFixed(d) + "%";
};
export const compact = n => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + "M" : n >= 1e4 ? Math.round(n / 1e3) + "k" : fmt(n);
export const hour = h => h == null ? "–" : String(h).padStart(2, "0") + ":00";
export const clock12 = h => h == null ? "–" : `${h % 12 || 12} ${h < 12 ? "AM" : "PM"}`;
export const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
export const day = s => s ? `${+s.slice(8, 10)} ${MON[+s.slice(5, 7) - 1]}` : "–";
export const fullDay = s => s ? `${day(s)} ${s.slice(0, 4)}` : "–";
export const monthName = key => MONTH[+key.slice(5, 7) - 1];
export const duration = sec => {
  if (sec == null) return "–";
  if (sec < 90) return Math.round(sec) + " s";
  const m = sec / 60;
  return m < 60 ? (m < 10 ? m.toFixed(1) : Math.round(m)) + " min" : `${Math.floor(m / 60)}h ${String(Math.round(m % 60)).padStart(2, "0")}m`;
};
export const plural = (n, word, many = word + "s") => `${fmt(n)} ${n === 1 ? word : many}`;
export const maxOf = xs => Math.max(0, ...xs) || 1;

/** Every calendar day from the first prompt to the day the report was made, with its prompt count. */
export function dayList(D) {
  const days = D.rhythm.days || {}, keys = Object.keys(days).sort();
  if (!keys.length) return [];
  const out = [], end = new Date((D.meta.generated || keys.at(-1)).slice(0, 10) + "T12:00:00");
  for (let d = new Date(keys[0] + "T12:00:00"); d <= end; d.setDate(d.getDate() + 1)) {
    const k = iso(d);
    out.push({ k, v: days[k] || 0, wd: (d.getDay() + 6) % 7, m: d.getMonth() });
  }
  return out;
}

/** How long the history covers, in words: "year", "9 months", "5 weeks". */
export function spanWords(days) {
  if (days >= 330) return "year";
  if (days >= 60) return `${Math.round(days / 30.4)} months`;
  const w = Math.max(1, Math.round(days / 7));
  return w === 1 ? "week" : `${w} weeks`;
}

/** Rate groups with enough prompts to mean something (same floor as the insight rules). */
export const MIN_N = 40;
export const rateRows = (obj, label = k => k, order) =>
  (order || Object.keys(obj || {})).filter(k => obj?.[k]?.n >= MIN_N).map(k => ({ label: label(k), v: obj[k].rate, n: obj[k].n }));

// Palette: each month of the year ring gets its own colour, cycling, so eras read without being named.
export const C = {
  ink: "#0e0e10", paper: "#f7f5ef", lime: "#c8f53c", pink: "#ff5ca8", cobalt: "#2f3dff",
  orange: "#ff7a1f", plum: "#2b1340", red: "#ff2a1f", sky: "#8b93ff", black: "#09090b",
};
export const RING = [C.paper, C.pink, C.orange, C.sky, C.lime, "#5ee6c7"];
