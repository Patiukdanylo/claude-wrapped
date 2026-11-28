<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import Receipt from "./Receipt.svelte";
  import { clockFace, towers } from "../lib/charts.js";
  import { WEEKDAY, clock12, fmt, hour, pct } from "../lib/format.js";
  let { D, insight } = $props();
  const R = D.rhythm, V = D.volume, peak = R.peak_hour;
  const late = R.after_midnight || 0, lateShare = late / (V.prompts || 1);
  const topDay = R.weekdays.indexOf(Math.max(...R.weekdays));
  const week = R.weekdays.map((v, i) => ({ label: WEEKDAY[i], v, hl: i === topDay }));
</script>

<Card id="clock" ground="pink">
  <p class="kicker">Your prime time</p>
  <h2 class="vf">{clock12(peak)} is your hour.{#if lateShare >= 0.04}<br>Midnight is your secret.{/if}</h2>
  <p class="lede">
    You peak at {hour(peak)} with {fmt(R.hours[peak])} prompts.
    {#if late}{fmt(late)} more land between midnight and 5 AM.{/if}
    {pct(R.weekend_share)} of everything happens on a weekend.
  </p>
  <div class="duo">
    <Chart build={clockFace(R.hours, peak)} max="460px" label="Prompts by hour as a 24-hour clock, midnight at the top. Peak at {hour(peak)}." />
    <div class="block">
      <h3>{WEEKDAY[topDay]} is your busiest weekday</h3>
      <Chart build={towers(week, { H: 240, values: false })} label="Prompts by weekday: {week.map(w => `${w.label} ${fmt(w.v)}`).join(', ')}." />
    </div>
  </div>
  <Receipt i={insight("peak")} />
</Card>
