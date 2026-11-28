<script>
  import Card from "./Card.svelte";
  import { fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const T = D.typos, top = T.top.slice(0, 8);
  // split a typo into letters, marking the ones that differ from the word you meant
  const marks = (typo, fix) => [...typo].map((ch, k) => ({ ch, off: ch !== fix[k] }));
  const night = T.per_1000_by_time?.night, day = T.per_1000_by_time?.morning;
</script>

<Card id="typos" ground="orange">
  <p class="kicker">Your signature typos</p>
  <h2 class="vf">{T.transposition_share >= 0.5 ? "Your fingers are faster than your spelling." : "Every keyboard has an accent."}</h2>
  <p class="lede">
    {fmt(T.typos)} typos, {T.per_1000_words} per 1,000 words.
    {#if T.transposition_share}{pct(T.transposition_share)} of them are swapped letters.{/if}
    {#if night && day}Mornings: {day} per 1,000 words. Nights: {night}.{/if}
  </p>
  <ol class="typos">
    {#each top as [typo, fix, n]}
      <li data-tip="“{typo}” for “{fix}”: {fmt(n)} times">
        <span class="w">{#each marks(typo, fix) as m}<span class:off={m.off}>{m.ch}</span>{/each}</span>
        <span class="fix">{fix} · {fmt(n)}×</span>
      </li>
    {/each}
  </ol>
  <p class="note">Spelling names, files and code terms right matters most. Models read past the rest.</p>
</Card>

<style>
  .typos { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 18px 34px; }
  .typos li { display: grid; gap: 2px; }
  .w { font-weight: 800; font-size: clamp(36px, 6vw, 72px); line-height: 1; letter-spacing: -.02em; }
  .off { text-decoration: underline; text-decoration-thickness: .08em; text-underline-offset: .1em; color: var(--paper); }
  .fix { font: 500 13px var(--mono); color: var(--soft); }
</style>
