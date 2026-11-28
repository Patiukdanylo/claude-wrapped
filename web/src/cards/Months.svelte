<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import { towers } from "../lib/charts.js";
  import { MON, fmt, monthName } from "../lib/format.js";
  let { D } = $props();
  const M = D.rhythm.months, keys = Object.keys(M).sort(), peak = D.rhythm.peak_month || keys[0];
  // compare with the quietest full month: the first and the current month are usually partial
  const full = keys.length >= 4 ? keys.slice(1, -1) : [];
  const quiet = full.reduce((a, k) => (a == null || M[k] < M[a] ? k : a), null);
  const times = quiet && M[quiet] ? M[peak] / M[quiet] : 0;
  const rows = keys.map(k => ({ label: MON[+k.slice(5) - 1], v: M[k], hl: k === peak, tip: `${monthName(k)} ${k.slice(0, 4)}: ${fmt(M[k])} prompts` }));
</script>

<Card id="months" ground="lime">
  <p class="kicker">Your loudest month</p>
  <h2 class="vf">{monthName(peak)}.<br>{fmt(M[peak])} prompts.</h2>
  {#if times >= 1.5}
    <p class="lede">That's {times.toFixed(1)} times your quietest full month, {monthName(quiet)}.</p>
  {/if}
  <Chart build={towers(rows, { values: rows.length <= 8 })} label="Prompts per month: {rows.map(r => `${r.label} ${fmt(r.v)}`).join(', ')}." />
</Card>
