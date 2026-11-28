<script>
  import Card from "./Card.svelte";
  import { fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const J = D.juggling, top = J.top_projects.slice(0, 6), max = top[0][1];
  const total = top.reduce((a, [, n]) => a + n, 0), lead = max / total;
  const head = top[1] && max >= 1.5 * top[1][1] ? `One project took ${pct(lead)} of the work.` : `${top.length} projects, neck and neck.`;
</script>

<Card id="projects" ground="orange">
  <p class="kicker">Your top projects</p>
  <h2 class="vf">{head}</h2>
  <ol class="rank">
    {#each top as [name, n], k}
      <li>
        <span class="t">{name}</span><span class="v num">{fmt(n)}</span>
        <span class="pb" style:--w="{(100 * n / max).toFixed(1)}%"></span>
      </li>
    {/each}
  </ol>
  {#if J.parallel_hour_share >= 0.05}
    <p class="note">{pct(J.parallel_hour_share)} of your active hours had two or more Claude sessions running at once.
      You switched projects within 10 minutes {fmt(J.quick_switches)} times.</p>
  {/if}
</Card>

<style>
  .rank { list-style: none; margin: 0; padding: 0; display: grid; gap: 16px; counter-reset: r; }
  .rank li { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: baseline; column-gap: 16px; row-gap: 8px; }
  .t { font-weight: 800; font-size: clamp(26px, 4.6vw, 52px); line-height: 1; letter-spacing: -.025em; overflow-wrap: anywhere; font-variation-settings: "wdth" 84; }
  li:first-child .t { font-size: clamp(40px, 8vw, 96px); font-variation-settings: "wdth" 100; }
  .v { font: 500 15px var(--mono); }
  .pb { grid-column: 1 / -1; height: 10px; border-radius: 5px; background: color-mix(in srgb, var(--fg) 14%, transparent); position: relative; overflow: hidden; }
  .pb::after { content: ""; position: absolute; inset: 0 auto 0 0; width: var(--w); background: var(--fg); border-radius: 5px; }
</style>
