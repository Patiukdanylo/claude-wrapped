<script>
  // The fold-away source for a claim: baseline + source link, caveat, sample size. Pass an insight, or your own text.
  let { i = null, title = "Sources and caveats", children = null } = $props();
</script>

{#if i?.baseline || i?.caveat || children}
  <details class="receipt">
    <summary>{title}</summary>
    {#if children}{@render children()}{/if}
    {#if i?.baseline}
      <p>Compared with: {i.baseline}{#if i.source?.url} <a href={i.source.url} rel="noreferrer">{i.source.name}</a>{/if}</p>
    {/if}
    {#if i?.caveat}<p>Caveat: {i.caveat}</p>{/if}
    {#if i?.n}<p class="n">n = {i.n.toLocaleString("en-US")}</p>{/if}
  </details>
{/if}
