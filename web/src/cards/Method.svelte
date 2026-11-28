<script>
  import Card from "./Card.svelte";
  let { D } = $props();
  const M = D.meta;
</script>

<Card id="method" ground="paper">
  <p class="kicker">How this was made</p>
  <h2 class="vf">Counted, not guessed.</h2>
  <ul>
    <li>Read from <code>history.jsonl</code> and session transcripts in {M.sources.join(", ")}, on this machine only. No network, no AI model, no analytics.</li>
    <li>Prompts are what you typed: no slash commands, no <code>!</code> shell lines. Claude's replies are de-duplicated by message id.</li>
    <li>Corrections are prompts with words like still, again, broken, wrong or not working. Word lists miss sarcasm and context.</li>
    <li>Every insight needs 40+ prompts per group, a baseline, a source and a caveat. Below that it's hidden.</li>
    <li>These are associations, not causes: harder bugs need more tries whenever you work on them.</li>
  </ul>
  <p class="note">Run it again any time with <code>/wrapped</code>. Add <code>--since 2026-06-01</code> for a period, or <code>--redact</code> to leave out your words and project names.</p>
  <p class="note mono">claude-wrapped {M.version} · {M.generated}{M.redacted ? " · redacted" : ""}</p>
</Card>

<style>
  ul { margin: 0; padding-left: 1.1em; max-width: 40em; font-size: 17px; display: grid; gap: 8px; }
  code { font: 500 .88em var(--mono); background: color-mix(in srgb, var(--fg) 8%, transparent); padding: 1px 6px; border-radius: 5px; }
  .mono { font: 500 13px var(--mono); }
</style>
