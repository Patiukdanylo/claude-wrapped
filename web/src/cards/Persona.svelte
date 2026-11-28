<script>
  import Card from "./Card.svelte";
  let { P } = $props();
</script>

<Card id="persona" ground="paper">
  <p class="kicker">Your prompting personality</p>
  <p class="name vf">{P.name}</p>
  <p class="lede">{P.why}</p>
  <p class="note">Runner-up: {P.runner_up}. Picked from what you measurably do (hours, streaks, prompt length, questions,
    parallel sessions), never from a guess about who you are.</p>
</Card>

<style>
  .name { margin: 0; font-weight: 800; font-size: clamp(56px, 12vw, 156px); line-height: .84; letter-spacing: -.045em; text-wrap: balance;
    text-shadow: -.014em 0 rgba(0, 160, 255, .55), .014em 0 rgba(255, 42, 31, .55); }
</style>
