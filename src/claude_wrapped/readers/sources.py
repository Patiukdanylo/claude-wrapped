"""Find Claude Code config dirs: $CLAUDE_CONFIG_DIR, ~/.claude and any ~/.claude-* (extra accounts)."""
from __future__ import annotations

import os
from pathlib import Path


def has_history(d: Path) -> bool:
    return (d / "history.jsonl").is_file() or next((d / "projects").glob("*/*.jsonl"), None) is not None


def find_config_dirs(home: Path | None = None) -> list[Path]:
    home = home or Path.home()
    cands: list[Path] = []
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    if env:
        cands.append(Path(env).expanduser())
    cands.append(home / ".claude")
    cands.extend(sorted(home.glob(".claude-*")))
    out, seen = [], set()
    for d in cands:
        try:
            key = d.resolve()
        except OSError:
            continue
        if key not in seen and d.is_dir() and has_history(d):
            seen.add(key)
            out.append(d)
    return out
