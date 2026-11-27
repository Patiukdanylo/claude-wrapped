"""How much: prompts, words, days, sessions, projects, attachments."""
from collections import Counter

from ..model import Dataset


def compute(ds: Dataset) -> dict:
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
