"""Helpers shared by the metric modules."""
from __future__ import annotations

BANDS = (("night", 0, 5), ("morning", 6, 11), ("afternoon", 12, 17), ("evening", 18, 23))


def band(hour: int) -> str:
    """Time-of-day band for an hour (0-23)."""
    return next(name for name, lo, hi in BANDS if lo <= hour <= hi)


def share(part: int, whole: int, digits: int = 3) -> float | None:
    return round(part / whole, digits) if whole else None


def rate(flags: list[bool]) -> dict:
    """A rate always travels with its sample size, so insight rules can hide small samples."""
    return {"n": len(flags), "rate": share(sum(flags), len(flags))}
