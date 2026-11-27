"""Small helpers for metric modules."""
from __future__ import annotations


def share(part: int, whole: int, digits: int = 3) -> float | None:
    return round(part / whole, digits) if whole else None


def rate(flags: list[bool]) -> dict:
    """A rate always travels with its sample size, so insight rules can hide small samples."""
    return {"n": len(flags), "rate": share(sum(flags), len(flags))}
