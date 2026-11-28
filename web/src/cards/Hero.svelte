<script>
  import Card from "./Card.svelte";
  import Chart from "./Chart.svelte";
  import { yearRing } from "../lib/charts.js";
  import { fmt, fullDay, spanWords } from "../lib/format.js";
  let { D, days } = $props();
  const V = D.volume;
  const first = V.first_day || days[0]?.k;
</script>

<Card id="hero" ground="black">
  <h1 class="vf">Your {spanWords(V.span_days)} with Claude Code.</h1>
  <p class="lede soft">
    {fmt(V.prompts)} prompts since {fullDay(first)}, counted on your own machine. Every spike in the ring is a day,
    the shape in the middle is your hours. Nothing here left your computer.
  </p>
  <Chart build={yearRing(days, D.rhythm.hours)} orbit
    label="Year ring: {days.length} days around a circle, clockwise from {fullDay(first)}; longer spikes are busier days. Inside, your prompts by hour of day." />
</Card>
