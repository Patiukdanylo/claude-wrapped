# Claude Wrapped

[![tests](https://github.com/Patiukdanylo/claude-wrapped/actions/workflows/tests.yml/badge.svg)](https://github.com/Patiukdanylo/claude-wrapped/actions/workflows/tests.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-c8f53c.svg)](LICENSE)

**An honest, research-backed Wrapped for your Claude Code history.** It runs on your machine, reads your local
history and turns it into a visual story: what you did, how you talk to your agent, and which habits cost you time.
Every piece of advice is checked against your own data first.

![Claude Wrapped hero card: the hour-of-day fingerprint](docs/img/hero.png)

> All screenshots come from `claude-wrapped demo`, a synthetic user. No real history is in this repo.

## Quick start

Python 3.10+ and no dependencies.

```sh
uvx --from git+https://github.com/Patiukdanylo/claude-wrapped claude-wrapped --open
```

or

```sh
pipx install git+https://github.com/Patiukdanylo/claude-wrapped
claude-wrapped --open
```

This writes `out/wrapped.html` (the report) and `out/wrapped-share.svg` (a share card with no prompt text).
Want to see it before you point it at your own history? Run `claude-wrapped demo --open`.

## What you get

The report is a reel of full-screen cards in three acts.

**1. Wrapped**: counts and records. Prompts, words, sessions, streaks, peak hour, busiest day, fastest burst,
longest autonomous run, and Claude's side (tool calls, models, words written back).

<p>
<img src="docs/img/volume.png" width="49%" alt="Volume card: total prompts and stats">
<img src="docs/img/rhythm.png" width="49%" alt="Rhythm card: prompts by hour and weekday">
<img src="docs/img/streaks.png" width="49%" alt="Streak card: calendar heatmap and months">
<img src="docs/img/claude.png" width="49%" alt="Claude's side: tool calls and model split">
</p>

**2. Mirror**: how you talk to your agent. Politeness, mood ratio, prompt length, re-prompts, reading speed,
curiosity (learning vs delegating), I vs we, interrupts, typos and languages, each next to a published baseline.
It also draws an **AI Fluency fingerprint**: how often your sessions show the behaviours from Anthropic's AI Fluency Index.

<p><img src="docs/img/fluency.png" width="70%" alt="AI Fluency fingerprint: your share per behaviour against the index"></p>

**3. Coach**: advice that is tested on your history. How your correction rate ("still broken") changes after failed
fixes, by time of day, deep into a session, by context size, per project and after switching projects.

<p>
<img src="docs/img/i-chain.png" width="49%" alt="Insight card: two strikes then reset">
<img src="docs/img/coach.png" width="49%" alt="Coach card: correction rate after failed fixes and by time">
</p>

It ends with a **persona** picked from measured behaviour and a **share card** that contains numbers only.

On a phone it reads as a story: one card per screen. On a laptop, use the arrow keys or space to move between cards.

<p><img src="docs/img/mobile.png" alt="Three cards on a phone-sized screen"></p>

<p><img src="docs/img/share-card.png" width="320" alt="Share card: persona, hour fingerprint and four stats"></p>

## How it differs

Most Claude Code wrappeds count tokens, streaks and models. This one counts those too, then asks what your
history says about your habits, compares it with published research, and hides anything the data cannot back up.

## Honest by design

- **No guessing**: an insight needs 40+ prompts per group. Below that it is hidden.
- **Every insight cites a source**: a baseline (Laban et al., Anthropic's autonomy study, Google's IDE sentiment
  study, YouGov, Semrush and more), a link and a caveat. See [research.md](research.md).
- **Associations, not causes**: harder bugs need more tries no matter when you work on them. The report says so.

## Private by design

- Reads `~/.claude/history.jsonl` and `~/.claude/projects/**/*.jsonl` (plus any `~/.claude-*` config dirs for
  extra accounts). Nothing else.
- No network: no API calls, no LLM, no analytics. The HTML loads no fonts or scripts from the web, and a
  Content-Security-Policy blocks any connection.
- No prompt text in the output. The report holds aggregates and single words (your top words and typos).
  `--redact` removes those too. A test fails if a prompt ever shows up in the report.

## Commands

```sh
claude-wrapped                       # same as `render`
claude-wrapped render --open         # read history, write out/wrapped.html and the share card
claude-wrapped render --redact       # leave out top words, typos, project and command names
claude-wrapped render --dir ~/.claude-work   # pick config dirs (repeatable)
claude-wrapped --year 2026           # wrap one calendar year (or --since 2026-06-01)
claude-wrapped analyse -o stats.json # aggregates only, as JSON
claude-wrapped render --from stats.json      # render from saved aggregates
claude-wrapped scan                  # what history was found
claude-wrapped demo --open           # a synthetic user, for a first look
```

## What it measures

`src/claude_wrapped/metrics/` holds one module per family. Each one is tested on a synthetic config dir.

- **volume, rhythm, streaks, records**: how much, when, and personal bests
- **words, tone, typos, curiosity, pronouns, fluency**: how you write and steer
- **corrections**: the core metric, split by failed-fix chain, time, session depth, prompt length and project
- **context**: correction rate by context size, and reading speed between turns
- **juggling**: switching projects within 10 minutes, and parallel sessions
- **sessions, autonomy, tools**: turn length, tool calls per turn, interrupts, permission modes, models

Rules live in `insights.py`. Every idea, tested or not, is listed in [insights-backlog.md](insights-backlog.md).

## Development

```sh
git clone https://github.com/Patiukdanylo/claude-wrapped && cd claude-wrapped
PYTHONPATH=src python3 -m unittest discover -s tests -t .
PYTHONPATH=src python3 -m claude_wrapped demo --open
scripts/screenshots.sh   # rebuild the README images from the demo user (needs Chrome)
```

Pipeline: `readers/` → `Dataset` (`model.py`) → `metrics/` → `insights.py` → `render.py` + `templates/report.html`.
Standard library only.

## Roadmap

- More sources: Codex CLI, Cursor, Gemini CLI, ChatGPT and Claude.ai exports
- Validation with volunteers: which insights felt true, which felt wrong
- Year-over-year comparison and a PNG export of the share card

## License

[MIT](LICENSE)
