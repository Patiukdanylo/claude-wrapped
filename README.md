# Claude Wrapped

Your year with Claude Code as a page of cards: what you did, how you talk to your agent, and which habits cost
you time. Runs on your machine. Nothing leaves it.

<p>
<img src=".github/assets/hero.png" width="49%" alt="Hero card: a 3D ring with one spike per day around the shape of your hours">
<img src=".github/assets/streaks.png" width="49%" alt="Streak card: the longest run as a 3D wave above a calendar of raised blocks">
<img src=".github/assets/clock.png" width="49%" alt="Prime time card: a 24-hour clock of raised wedges and prompts per weekday">
<img src=".github/assets/coach.png" width="49%" alt="Coach card: two failed fixes in a row, then reset">
</p>

<sub>Screenshots from a synthetic demo user.</sub>

## Install

In Claude Code:

```
/plugin marketplace add Patiukdanylo/claude-wrapped
/plugin install wrapped@claude-wrapped
```

Then type `/wrapped`. It writes `~/Downloads/claude-wrapped.html` and opens it. Needs Python 3.10+, nothing else.

Ask for a period or a lighter version in plain words, or pass options: `/wrapped --year 2026`, `--since 2026-06-01`,
`--redact` (no top words or project names), `--demo` (a synthetic user).

## What you get

- **Wrapped**: prompts, streaks, peak hours, records, and Claude's side (tool calls, models, words back).
- **Mirror**: politeness, mood, prompt length, re-prompts, reading speed, curiosity, and an AI Fluency fingerprint,
  each next to a published baseline.
- **Coach**: advice tested on your own history, such as how your correction rate changes after two failed fixes,
  at night, deep into a session or with a full context.
- A **persona** and a **share card** with numbers only.

## Private and honest

- Reads only `~/.claude/history.jsonl` and session transcripts (plus `~/.claude-*` dirs for extra accounts).
- No network, no LLM, no analytics. The page loads nothing from the web, and its Content-Security-Policy blocks any
  connection. No prompt text ends up in the report.
- An insight needs 40+ prompts per group, a source and a caveat. Below that it is hidden, never guessed.

## Without Claude Code

```sh
git clone https://github.com/Patiukdanylo/claude-wrapped && cd claude-wrapped
python3 -m wrapped            # add --demo for the synthetic user
python3 -m unittest           # one smoke test
```

`wrapped/` is the whole program, standard library only: `history.py` reads, `metrics/` measures, `insights.py`
judges, `report.py` fills `assets/report.html`, one self-contained page with fonts inlined and no network access.

That page is built from the Svelte source in `web/`. You only need Node to change the design:

```sh
cd web && npm install
npm run dev                   # live preview with demo data (dev:real for yours)
npm run build                 # writes wrapped/assets/report.html
```

## License

[MIT](LICENSE)
