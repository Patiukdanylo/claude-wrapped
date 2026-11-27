"""From transcripts: session size and length, interrupts, tool errors, permission modes."""
from collections import Counter
from statistics import median

from ..model import Dataset
from .common import share


def compute(ds: Dataset) -> dict:
    S = [s for s in ds.sessions if s.prompts]
    if not S:
        return {"available": False}
    sizes = [len(s.prompts) for s in S]
    longest = max(S, key=lambda s: len(s.prompts))
    stamps = [p.when for p in longest.prompts] + [r.when for r in longest.replies]
    prompts = sum(sizes)
    modes: Counter[str] = Counter()
    for s in ds.sessions:
        modes.update(s.modes)
    return {
        "available": True,
        "sessions": len(S),
        "median_prompts": median(sizes),
        "longest": {"prompts": len(longest.prompts), "hours": round((max(stamps) - min(stamps)).total_seconds() / 3600, 1)},
        "interrupts": sum(s.interrupts for s in ds.sessions),
        "interrupts_per_100_prompts": round(100 * sum(s.interrupts for s in ds.sessions) / prompts, 1),
        "tool_errors": sum(s.tool_errors for s in ds.sessions),
        "tool_error_share": share(sum(s.tool_errors for s in ds.sessions), sum(s.tool_results for s in ds.sessions)),
        "permission_modes": dict(modes),
    }
