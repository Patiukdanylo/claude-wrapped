<script>
  import Card from "./Card.svelte";
  import { countUp } from "../lib/ui.js";
  import { fmt, plural } from "../lib/format.js";
  let { D } = $props();
  const V = D.volume;
  // a novel runs about 90,000 words, a page about 300
  const scale = V.words >= 45000 ? `about ${Math.round(V.words / 90000) || 1} novel${Math.round(V.words / 90000) > 1 ? "s" : ""}`
    : `about ${fmt(Math.max(1, Math.round(V.words / 300)))} pages`;
</script>

<Card id="volume" ground="cobalt">
  <p class="kicker">You typed</p>
  <div class="mega" use:countUp>{fmt(V.prompts)}</div>
  <h2 class="vf">prompts.</h2>
  <p class="lede">
    That's {fmt(V.words)} words of your own, {scale}, spread over {plural(V.sessions, "session")}
    and {plural(V.projects, "project folder")}.
  </p>
  <div class="stats">
    <div class="stat"><b use:countUp>{fmt(V.active_days)}</b><span>days with at least one prompt, out of {fmt(V.span_days)}</span></div>
    <div class="stat"><b>{fmt(Math.round(V.per_active_day))}</b><span>prompts on an average active day</span></div>
    {#if V.images}<div class="stat"><b use:countUp>{fmt(V.images)}</b><span>screenshots pasted in</span></div>{/if}
    {#if V.pasted_lines}<div class="stat"><b use:countUp>{fmt(V.pasted_lines)}</b><span>lines of pasted text</span></div>{/if}
    {#if V.commands}<div class="stat"><b>{fmt(V.commands)}</b><span>slash commands run</span></div>{/if}
  </div>
</Card>
