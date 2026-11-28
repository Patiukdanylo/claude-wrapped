"""Activity: how much, when, how steadily, and personal bests."""
from __future__ import annotations

from collections import Counter
from datetime import timedelta
from statistics import median

from ..model import Dataset
from .common import share

BURST = timedelta(minutes=10)


def volume(ds: Dataset) -> dict:
    T = ds.typed
    days = sorted({p.when.date() for p in T})
    return {
        "prompts": len(T),
        "commands": sum(p.kind == "command" for p in ds.prompts),
        "shell": sum(p.kind == "shell" for p in ds.prompts),
        "words": sum(p.words for p in T),
        "active_days": len(days),
        "span_days": (days[-1] - days[0]).days + 1 if days else 0,
        "first_day": days[0].isoformat() if days else None,
        "per_active_day": round(len(T) / len(days), 1) if days else None,
        "sessions": len({p.session for p in T if p.session}),
        "projects": len({p.project for p in T if p.project}),
        "images": sum(p.images for p in T),
        "pasted_lines": sum(p.pasted_lines for p in T),
        "by_source": dict(Counter(p.source for p in T)),
    }


def rhythm(ds: Dataset) -> dict:
    """Hours, weekdays (Monday first), months and days."""
    T = ds.typed
    hours, weekdays = [0] * 24, [0] * 7
    months: Counter[str] = Counter()
    days: Counter[str] = Counter()
    for p in T:
        hours[p.when.hour] += 1
        weekdays[p.when.weekday()] += 1
        months[p.when.strftime("%Y-%m")] += 1
        days[p.when.date().isoformat()] += 1
    busiest = max(days.items(), key=lambda kv: (kv[1], kv[0])) if days else None
    return {
        "hours": hours,
        "weekdays": weekdays,
        "months": dict(sorted(months.items())),
        "days": dict(sorted(days.items())),
        "peak_hour": hours.index(max(hours)) if T else None,
        "peak_month": months.most_common(1)[0][0] if months else None,
        "busiest_day": {"date": busiest[0], "prompts": busiest[1]} if busiest else None,
        "after_midnight": sum(hours[0:5]),
        "weekend_share": share(weekdays[5] + weekdays[6], len(T)),
    }


def streaks(ds: Dataset) -> dict:
    """Consecutive days with any use. 'Current' counts if the last active day is today or yesterday."""
    days = sorted({p.when.date() for p in ds.prompts})
    if not days:
        return {"longest": 0, "longest_from": None, "longest_to": None, "current": 0}
    best, best_span, run, start = 1, (days[0], days[0]), 1, days[0]
    for a, b in zip(days, days[1:]):
        run, start = (run + 1, start) if b - a == timedelta(days=1) else (1, b)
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


def records(ds: Dataset) -> dict:
    """Fastest burst (prompts in 10 minutes), longest prompt, first prompt, favourite slash command."""
    T = ds.typed
    best, at, j = 0, None, 0
    for i, p in enumerate(T):
        while p.when - T[j].when > BURST:
            j += 1
        if i - j + 1 > best:
            best, at = i - j + 1, T[j].when
    cmds = Counter(p.text.split()[0] for p in ds.prompts if p.kind == "command" and p.text)
    longest = max(T, key=lambda p: p.words, default=None)
    return {
        "burst_10min": {"prompts": best, "at": at.isoformat(timespec="minutes") if at else None},
        "longest_prompt": {"words": longest.words, "at": longest.when.date().isoformat()} if longest else None,
        "first_prompt": T[0].when.isoformat(timespec="minutes") if T else None,
        "top_commands": cmds.most_common(5),
    }


def sessions(ds: Dataset) -> dict:
    """From transcripts: session size and length, interrupts, tool errors, permission modes."""
    S = [s for s in ds.sessions if s.prompts]
    if not S:
        return {"available": False}
    sizes = [len(s.prompts) for s in S]
    longest = max(S, key=lambda s: len(s.prompts))
    stamps = [p.when for p in longest.prompts] + [r.when for r in longest.replies]
    interrupts = sum(s.interrupts for s in ds.sessions)
    errors = sum(s.tool_errors for s in ds.sessions)
    modes: Counter[str] = Counter()
    for s in ds.sessions:
        modes.update(s.modes)
    return {
        "available": True,
        "sessions": len(S),
        "median_prompts": median(sizes),
        "longest": {"prompts": len(longest.prompts),
                    "hours": round((max(stamps) - min(stamps)).total_seconds() / 3600, 1)},
        "interrupts": interrupts,
        "interrupts_per_100_prompts": round(100 * interrupts / sum(sizes), 1),
        "tool_errors": errors,
        "tool_error_share": share(errors, sum(s.tool_results for s in ds.sessions)),
        "permission_modes": dict(modes),
    }
