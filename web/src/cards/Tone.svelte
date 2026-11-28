<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import Receipt from "./Receipt.svelte";
  import { towers } from "../lib/charts.js";
  import { fmt, pct } from "../lib/format.js";
  let { D, insight } = $props();
  const T = D.tone, c = T.counts, s = T.shares;
  const head = !c.swear ? `Not one swear word in ${fmt(D.volume.prompts)} prompts.` : c.swear > c.praise * 1.2 ? "More swearing than praise." : c.praise > c.swear * 1.2 ? "More praise than swearing." : "Swearing and praise, neck and neck.";
  const kinds = [["please", "please"], ["thanks", "thanks"], ["praise", "praise"], ["swear", "a swear word"]]
    .map(([k, label]) => ({ label: k, v: c[k] || 0, shown: fmt(c[k] || 0), tip: `${label}: ${fmt(c[k] || 0)} prompts (${pct(s[k])})` }));
  const topKind = kinds.reduce((a, b) => (b.v > a.v ? b : a));
  topKind.hl = true;
  const ORDER = ["morning", "afternoon", "evening", "night"], heat = T.temperature_by_time || {};
  const temp = ORDER.filter(k => heat[k] != null).map(k => ({ label: k, v: heat[k], shown: pct(heat[k], 1) }));
  if (temp.length) temp.reduce((a, b) => (b.v > a.v ? b : a)).hl = true;
  const hot = temp.find(r => r.hl);
  const mood = insight("mood"), polite = insight("polite");
</script>

<Card id="tone" ground="pink">
  <p class="kicker">How you give feedback</p>
  <h2 class="vf">{head}</h2>
  <p class="lede">
    {fmt(c.swear)} prompts with a swear word, {fmt(c.praise)} with praise, {fmt(c.thanks)} thank-yous and {fmt(c.please)} pleases.
    {#if mood}Count corrections as unhappy too and the ratio is {mood.big}: unhappy prompts for every happy one.{/if}
  </p>
  <div class="duo">
    <div class="block">
      <h3>Prompts with each kind of word</h3>
      <Chart build={towers(kinds, { H: 260 })} label="Prompts containing please, thanks, praise and swear words: {kinds.map(k => `${k.label} ${k.shown}`).join(', ')}." />
    </div>
    {#if temp.length >= 2}
      <div class="block">
        <h3>The volume goes up in the {hot.label}</h3>
        <Chart build={towers(temp, { H: 260 })} label="Share of prompts with a swear or praise word by time of day: {temp.map(t => `${t.label} ${t.shown}`).join(', ')}." />
      </div>
    {/if}
  </div>
  <Receipt i={mood || polite}>
    {#if mood && polite}<p>{polite.text}</p>{/if}
    <p>Keyword lists miss sarcasm and polite negatives (“hmm, not quite”). “It looks bad” judges the output, not the agent.</p>
  </Receipt>
</Card>
