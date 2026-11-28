---
name: wrapped
description: Build the person's Claude Wrapped report, a private local page about how they work with Claude Code (prompts, rhythm, streaks, corrections, tested tips), and open it in the browser. Use when they type /wrapped or ask for their Claude Wrapped, year in review or usage report.
argument-hint: "[--year 2026 | --since 2026-06-01] [--redact] [--demo]"
---

Run this as one Bash command, passing on any arguments the person gave:

```bash
PYTHONPATH="${CLAUDE_PLUGIN_ROOT}" python3 -m wrapped $ARGUMENTS
```

It reads the local Claude Code history (`~/.claude`, `~/.claude-*`), writes `claude-wrapped.html` and a share card to
`~/Downloads`, and opens the report. It never uses the network and needs only Python 3.10+.

Then reply in 3-5 short lines: where the report is, the headline numbers and any tips from the output. Do not read the
history files or the report yourself: the person's prompts stay out of this chat.

If it fails:
- `python3` missing or older than 3.10 → say so and how to install it (macOS: `brew install python`).
- "No Claude Code history found" → ask where their Claude config dir is, then rerun with `--dir PATH`.
- Options: `--year 2026` or `--since YYYY-MM-DD` for a period, `--redact` to leave out top words and project names,
  `--demo` for a synthetic example, `--out PATH` for another location.
