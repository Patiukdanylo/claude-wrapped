<script>
  // Insights with no card of their own, set side by side against the research.
  import Card from "./Card.svelte";
  import Receipt from "./Receipt.svelte";
  let { list } = $props();
</script>

<Card id="compare" ground="black">
  <p class="kicker">You next to the research</p>
  <h2 class="vf">How you compare.</h2>
  <div class="grid split-blk">
    {#each list as i}
      <article>
        <b class="num">{i.big}</b>
        <h3>{i.title}</h3>
        <p class="note">{i.text}</p>
        <Receipt {i} title="Source" />
      </article>
    {/each}
  </div>
</Card>

<style>
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 40px 44px; }
  article { display: grid; gap: 10px; align-content: start; }
  b { font-size: clamp(44px, 6vw, 72px); font-weight: 800; line-height: .95; letter-spacing: -.035em; color: var(--mark); font-variation-settings: "wdth" 86; }
</style>
