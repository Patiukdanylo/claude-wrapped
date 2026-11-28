<script>
  // One tested tip: the claim, the number, and the groups behind it as towers (the worst group is solid).
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import Receipt from "./Receipt.svelte";
  import { towers } from "../lib/charts.js";
  import { pct, rateRows } from "../lib/format.js";
  let { D, i, ground } = $props();
  const C = D.corrections, J = D.juggling;
  const GROUPS = {
    chain: () => rateRows(C.by_previous_corrections, k => (k === "0" ? "first try" : `after ${k} failed`), ["0", "1", "2+"]),
    time: () => rateRows(C.by_time, k => k, ["morning", "afternoon", "evening", "night"]),
    depth: () => rateRows(C.by_depth, k => `prompts ${k}`),
    context: () => rateRows(D.context?.by_context, k => `${k} tokens`),
    juggle: () => rateRows({ staying: J.correction_when_staying, "after a switch": J.correction_after_switch }),
  };
  const rows = (GROUPS[i.id]?.() || []).map(r => ({ ...r, shown: pct(r.v), tip: `${r.label}: ${pct(r.v)} corrections (n = ${r.n.toLocaleString("en-US")})` }));
  if (rows.length) rows.reduce((a, b) => (b.v > a.v ? b : a)).hl = true;
</script>

<Card id="i-{i.id}" {ground}>
  <p class="kicker">Tested on your history</p>
  <h2 class="vf">{i.title}</h2>
  <div class="row">
    <div class="huge num">{i.big}</div>
    <p class="lede">{i.text}</p>
  </div>
  {#if rows.length >= 2}
    <div class="block">
      <h3>How often your next prompt was a correction</h3>
      <Chart build={towers(rows, { H: 280, max: Math.max(...rows.map(r => r.v)) * 1.05 })} label="Correction rate by group: {rows.map(r => `${r.label} ${r.shown}`).join(', ')}." />
    </div>
  {/if}
  <Receipt {i} />
</Card>

<style>
  .row { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 20px 40px; align-items: end; }
  @media (max-width: 720px) { .row { grid-template-columns: 1fr; } }
</style>
