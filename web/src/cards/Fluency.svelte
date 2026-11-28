<script>
  import Card from "./Card.svelte";
  import Receipt from "./Receipt.svelte";
  import { fmt, pct } from "../lib/format.js";
  let { D } = $props();
  const F = D.fluency, rows = Object.entries(F.behaviours).sort((a, b) => b[1].you - a[1].you);
  const ahead = rows.filter(([, b]) => b.you > b.index).length;
  const best = rows.reduce((a, r) => (r[1].you - r[1].index > a[1].you - a[1].index ? r : a));
</script>

<Card id="fluency" ground="paper">
  <p class="kicker">Your AI fluency fingerprint</p>
  <h2 class="vf">Your edge: {best[0]}.</h2>
  <p class="lede">Share of your {fmt(F.sessions)} sessions (4+ prompts) that show each behaviour at least once. You're ahead of the index on {ahead} of {rows.length}.</p>
  <div class="fl">
    {#each rows as [name, b]}
      <div class="row" data-tip="{name}: you {pct(b.you)}, index {pct(b.index)}">
        <span class="lab">{name}</span>
        <span class="track"><i style:width="{(100 * b.you).toFixed(1)}%"></i><b style:left="{(100 * b.index).toFixed(1)}%"></b></span>
        <span class="val num">{pct(b.you)}</span>
      </div>
    {/each}
  </div>
  <p class="note">Bar: you. Tick: the AI Fluency Index.</p>
  <Receipt i={{ baseline: "9,830 Claude.ai conversations, January 2026.", source: { name: "Anthropic, AI Fluency Index", url: "https://academy.claude.com/tutorials/the-ai-fluency-index" },
    caveat: "Rough word-list proxies against a classifier, and coding sessions against chats. Read the shape, not the score." }} />
</Card>

<style>
  .fl { display: grid; gap: 12px; }
  .row { display: grid; grid-template-columns: minmax(120px, 230px) 1fr 52px; gap: 14px; align-items: center; }
  .lab { font-size: 17px; font-weight: 600; }
  .track { position: relative; height: 16px; border-radius: 8px; background: color-mix(in srgb, var(--fg) 10%, transparent); }
  .track i { position: absolute; inset: 0 auto 0 0; border-radius: 8px; background: var(--mark); }
  .track b { position: absolute; top: -5px; bottom: -5px; width: 3px; margin-left: -1.5px; background: var(--fg); border-radius: 2px; }
  .val { font: 500 14px var(--mono); text-align: right; }
  @media (max-width: 560px) { .row { grid-template-columns: 1fr 48px; } .lab { grid-column: 1 / -1; } }
</style>
