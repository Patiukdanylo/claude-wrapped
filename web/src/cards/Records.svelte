<script>
  import Card from "./Card.svelte";
  import { day, duration, fmt } from "../lib/format.js";
  let { D } = $props();
  const R = D.records || {}, S = D.sessions || {}, A = D.autonomy || {};
  const time = s => s?.length > 10 ? s.slice(11, 16) : "";
  const facts = [
    R.first_prompt && [`${day(R.first_prompt)}`, `your very first prompt${time(R.first_prompt) ? `, at ${time(R.first_prompt)}` : ""}. Where it started.`],
    R.burst_10min?.prompts && [fmt(R.burst_10min.prompts), `prompts in 10 minutes, your fastest burst (${day(R.burst_10min.at)})`],
    R.longest_prompt?.words && [fmt(R.longest_prompt.words), `words in your longest prompt`],
    S.longest?.prompts && [fmt(S.longest.prompts), `prompts in your longest session${S.longest.hours ? `, over ${S.longest.hours} hours` : ""}`],
    A.available && A.leverage && [`${A.leverage.prompt_words} → ${fmt(A.leverage.tool_calls)}`, `words typed to tool calls: your best leverage, ${duration(A.leverage.minutes * 60)} of work`],
    R.top_commands?.[0] && [fmt(R.top_commands[0][1]), `times you ran ${R.top_commands[0][0]}, your most used command`],
    S.interrupts && [fmt(S.interrupts), `times you stopped Claude mid-task`],
  ].filter(Boolean);
</script>

{#if facts.length >= 3}
  <Card id="records" ground="lime">
    <p class="kicker">Personal bests</p>
    <h2 class="vf">Small facts, big energy.</h2>
    <div class="facts">
      {#each facts as [big, text]}
        <div class="fact"><b class="num">{big}</b><span>{text}</span></div>
      {/each}
    </div>
  </Card>
{/if}

<style>
  .facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 230px), 1fr)); gap: 34px 30px; }
  .fact { display: grid; gap: 6px; align-content: start; }
  .fact b { font-size: clamp(40px, 5.6vw, 64px); font-weight: 800; line-height: .95; letter-spacing: -.035em; font-variation-settings: "wdth" 86; }
  .fact:nth-child(3n + 1) b { font-size: clamp(52px, 7.6vw, 88px); font-variation-settings: "wdth" 100; }
  .fact span { font-size: 16px; color: var(--soft); max-width: 24em; }
</style>
