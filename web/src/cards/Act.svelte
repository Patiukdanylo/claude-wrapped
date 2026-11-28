<script>
  // Act divider: the three parts are a real sequence, so they are numbered.
  import Card from "./Card.svelte";
  let { id, n, word, children } = $props();
</script>

<Card {id} ground="red">
  <p class="kicker">Part {n} of 3</p>
  <p class="word vf">{word}</p>
  <p class="lede">{@render children()}</p>
</Card>

<style>
  .word { font-size: clamp(88px, 22vw, 300px); line-height: .78; letter-spacing: -.055em; margin-left: -.04em;
    text-shadow: -.02em 0 rgba(0, 229, 255, .75); }
</style>
