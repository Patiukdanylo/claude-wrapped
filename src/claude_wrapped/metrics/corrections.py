"""The core metric: how often a prompt says 'that did not work', and what makes it likelier.

A correction is a typed prompt matching CORRECTION. Rates are split by time of day, depth in the
session, prompt length and by failed-fix chain (how many corrections came right before it).
"""
from collections import defaultdict

from ..model import Dataset, Prompt
from ..text import is_fix, tokens
from .common import rate

BANDS = (("night", 0, 5), ("morning", 6, 11), ("afternoon", 12, 17), ("evening", 18, 23))
DEPTHS = (("1-5", 1, 5), ("6-15", 6, 15), ("16-40", 16, 40), ("41+", 41, 10**9))
MIN_PROJECT = 120
LENGTHS = (("1-5", 1, 5), ("6-20", 6, 20), ("21-60", 21, 60), ("61+", 61, 10**9))


def is_correction(p: Prompt) -> bool:
    return is_fix(p.text)


def is_reprompt(a: Prompt, b: Prompt) -> bool:
    """b repeats a: 3+ words and at least 80% word overlap (Jaccard). Google counts these as a struggle signal."""
    ta, tb = set(tokens(a.text)), set(tokens(b.text))
    if len(ta) < 3 or len(tb) < 3:
        return False
    return len(ta & tb) / len(ta | tb) >= 0.8


def _label(table, v):
    return next(name for name, lo, hi in table if lo <= v <= hi)


def compute(ds: Dataset) -> dict:
    sessions: dict[str, list[Prompt]] = defaultdict(list)
    for p in ds.typed:
        if p.text:
            sessions[p.session or f"_{p.when.date()}"].append(p)
    flags, band, depth, length, chain = [], defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    repeats: list[bool] = []
    project: dict[str, list[bool]] = defaultdict(list)
    for ps in sessions.values():
        prev = 0
        ps = sorted(ps, key=lambda p: p.when)
        repeats.extend(is_reprompt(a, b) for a, b in zip(ps, ps[1:]))
        for i, p in enumerate(ps, start=1):
            c = is_correction(p)
            flags.append(c)
            if p.project:
                project[p.project.rstrip("/").rsplit("/", 1)[-1]].append(c)
            band[_label(BANDS, p.when.hour)].append(c)
            depth[_label(DEPTHS, i)].append(c)
            length[_label(LENGTHS, max(1, p.words))].append(c)
            chain[str(min(prev, 2)) + ("+" if prev >= 2 else "")].append(c)
            prev = prev + 1 if c else 0
    order = lambda table, d: {name: rate(d[name]) for name, *_ in table if name in d}
    return {
        "overall": rate(flags),
        "by_time": order(BANDS, band),
        "by_depth": order(DEPTHS, depth),
        "by_length": order(LENGTHS, length),
        "by_previous_corrections": {k: rate(chain[k]) for k in ("0", "1", "2+") if k in chain},
        "reprompts": rate(repeats),
        "by_project": sorted(([k, rate(v)] for k, v in project.items() if len(v) >= MIN_PROJECT),
                             key=lambda kv: -kv[1]["rate"])[:6],
    }
