"""Corrections: how often a prompt says 'that did not work', what makes it likelier, and project juggling.

The core metric: how often a prompt says 'that did not work', and what makes it likelier.

A correction is a typed prompt matching CORRECTION. Rates are split by time of day, depth in the
session, prompt length and by failed-fix chain (how many corrections came right before it).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta

from ..model import Dataset, Prompt
from ..text import is_fix, tokens
from .common import BANDS, band, rate, share
from .language import TONE

DEPTHS = (("1-5", 1, 5), ("6-15", 6, 15), ("16-40", 16, 40), ("41+", 41, 10**9))
LENGTHS = (("1-5", 1, 5), ("6-20", 6, 20), ("21-60", 21, 60), ("61+", 61, 10**9))
MIN_PROJECT = 120  # prompts before a project gets its own rate
SWITCH = timedelta(minutes=10)


def is_correction(p: Prompt) -> bool:
    return is_fix(p.text)


def is_reprompt(a: Prompt, b: Prompt) -> bool:
    """b repeats a: 3+ words and at least 80% word overlap (Jaccard). Google counts these as a struggle signal."""
    ta, tb = set(tokens(a.text)), set(tokens(b.text))
    if len(ta) < 3 or len(tb) < 3:
        return False
    return len(ta & tb) / len(ta | tb) >= 0.8


def run_end(last: Prompt, nxt: Prompt | None) -> str:
    """How a run of corrections ended: praised, walked away (30+ min), session ended, or moved on."""
    if nxt is None:
        return "session ended"
    if nxt.when - last.when >= timedelta(minutes=30):
        return "walked away"
    if TONE["praise"].search(nxt.text) or TONE["thanks"].search(nxt.text):
        return "praised"
    return "moved on"


def _project_name(path: str) -> str:
    return path.rstrip("/").rsplit("/", 1)[-1] or path


def _label(table, v):
    return next(name for name, lo, hi in table if lo <= v <= hi)


def corrections(ds: Dataset) -> dict:
    sessions: dict[str, list[Prompt]] = defaultdict(list)
    for p in ds.typed:
        if p.text:
            sessions[p.session or f"_{p.when.date()}"].append(p)
    flags, by_band, depth, length, chain = [], defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    repeats: list[bool] = []
    project: dict[str, list[bool]] = defaultdict(list)
    endings: Counter[str] = Counter()
    for ps in sessions.values():
        prev = 0
        ps = sorted(ps, key=lambda p: p.when)
        repeats.extend(is_reprompt(a, b) for a, b in zip(ps, ps[1:]))
        for i, p in enumerate(ps):
            if is_correction(p) and (i + 1 == len(ps) or not is_correction(ps[i + 1])):
                endings[run_end(p, ps[i + 1] if i + 1 < len(ps) else None)] += 1
        for i, p in enumerate(ps, start=1):
            c = is_correction(p)
            flags.append(c)
            if p.project:
                project[_project_name(p.project)].append(c)
            by_band[band(p.when.hour)].append(c)
            depth[_label(DEPTHS, i)].append(c)
            length[_label(LENGTHS, max(1, p.words))].append(c)
            chain[str(min(prev, 2)) + ("+" if prev >= 2 else "")].append(c)
            prev = prev + 1 if c else 0
    order = lambda table, d: {name: rate(d[name]) for name, *_ in table if name in d}
    return {
        "overall": rate(flags),
        "by_time": order(BANDS, by_band),
        "by_depth": order(DEPTHS, depth),
        "by_length": order(LENGTHS, length),
        "by_previous_corrections": {k: rate(chain[k]) for k in ("0", "1", "2+") if k in chain},
        "reprompts": rate(repeats),
        "run_endings": dict(endings.most_common()),
        "by_project": sorted(([k, rate(v)] for k, v in project.items() if len(v) >= MIN_PROJECT),
                             key=lambda kv: -kv[1]["rate"])[:6],
    }


def juggling(ds: Dataset) -> dict:
    """Switching project within 10 minutes, and hours with two or more sessions going at once.
    Correction rates compare prompts right after a switch with prompts that stayed put."""
    T = [p for p in ds.typed if p.project]
    switched, stayed = [], []
    for a, b in zip(T, T[1:]):
        if b.when - a.when <= SWITCH and b.text:
            (switched if a.project != b.project else stayed).append(is_correction(b))
    hours: dict[str, set] = defaultdict(set)
    for p in ds.typed:
        hours[p.when.strftime("%Y-%m-%d %H")].add(p.session or p.project)
    projects = Counter(_project_name(p.project) for p in T)
    return {
        "quick_switches": len(switched),
        "parallel_hour_share": share(sum(len(s) >= 2 for s in hours.values()), len(hours)),
        "correction_after_switch": rate(switched),
        "correction_when_staying": rate(stayed),
        "top_projects": sorted(projects.items(), key=lambda kv: -kv[1])[:6],
    }
