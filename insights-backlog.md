# Insights backlog

Every metric and insight idea. Status: **v0.2** = shipped in the engine, **proto** = in the v1 prototype, **tested** = checked on a real history, **idea** = not built.
Rule: an insight ships only with a minimum sample size, a baseline to compare against, and a caveat.

## Wrapped (counts and records)

- **v0.2** Total prompts, words, sessions, project folders, active days, prompts per active day
- **v0.2** Peak month and month bars, busiest day, current and longest streak with calendar heatmap
- **v0.2** 24h radial clock, weekday bars, after-midnight count
- **proto** Top projects, top words (stopwords removed), top one-word prompts, most used slash command
- **v0.2** Records: fastest burst (prompts in 10 min), longest prompt, longest session, first-ever prompt
- **v0.2** Screenshots and pasted text volume
- **v0.2** Claude's side: tool calls, tool mix, words written back vs typed, output tokens, model split
- **v0.2** Parallel sessions share (active hours with 2+ sessions)
- **v0.2** Language mix (non-English scripts, second-language practice)
- **proto** Interruptions (Esc mid-task) and the word typed right after

## Mirror (how you talk)

- **proto** Asking / doing / expressing split vs OpenAI baseline (hand-labelled sample; needs an automatic classifier)
- **v0.2** Persona from measured behaviour
- **proto** Eras by month (projects, prompt length, screenshot share)
- **v0.2** Pronouns: "I" vs "we" over time (Pennebaker)
- **v0.2** Tone: please/thanks/swearing/"still"/"perfect" counts vs YouGov baseline
- **v0.2** Typos: top typos, transposition share, typo rate by hour
- **v0.2** Curiosity: why/explain share per month (learning vs delegating)
- **v0.2** Median prompt length vs Semrush baseline, short-prompt share vs self-audits
- **v0.2** Reading time: wait after long vs short replies vs 238 wpm baseline
- **v0.2** Re-prompt rate (near-identical consecutive prompts) vs Google's ~7%
- **idea** Hedging and certainty words over time
- **v0.2** Emotional temperature by hour: swear + praise share per time band ("emotional volume")
- **tested** Swear vs praise vs thanks ledger, monthly; laughter count
- **v0.2** Mood ratio: negative prompts (correction or swear) per positive prompt vs Google's ~7:1
- **tested** Swear target: words near the swear ("it / this / looks" vs "you"); swear rate by failed-fix depth
- **v0.2** Per-project mood: swear / praise / correction rate per project (needs 120+ prompts per project)
- **tested** Teach-back: "so X is Y?" restatements per month (validate the regex precision on a hand-checked sample)
- **tested** AI Fluency fingerprint: 11 Fluency Index behaviours as regex proxies per session (4+ prompts) vs the index
- **tested, weak** "Vocabulary growth": first use of terms from a curated tech list per month (list-biased; raw new-word counts follow Heaps' law and are dominated by typos and names)
- **idea** Anthropomorphism: greetings, "bro", asking the agent's opinion, apologising to it

## Coach (tested on your data)

- **v0.2** Correction rate by time of day, session depth, prompt length
- **v0.2** Failed-fix chains: P(correction | 0, 1, 2 previous corrections)
- **tested** Numbered lists vs long unnumbered prompts
- **tested** Evidence attached to "still" (screenshot vs nothing): confounded by bug difficulty
- **v0.2** Project juggling within 10 minutes vs staying in one project
- **tested** Time cost: active hours, hours in fix cycles, hours in 2+ failure chains
- **tested** Intent vs scope markers ("I want", "because" vs file names, "only change / keep")
- **tested, not shown** Correction rate after Opus vs Sonnet replies (confounded by task difficulty)
- **tested, not shown** Which correction styles end a loop (samples too small)
- **idea** Plan-first sessions vs no plan: corrections per session (needs users who actually use plan mode)
- **v0.2** Context-size proxy: correction rate on the next prompt by context tokens at the previous reply (40-80k ... 400k+)
- **v0.2** Silent fixes: how correction runs end (praise, moved on, walked away 30+ min, session ended)
- **v0.2** Agreement phrases in replies: "You're right" / "absolutely right" / "my mistake" counts, and after pushback vs other prompts
- **tested** Pushback rate ("no", "are you sure", "why did you") as a discernment signal
- **tested, hint** Returning after a break: first prompts after 1-7 days away from a project are longer with fewer corrections (confounded: a first prompt is rarely a "still broken")
- **tested** Correction rate by minutes into a work block (fatigue slope; may be flat)
- **idea** Sessions started with a recap vs cold starts
- **idea** Context-size proxy (tokens in session) vs correction rate
- **idea** Weekly "habit score" to track the setlist habits over time

## Agent autonomy (from session transcripts)

- **v0.2** Turn duration: median, p90, p99.9 of active agent time per typed prompt (drop internal gaps over 5 min) vs Anthropic's ~45 s median and 99.9th percentile
- **v0.2** Longest autonomous turn (minutes, tool calls, prompt length, hour) as a record
- **v0.2** Permission mode share per session (auto / default / acceptEdits / plan) vs Anthropic's auto-approve by experience
- **v0.2** Interrupt rate per typed turn vs Anthropic's 5% (new) to 9% (experienced); tool-call rejections
- **v0.2** Subagents launched (by type), skills invoked, AskUserQuestion count
- **tested** Who waits for whom: agent active hours vs hours the agent waited for the user's reply
- **tested** Parallel juggling: share of 2+ minute turns during which the user prompted another session
- **tested** Autonomy by hour: words per prompt vs tool calls per turn by time band ("night shift")
- **v0.2** Leverage record: shortest prompt with the longest run
- **idea** Effort level and thinking time per turn (effort field, thinkingDurationMs) vs correction rate
- **idea** Compaction events per session and correction rate right after a compaction

## Presentation

- **proto** Setlist of habits, verdict card ("what works / where the time goes"), sources, method note
- **idea** Generative "prompt fingerprint" art piece unique per user
- **v0.2** Story mode (one card per screen, tap through) and share card without prompt text
- **idea** Year-over-year comparison
