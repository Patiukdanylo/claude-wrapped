<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import { bars } from "../lib/charts.js";
  import { fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const E = D.corrections.run_endings, total = Object.values(E).reduce((s, n) => s + n, 0);
  const LABEL = { "moved on": "moved straight to the next ask", praised: "said it works", "session ended": "session ended", "walked away": "walked away for 30+ minutes" };
  const rows = Object.entries(E).sort((a, b) => b[1] - a[1]).map(([k, n]) => ({ label: LABEL[k] || k, v: n, shown: `${fmt(n)} · ${pct(n / total)}`, hl: k === "praised" }));
  const praised = (E.praised || 0) / (total || 1);
</script>

<Card id="endings" ground="plum">
  <p class="kicker">After the bug is gone</p>
  <h2 class="vf">{praised < 0.15 ? "You rarely say when it worked." : "You say when it works."}</h2>
  <p class="lede">{fmt(total)} runs of corrections. {fmt(E.praised || 0)} ended with a “works” or a “nice”.</p>
  <Chart build={bars(rows)} label="How {fmt(total)} correction runs ended: {rows.map(r => `${r.label} ${r.shown}`).join(', ')}." />
  <p class="note">“Moved on” can mean fixed, or that you gave up and changed tack. The logs can't tell which. A one-word “works” tells Claude what to keep.</p>
</Card>
