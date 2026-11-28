<script>
  import Card from "./Card.svelte";
  import { fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const W = D.words, top = W.top_words.slice(0, 28), max = top[0][1];
  const one = W.one_word_prompts?.[0];
  const scripts = Object.entries(W.scripts || {});
  const size = n => (18 + 78 * Math.sqrt(n / max)).toFixed(0);
</script>

<Card id="words" ground="black">
  <p class="kicker">Your top words</p>
  <h2 class="vf">You speak in “{top[0][0]}”{#if top[1]}, “{top[1][0]}”{/if}{#if top[2]}{" and "}“{top[2][0]}”{/if}.</h2>
  <div class="poster">
    {#each top as [w, n], k}
      <span style:font-size="{size(n)}px" style:--w={k < 3 ? 100 : 78 + (k % 4) * 6} class:quiet={k >= 3 && k % 3 === 1} data-tip="“{w}”: {fmt(n)} prompts">{w}<small>{fmt(n)}</small></span>
    {/each}
  </div>
  <p class="note">
    Filler words like “the” and “it” are left out. Your median prompt is {W.median_words} words long{#if W.question_share}, and
    {pct(W.question_share)} of prompts ask a question{/if}.
    {#if one}Your favourite one-word prompt: “{one[0]}”, {fmt(one[1])} times.{/if}
    {#if scripts.length}{pct(W.non_latin_share)} of your prompts use another script ({scripts.map(([s, n]) => `${s}: ${fmt(n)}`).join(", ")}).{/if}
  </p>
</Card>

<style>
  .poster { display: flex; flex-wrap: wrap; gap: 4px 22px; align-items: baseline; }
  .poster span { font-weight: 800; line-height: .95; letter-spacing: -.03em; font-variation-settings: "wdth" var(--w); cursor: default; }
  .poster span.quiet { color: var(--soft); }
  .poster small { font: 500 12px var(--mono); color: var(--soft); margin-left: 5px; letter-spacing: 0; }
</style>
