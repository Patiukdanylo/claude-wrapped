"""Agent autonomy from transcripts: how long Claude works per typed prompt, tool calls per turn,
interrupt rate per turn, and the leverage record (shortest prompt, longest run).

A turn runs from a typed prompt to the last reply before the next prompt. Gaps over 5 minutes inside a
turn are dropped (the agent was waiting on a permission or the person stepped away)."""
from datetime import timedelta
from statistics import median

from ..model import Dataset
from .common import share

IDLE = timedelta(minutes=5)


def _pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def turns(ds: Dataset):
    for s in ds.sessions:
        ps, rs = s.prompts, s.replies
        k = 0
        for i, p in enumerate(ps):
            end = ps[i + 1].when if i + 1 < len(ps) else None
            while k < len(rs) and rs[k].when < p.when:
                k += 1
            mine = []
            while k < len(rs) and (end is None or rs[k].when < end):
                mine.append(rs[k])
                k += 1
            last, active = p.when, 0.0
            for r in mine:
                gap = r.when - last
                if gap <= IDLE:
                    active += gap.total_seconds()
                last = r.when
            yield p, active, sum(len(r.tools) for r in mine)


def compute(ds: Dataset) -> dict:
    T = list(turns(ds))
    if not T:
        return {"available": False}
    secs = [t for _, t, _ in T]
    calls = [c for *_, c in T]
    longest = max(T, key=lambda t: t[1])
    lev = max((t for t in T if t[0].words), key=lambda t: t[1] / max(1, t[0].words))
    sessions = [s for s in ds.sessions if s.prompts]
    auto = sum(any(m in s.modes for m in ("bypassPermissions", "auto", "acceptEdits")) for s in sessions)
    return {
        "available": True,
        "turns": len(T),
        "median_seconds": round(median(secs)),
        "p90_seconds": round(_pct(secs, 0.9)),
        "p999_seconds": round(_pct(secs, 0.999)),
        "tool_calls_per_turn": round(sum(calls) / len(T), 1),
        "agent_hours": round(sum(secs) / 3600, 1),
        "longest_turn": {"minutes": round(longest[1] / 60, 1), "tool_calls": longest[2],
                         "prompt_words": longest[0].words, "at": longest[0].when.isoformat(timespec="minutes")},
        "leverage": {"prompt_words": lev[0].words, "minutes": round(lev[1] / 60, 1), "tool_calls": lev[2]},
        "interrupts_per_turn": share(sum(s.interrupts for s in ds.sessions), len(T)),
        "auto_session_share": share(auto, len(sessions)),
    }
