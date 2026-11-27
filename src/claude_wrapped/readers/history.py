"""Read history.jsonl: one line per prompt the person sent, with a millisecond timestamp."""
from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from ..model import Prompt
from ..text import clean, count_images, kind_of, pasted_lines


def read_history(path: Path, source: str) -> Iterator[Prompt]:
    seen: set[tuple[float, str]] = set()
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            raw, ts = r.get("display"), r.get("timestamp")
            if not isinstance(raw, str) or not raw.strip() or not isinstance(ts, (int, float)):
                continue
            if (ts, raw) in seen:  # exact duplicate line
                continue
            seen.add((ts, raw))
            try:
                when = datetime.fromtimestamp(ts / 1000)
            except (ValueError, OverflowError, OSError):  # timestamp outside what datetime can hold
                continue
            yield Prompt(
                when=when,
                text=clean(raw),
                kind=kind_of(raw),
                images=count_images(raw),
                pasted_lines=pasted_lines(raw),
                project=str(r.get("project") or ""),
                session=str(r.get("sessionId") or ""),
                source=source,
            )
