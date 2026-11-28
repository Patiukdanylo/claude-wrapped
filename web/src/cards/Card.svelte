<script>
  // A full-bleed card. `ground` picks its colour; everything inside reads the colour tokens it sets.
  let { id, ground = "black", children } = $props();
</script>

<section class="card g-{ground}" {id}>
  <div class="in">{@render children()}</div>
</section>
