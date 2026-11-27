# Insights backlog

Every metric and insight idea. Status: **proto** = in the v1 prototype, **tested** = checked on a real history, **idea** = not built.
Rule: an insight ships only with a minimum sample size, a baseline to compare against, and a caveat.

## Wrapped (counts and records)

- **proto** Total prompts, words, sessions, project folders, active days, prompts per active day
- **proto** Peak month and month bars, busiest day, current and longest streak with calendar heatmap
- **proto** 24h radial clock, weekday bars, after-midnight count
- **proto** Top projects, top words (stopwords removed), top one-word prompts, most used slash command
- **proto** Records: fastest burst (prompts in 10 min), longest prompt, longest session, first-ever prompt
- **proto** Screenshots and pasted text volume
- **proto** Claude's side: tool calls, tool mix, words written back vs typed, output tokens, model split
- **proto** Parallel sessions share (active hours with 2+ sessions)
- **proto** Language mix (non-English scripts, second-language practice)
- **proto** Interruptions (Esc mid-task) and the word typed right after

## Mirror (how you talk)

- **proto** Asking / doing / expressing split vs OpenAI baseline (hand-labelled sample; needs an automatic classifier)
- **proto** Persona from measured behaviour
- **proto** Eras by month (projects, prompt length, screenshot share)
- **proto** Pronouns: "I" vs "we" over time (Pennebaker)
- **proto** Tone: please/thanks/swearing/"still"/"perfect" counts vs YouGov baseline
- **proto** Typos: top typos, transposition share, typo rate by hour
- **proto** Curiosity: why/explain share per month (learning vs delegating)
- **proto** Median prompt length vs Semrush baseline, short-prompt share vs self-audits
- **proto** Reading time: wait after long vs short replies vs 238 wpm baseline
- **proto** Re-prompt rate (near-identical consecutive prompts) vs Google's ~7%
- **idea** Hedging and certainty words over time
- **idea** Emotional temperature by hour (frustration words)
- **idea** "Vocabulary growth": new technical terms per month (what you learned)

## Coach (tested on your data)

- **tested** Correction rate by time of day, session depth, prompt length
- **tested** Failed-fix chains: P(correction | 0, 1, 2 previous corrections)
- **tested** Numbered lists vs long unnumbered prompts
- **tested** Evidence attached to "still" (screenshot vs nothing): confounded by bug difficulty
- **tested** Project juggling within 10 minutes vs staying in one project
- **tested** Time cost: active hours, hours in fix cycles, hours in 2+ failure chains
- **tested** Intent vs scope markers ("I want", "because" vs file names, "only change / keep")
- **tested, not shown** Correction rate after Opus vs Sonnet replies (confounded by task difficulty)
- **tested, not shown** Which correction styles end a loop (samples too small)
- **idea** Plan-first sessions vs no plan: corrections per session
- **idea** Sessions started with a recap vs cold starts
- **idea** Context-size proxy (tokens in session) vs correction rate
- **idea** Weekly "habit score" to track the setlist habits over time

## Presentation

- **proto** Setlist of habits, verdict card ("what works / where the time goes"), sources, method note
- **idea** Generative "prompt fingerprint" art piece unique per user
- **idea** Story mode (one card per screen, tap through) and share card without prompt text
- **idea** Year-over-year comparison
