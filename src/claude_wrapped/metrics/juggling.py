"""Juggling: switching project within 10 minutes, and hours with two or more sessions going at once.
Correction rates are compared for prompts right after a switch versus prompts that stayed put."""
from collections import defaultdict
from datetime import timedelta

from ..model import Dataset
from .common import rate, share
from .corrections import is_correction

WINDOW = timedelta(minutes=10)


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.project]
    switched, stayed, switches = [], [], 0
    for a, b in zip(T, T[1:]):
        if b.when - a.when > WINDOW or not b.text:
            continue
        if a.project != b.project:
            switches += 1
            switched.append(is_correction(b))
        else:
            stayed.append(is_correction(b))
    hours: dict[str, set] = defaultdict(set)
    for p in ds.typed:
        hours[p.when.strftime("%Y-%m-%d %H")].add(p.session or p.project)
    projects = defaultdict(int)
    for p in T:
        projects[p.project.rstrip("/").rsplit("/", 1)[-1] or p.project] += 1
    return {
        "quick_switches": switches,
        "parallel_hour_share": share(sum(len(s) >= 2 for s in hours.values()), len(hours)),
        "correction_after_switch": rate(switched),
        "correction_when_staying": rate(stayed),
        "top_projects": sorted(projects.items(), key=lambda kv: -kv[1])[:6],
    }
