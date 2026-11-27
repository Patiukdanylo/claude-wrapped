"""scan stage: turn config dirs into one Dataset."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ..model import Dataset
from .history import read_history
from .sources import find_config_dirs
from .transcripts import read_transcripts

__all__ = ["load", "find_config_dirs", "window"]


def load(dirs: list[Path], jobs: int = 0, now: datetime | None = None) -> Dataset:
    prompts, sessions, sources = [], [], []
    for d in dirs:
        label = d.name
        sources.append(label)
        h = d / "history.jsonl"
        if h.is_file():
            prompts.extend(read_history(h, label))
        sessions.extend(read_transcripts(d / "projects", label, jobs))
    prompts.sort(key=lambda p: p.when)
    return Dataset(prompts=prompts, sessions=sessions, sources=sources, now=now or datetime.now())


def window(ds: Dataset, start: datetime | None = None, end: datetime | None = None) -> Dataset:
    """Keep only what happened in [start, end). Sessions keep the prompts and replies inside the window."""
    if start is None and end is None:
        return ds
    inside = lambda t: (start is None or t >= start) and (end is None or t < end)
    sessions = []
    for s in ds.sessions:
        ps, rs = [p for p in s.prompts if inside(p.when)], [r for r in s.replies if inside(r.when)]
        if ps or rs:
            s.prompts, s.replies = ps, rs
            sessions.append(s)
    now = min(ds.now, end) if end else ds.now
    return Dataset(prompts=[p for p in ds.prompts if inside(p.when)], sessions=sessions, sources=ds.sources, now=now)
