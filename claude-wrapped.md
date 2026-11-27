# Claude Wrapped

A local tool that reads your AI coding agent history and turns it into an honest, research-backed, art-like report about how you talk to your agents: a Wrapped-style story with fun facts, insights tested on your own data, and habits worth changing.

## Goals

- **Honest mirror**: show people how they actually prompt (rhythm, tone, habits, failure loops), not just token counts.
- **Tested on your data**: every piece of advice is checked against the user's own history before it is shown (for example, "your third fix attempt fails 2.2x more often").
- **Research-backed**: each insight links to a study or a real-world comparison, with sample sizes and caveats.
- **Beautiful enough to share**: an expressive, art-like visual story people want to screenshot, plus a share card that contains no prompt text.
- **Private by design**: runs fully on the user's machine. No network calls, no LLM required, no prompt text leaves the computer.

## Scope

- v1 input: Claude Code (`~/.claude/history.jsonl` and session transcripts in `~/.claude/projects/**.jsonl`), with support for several config dirs (multiple accounts).
- Later inputs: Codex CLI, Cursor, Gemini CLI, ChatGPT and Claude.ai exports.
- Output: one self-contained HTML report (story mode + full report), a JSON of aggregates, and a share card image.
- Not in scope: uploading data, team dashboards, or any server.

## Key ideas

- **Three layers**: (1) Wrapped: playful counts and records; (2) Mirror: patterns in how you talk (asking/doing/expressing, pronouns, tone, typos, curiosity); (3) Coach: tested advice with numbers from your own logs.
- **Correction chains** are the core metric: how often a prompt is a "still doesn't work", and how that changes with time of day, session depth, prompt length, project juggling and previous failures.
- **Comparisons**: research baselines (OpenAI usage study, Anthropic Economic Index, METR, Laban et al., Aalto typing study, YouGov politeness) and similar self-audits.
- **Personas** derived from measured behaviour, never from guesses.
- **Generative art**: a unique "prompt fingerprint" drawn from each user's own rhythm.

## Competitors (Nov 2026)

cc-wrapped (levifig), claude-wrapped and claude-code-wrapped (PyPI), Year in Code (ccusage), CC Wrapped (Yurukusa), AI-Wrapped (MIT Media Lab research tool). They mostly show tokens, streaks and models. The gap: honest coaching, insights tested on the user's own data, and research context.

## Usage (v0.2)

See README.md. Short version: `claude-wrapped --open` builds `out/wrapped.html` and a share card;
`claude-wrapped demo` builds the same report for a synthetic user (used for the README screenshots).

Layout: `readers/` build a `Dataset` (`model.py`); `metrics/` holds 14 families; `insights.py` turns aggregates into
insights with a minimum sample, baseline, source and caveat; `render.py` fills `templates/report.html`; `share.py`
draws the share card; `demo.py` generates the synthetic user. Tests never touch real history.

## Next steps (mandatory, in order)

Status 2026-11-27: steps 1-7 done in v0.2 (engine, readers, 15 metric families, insight rules, renderer, privacy
pass with `--redact`, SVG share card). Since then: AI Fluency
fingerprint (16 families), silent fixes, agreement phrases, emotional temperature by hour, `--year` / `--since`.


1. **Engine skeleton**: one CLI (`claude-wrapped`) with `scan → analyse → render` stages; Python stdlib only, so it runs with `uvx`/`pipx`.
2. **Readers**: Claude Code history + transcripts, multi config dir, dedupe assistant usage by message id, strip `[Image]`/`[Pasted text]` placeholders, second-level timestamps from transcripts.
3. **Metric modules**: one file per metric family (volume, rhythm, streaks, words, tone, typos, curiosity, corrections, chains, sessions, juggling, reading time, interrupts, tools, models), each with a test on a synthetic fixture.
4. **Insight rules**: each insight has a minimum sample size, a comparison baseline, a source link and a caveat; insights below the threshold are hidden, not guessed.
5. **Renderer**: turn the prototype design into a template fed by the aggregates JSON; story mode (one card per screen) plus full report.
6. **Privacy pass**: no prompt text in output unless the user opts in to quotes; a `--redact` default; a test that fails if any raw prompt appears in the report.
7. **Share card**: PNG/SVG summary with no prompt text.
8. **Validation**: run on 3–5 volunteers' histories (locally, by them), collect which insights felt true or wrong.
9. **Launch**: README with screenshots of a synthetic demo user, then post (r/ClaudeAI, Hacker News "Show HN", DEV).
10. **More sources**: Codex CLI, Cursor, ChatGPT export.

## Files

- `research.md`: sources and what each one says.
- `insights-backlog.md`: every metric and insight idea with its status.
- `prototype/` (gitignored): working prototypes built on one real history.
