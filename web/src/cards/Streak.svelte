<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import { wave, calendar } from "../lib/charts.js";
  import { countUp } from "../lib/ui.js";
  import { day, fmt, plural } from "../lib/format.js";
  let { D, days } = $props();
  const S = D.streaks, busy = D.rhythm.busiest_day || {};
  const live = S.current >= 2 && S.current === S.longest;
  const run = days.filter(d => d.k >= S.longest_from && d.k <= S.longest_to);
</script>

<Card id="streak" ground="plum">
  <p class="kicker">{live ? "Current streak" : "Longest streak"}</p>
  <div class="huge" use:countUp>{fmt(S.longest)}</div>
  <h2 class="vf">days in a row.{live ? " Still going." : ""}</h2>
  <p class="lede">
    From {day(S.longest_from)} to {day(S.longest_to)} you didn't skip a day.
    {#if !live && S.current}Right now you're {plural(S.current, "day")} into a new one.{/if}
    {#if busy.date}Your busiest day was {day(busy.date)}, with {fmt(busy.prompts)} prompts.{/if}
  </p>
  {#if run.length >= 5}
    <Chart build={wave(run)} label="The {S.longest}-day streak as a sound wave, one bar per day, taller for more prompts." />
  {/if}
  <Chart build={calendar(days)} label="Calendar of every day since your first prompt; taller, brighter blocks mean more prompts." />
</Card>
