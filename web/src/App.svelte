<script>
  import { onMount } from "svelte";
  import { motion } from "./lib/motion.js";
  import { createLens } from "./lib/lens.js";
  import { tooltips } from "./lib/ui.js";
  import { dayList } from "./lib/format.js";
  import Hero from "./cards/Hero.svelte";
  import Act from "./cards/Act.svelte";
  import Volume from "./cards/Volume.svelte";
  import Months from "./cards/Months.svelte";
  import Streak from "./cards/Streak.svelte";
  import Clock from "./cards/Clock.svelte";
  import Projects from "./cards/Projects.svelte";
  import Words from "./cards/Words.svelte";
  import Records from "./cards/Records.svelte";
  import Persona from "./cards/Persona.svelte";
  import Tone from "./cards/Tone.svelte";
  import ClaudeSide from "./cards/ClaudeSide.svelte";
  import Leash from "./cards/Leash.svelte";
  import Typos from "./cards/Typos.svelte";
  import Curiosity from "./cards/Curiosity.svelte";
  import Fluency from "./cards/Fluency.svelte";
  import Compare from "./cards/Compare.svelte";
  import Coach from "./cards/Coach.svelte";
  import Endings from "./cards/Endings.svelte";
  import Share from "./cards/Share.svelte";
  import Method from "./cards/Method.svelte";

  let { D, share, only } = $props();
  const REPO = "https://github.com/Patiukdanylo/claude-wrapped";
  motion.settled = !!only;
  if (only) document.documentElement.classList.add("settled");

  const days = dayList(D);
  const insight = id => D.insights.find(i => i.id === id);
  const has = {
    months: Object.keys(D.rhythm.months || {}).length >= 2,
    projects: D.juggling?.top_projects?.length >= 2,
    words: D.words?.top_words?.length >= 3,
    claude: D.tools?.available && D.tools.tool_calls > 0,
    leash: D.autonomy?.available && D.autonomy.longest_turn,
    typos: D.typos?.top?.length >= 3,
    fluency: D.fluency?.sessions >= 20,
    endings: Object.values(D.corrections?.run_endings || {}).reduce((s, n) => s + n, 0) >= 20,
  };
  // insights shown as receipts on their own card don't repeat in "How you compare"
  const used = new Set(["peak", "mood", "polite", "curious", "pronouns", ...(has.leash ? ["turn", "interrupt"] : [])]);
  const compare = D.insights.filter(i => i.layer !== "coach" && !used.has(i.id));
  const coach = D.insights.filter(i => i.layer === "coach");
  const GROUNDS = ["lime", "cobalt", "pink", "orange", "paper"];

  let tip, lensOn = $state(false), lens, progress = $state(0), ticks = $state([]);

  onMount(() => {
    tooltips(tip);
    if (only) {
      document.querySelectorAll("section.card").forEach(c => { if (c.id !== only) c.remove(); });
      return;
    }
    lens = createLens(document.getElementById("reel"));
    let saved = null;
    try { saved = localStorage.getItem("wrapped-lens"); } catch {}
    lensOn = saved ? saved === "on" : !motion.reduced;
    lens.set(lensOn);

    const measure = () => {
      const h = document.documentElement.scrollHeight - innerHeight || 1;
      progress = Math.min(1, scrollY / h);
      ticks = [...document.querySelectorAll(".g-red")].map(a => Math.min(1, a.offsetTop / h));
    };
    measure();
    addEventListener("scroll", measure, { passive: true });
    addEventListener("resize", measure);

    const keys = e => {
      if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.("button, a, summary, input")) return;
      const step = { ArrowDown: 1, ArrowRight: 1, j: 1, " ": e.shiftKey ? -1 : 1, ArrowUp: -1, ArrowLeft: -1, k: -1 }[e.key];
      if (!step) return;
      const cards = [...document.querySelectorAll("section.card")], y = scrollY + innerHeight * 0.3;
      const cur = cards.reduce((at, c, i) => (c.offsetTop <= y ? i : at), 0);
      e.preventDefault();
      cards[Math.max(0, Math.min(cards.length - 1, cur + step))].scrollIntoView({ behavior: motion.reduced ? "auto" : "smooth" });
    };
    addEventListener("keydown", keys);
    return () => { lens.destroy(); removeEventListener("scroll", measure); removeEventListener("resize", measure); removeEventListener("keydown", keys); };
  });

  function toggleLens() {
    lensOn = !lensOn;
    lens.set(lensOn);
    try { localStorage.setItem("wrapped-lens", lensOn ? "on" : "off"); } catch {}
  }
</script>

<div class="tip" bind:this={tip} hidden></div>
<div class="vignette" aria-hidden="true"></div>

<main id="reel">
  <Hero {D} {days} />

  <Act id="act-wrapped" n={1} word="Wrapped">The counts. Streaks, peaks, records and the hours you keep.</Act>
  <Volume {D} />
  {#if has.months}<Months {D} />{/if}
  <Streak {D} {days} />
  <Clock {D} {insight} />
  {#if has.projects}<Projects {D} />{/if}
  {#if has.words}<Words {D} />{/if}
  <Records {D} />

  <Act id="act-mirror" n={2} word="Mirror">How you talk to Claude, and what it set in motion on the other side.</Act>
  {#if D.persona}<Persona P={D.persona} />{/if}
  <Tone {D} {insight} />
  {#if has.claude}<ClaudeSide {D} />{/if}
  {#if has.leash}<Leash {D} {insight} />{/if}
  {#if has.typos}<Typos {D} />{/if}
  <Curiosity {D} {insight} />
  {#if has.fluency}<Fluency {D} />{/if}
  {#if compare.length}<Compare list={compare} />{/if}

  <Act id="act-coach" n={3} word="Coach">Advice tested on your own history: each tip compares you with yourself, not with an average.</Act>
  {#each coach as i, k (i.id)}
    <Coach {D} {i} ground={GROUNDS[k % GROUNDS.length]} />
  {:else}
    <section class="card g-lime" id="coach-empty"><div class="in">
      <h2 class="vf">Not enough history for tested advice yet.</h2>
      <p class="lede">Tips appear once each group you're compared on has 40+ prompts. Keep going and run <code>/wrapped</code> again.</p>
    </div></section>
  {/each}
  {#if has.endings}<Endings {D} />{/if}

  <Share {share} />
  <Method {D} />
</main>

{#if !only}
  <div class="rail" aria-hidden="true">
    <i style:height="{(progress * 100).toFixed(2)}%"></i>
    {#each ticks as t}<b style:top="{(t * 100).toFixed(2)}%"></b>{/each}
  </div>
  <button type="button" class="switch" aria-pressed={lensOn} onclick={toggleLens}>{lensOn ? "Flat view" : "Lens view"}</button>
  {#if D.meta.demo}
    <div class="banner"><span>A demo for a made-up user. Get yours:</span>
      <code>/plugin marketplace add Patiukdanylo/claude-wrapped</code><a href={REPO} rel="noreferrer">GitHub</a></div>
  {/if}
{/if}
