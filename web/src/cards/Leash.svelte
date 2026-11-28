<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import Receipt from "./Receipt.svelte";
  import { bars } from "../lib/charts.js";
  import { day, duration, fmt, pct } from "../lib/format.js";
  let { D, insight } = $props();
  const A = D.autonomy, L = A.longest_turn;
  const at = L.at?.length > 10 ? `${L.at.slice(11, 16)} on ${day(L.at)}` : day(L.at);
  const rows = [
    { label: "a typical turn", v: A.median_seconds, shown: duration(A.median_seconds) },
    { label: "1 turn in 10 runs longer than", v: A.p90_seconds, shown: duration(A.p90_seconds) },
    { label: "1 turn in 1,000 runs longer than", v: A.p999_seconds, shown: duration(A.p999_seconds) },
    { label: "your longest", v: L.minutes * 60, shown: duration(L.minutes * 60), hl: true },
  ].filter(r => r.v > 0);
  const turn = insight("turn"), brake = insight("interrupt");
</script>

<Card id="leash" ground="plum">
  <p class="kicker">Your longest leash</p>
  <h2 class="vf">{fmt(L.prompt_words)} words. {duration(L.minutes * 60)}. {fmt(L.tool_calls)} tool calls.</h2>
  <p class="lede">One {fmt(L.prompt_words)}-word prompt at {at} kept Claude working alone for {duration(L.minutes * 60)}.
    A typical turn takes {duration(A.median_seconds)}.</p>
  <Chart build={bars(rows, { log: true, max: Math.max(...rows.map(r => r.v)) })} label="How long Claude worked on one prompt, on a log scale: {rows.map(r => `${r.label} ${r.shown}`).join(', ')}." />
  <div class="stats">
    <div class="stat"><b>{fmt(Math.round(A.agent_hours))} h</b><span>Claude spent working on your prompts</span></div>
    {#if A.auto_session_share != null}<div class="stat"><b>{pct(A.auto_session_share)}</b><span>of sessions ran with edits auto-approved: you hand over the keys</span></div>{/if}
    {#if brake}<div class="stat"><b>{brake.big}</b><span>of turns you stopped with Esc</span></div>{/if}
  </div>
  <Receipt i={turn}>
    {#if brake}<p>{brake.text}</p>{/if}
    <p>Turn times count only active stretches: gaps over 5 minutes inside a turn are removed.</p>
  </Receipt>
</Card>
