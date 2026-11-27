"""scan stage: turn config dirs into one Dataset."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ..model import Dataset
from .history import read_history
from .sources import find_config_dirs
from .transcripts import read_transcripts

__all__ = ["load", "find_config_dirs"]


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
