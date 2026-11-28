<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import Receipt from "./Receipt.svelte";
  import { towers } from "../lib/charts.js";
  import { MON, MIN_N, monthName, pct } from "../lib/format.js";
  let { D, insight } = $props();
  const C = D.curiosity, P = D.pronouns;
  const months = Object.keys(C.by_month).sort().filter(k => C.by_month[k].n >= MIN_N);
  const rows = months.map(k => ({ label: MON[+k.slice(5) - 1], v: C.by_month[k].share, shown: pct(C.by_month[k].share), tip: `${monthName(k)}: ${pct(C.by_month[k].share)} of prompts ask to understand` }));
  if (rows.length) rows.reduce((a, b) => (b.v > a.v ? b : a)).hl = true;
  const pm = Object.keys(P.by_month || {}).sort(), we0 = P.by_month?.[pm[0]]?.we, we1 = P.by_month?.[pm.at(-1)]?.we;
  const weGrew = pm.length >= 3 && we0 != null && we1 > we0 * 1.5 && we1 >= 0.3;
  const curious = insight("curious"), pronouns = insight("pronouns");
</script>

<Card id="curiosity" ground="black">
  <p class="kicker">Your curiosity</p>
  <h2 class="vf">{C.share >= 0.12 ? "You came to learn, not only to ship." : "Mostly build mode."}</h2>
  <p class="lede">{pct(C.share)} of your prompts ask how or why something works, or what something means.</p>
  {#if rows.length >= 2}
    <Chart build={towers(rows)} label="Share of prompts asking for explanations, by month: {rows.map(r => `${r.label} ${r.shown}`).join(', ')}." />
  {/if}
  {#if weGrew}
    <p class="say">“We” went from {we0} to {we1} per 100 words between {monthName(pm[0])} and {monthName(pm.at(-1))}. You started treating Claude as a teammate.</p>
  {:else if pronouns}
    <p class="say">“I” {P.per_100_words.i} and “we” {P.per_100_words.we} per 100 words.</p>
  {/if}
  <Receipt i={curious || pronouns}>
    {#if curious && pronouns}<p>{pronouns.text}</p>{/if}
  </Receipt>
</Card>
