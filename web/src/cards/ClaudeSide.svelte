<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import { bars, squares } from "../lib/charts.js";
  import { compact, fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const T = D.tools, A = D.autonomy || {};
  const perPrompt = A.available ? A.tool_calls_per_turn : null;
  const yours = T.words_back_per_word_typed ? Math.round(T.words_back / T.words_back_per_word_typed) : null;
  const tools = T.top_tools.slice(0, 7).map(([name, n], k) => ({ label: name, v: n, hl: k === 0 }));
  const models = Object.entries(T.models || {}).sort((a, b) => b[1] - a[1]);
  const total = models.reduce((s, [, n]) => s + n, 0) || 1;
  // "claude-opus-5-5" -> "Opus 5.5"
  const nice = m => m.replace(/^claude-/, "").replace(/-(\d+)-(\d+)(-\d{8})?$/, " $1.$2").replace(/^\w/, c => c.toUpperCase());
</script>

<Card id="claude" ground="cobalt">
  <p class="kicker">The other side of the chat</p>
  <h2 class="vf">{#if perPrompt}Every prompt set off {perPrompt >= 10 ? Math.round(perPrompt) : perPrompt.toFixed(1)} actions.{:else}{fmt(T.tool_calls)} tool calls.{/if}</h2>
  <p class="lede">
    {fmt(T.tool_calls)} tool calls ran for you. Claude wrote {compact(T.words_back)} words back{#if T.words_back_per_word_typed},
    {T.words_back_per_word_typed} for every word you typed{/if}.
  </p>
  <div class="duo">
    {#if yours}
      <figure class="block">
        <Chart build={squares(yours, T.words_back, "you", "Claude")} label="Words written, as squares sized by area: you {fmt(yours)}, Claude {fmt(T.words_back)}." />
        <figcaption class="note">Words written, as squares sized by area.</figcaption>
      </figure>
    {/if}
    <div class="block">
      <h3>What Claude reached for</h3>
      <Chart build={bars(tools)} label="Most used tools: {tools.map(t => `${t.label} ${fmt(t.v)}`).join(', ')}." />
    </div>
  </div>
  <div class="stats">
    {#if T.output_tokens}<div class="stat"><b>{compact(T.output_tokens)}</b><span>output tokens generated</span></div>{/if}
    {#if models.length}<div class="stat"><b>{pct(models[0][1] / total)}</b><span>of replies came from {nice(models[0][0])}{models[1] ? `, ${pct(models[1][1] / total)} from ${nice(models[1][0])}` : ""}</span></div>{/if}
    {#if T.subagents}<div class="stat"><b>{fmt(T.subagents)}</b><span>subagents launched</span></div>{/if}
    {#if T.skills}<div class="stat"><b>{fmt(T.skills)}</b><span>skills used</span></div>{/if}
  </div>
</Card>
