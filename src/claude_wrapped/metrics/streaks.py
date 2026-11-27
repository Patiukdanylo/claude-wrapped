"""Streaks of consecutive days with any use (typed prompt, slash command or shell line).
'Current' counts if the last active day is today or yesterday."""
from datetime import timedelta

from ..model import Dataset


def compute(ds: Dataset) -> dict:
    days = sorted({p.when.date() for p in ds.prompts})
    if not days:
        return {"longest": 0, "longest_from": None, "longest_to": None, "current": 0}
    best, start, best_span = 1, days[0], (days[0], days[0])
    run = 1
    for a, b in zip(days, days[1:]):
        if b - a == timedelta(days=1):
            run += 1
        else:
            run, start = 1, b
        if run > best:
            best, best_span = run, (start, b)
    current = 0
    if (ds.now.date() - days[-1]).days <= 1:
        current = 1
        for a, b in zip(reversed(days[:-1]), reversed(days[1:])):
            if b - a != timedelta(days=1):
                break
            current += 1
    return {"longest": best, "longest_from": best_span[0].isoformat(), "longest_to": best_span[1].isoformat(),
            "current": current}
