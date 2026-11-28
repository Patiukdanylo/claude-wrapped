"""Claude's side, from transcripts: tool calls, how long it works per prompt, and context size.

A turn runs from a typed prompt to the last reply before the next prompt. Gaps over 5 minutes inside a
turn are dropped (the agent was waiting on a permission or the person stepped away)."""
from __future__ import annotations

from collections import Counter
from datetime import timedelta
from statistics import median

from ..model import Dataset
from .common import rate, share

IDLE = timedelta(minutes=5)
CONTEXT_BUCKETS = (("<40k", 0, 40_000), ("40-80k", 40_000, 80_000), ("80-150k", 80_000, 150_000),
                   ("150k+", 150_000, 10**12))
READ_GAP = timedelta(minutes=10)
AUTO_MODES = ("bypassPermissions", "auto", "acceptEdits")


def tools(ds: Dataset) -> dict:
    R = [r for s in ds.sessions for r in s.replies]
    if not R:
        return {"available": False}
    calls = Counter(t for r in R for t in r.tools)
    typed_words = sum(p.words for p in ds.typed)
    words_back = sum(r.words for r in R)
    return {
        "available": True,
        "replies": len(R),
        "tool_calls": sum(calls.values()),
        "top_tools": calls.most_common(12),
        "subagents": calls["Task"] + calls["Agent"],
        "skills": calls["Skill"],
        "models": dict(Counter(r.model for r in R if r.model).most_common()),
        "words_back": words_back,
        "words_back_per_word_typed": round(words_back / typed_words, 1) if typed_words else None,
        "output_tokens": sum(r.output_tokens for r in R),
        "you_are_right": sum(r.agrees for r in R),
    }


def turns(ds: Dataset):
    """Yield (prompt, active seconds, tool calls) for every typed prompt in the transcripts."""
    for s in ds.sessions:
        ps, rs, k = s.prompts, s.replies, 0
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
                if r.when - last <= IDLE:
                    active += (r.when - last).total_seconds()
                last = r.when
            yield p, active, sum(len(r.tools) for r in mine)


def _quantile(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def autonomy(ds: Dataset) -> dict:
    T = list(turns(ds))
    if not T:
        return {"available": False}
    secs = [t for _, t, _ in T]
    longest = max(T, key=lambda t: t[1])
    lev = max(T, key=lambda t: t[1] / max(1, t[0].words))
    sessions = [s for s in ds.sessions if s.prompts]
    return {
        "available": True,
        "turns": len(T),
        "median_seconds": round(median(secs)),
        "p90_seconds": round(_quantile(secs, 0.9)),
        "p999_seconds": round(_quantile(secs, 0.999)),
        "tool_calls_per_turn": round(sum(c for *_, c in T) / len(T), 1),
        "agent_hours": round(sum(secs) / 3600, 1),
        "longest_turn": {"minutes": round(longest[1] / 60, 1), "tool_calls": longest[2],
                         "prompt_words": longest[0].words, "at": longest[0].when.isoformat(timespec="minutes")},
        "leverage": {"prompt_words": lev[0].words, "minutes": round(lev[1] / 60, 1), "tool_calls": lev[2]},
        "interrupts_per_turn": share(sum(s.interrupts for s in ds.sessions), len(T)),
        "auto_session_share": share(sum(any(m in s.modes for m in AUTO_MODES) for s in sessions), len(sessions)),
    }


def context(ds: Dataset) -> dict:
    """Correction rate of your next prompt by context size at Claude's last reply, and reading speed:
    words Claude wrote divided by minutes until your next prompt (an upper bound: people skim)."""
    by_size: dict[str, list[bool]] = {name: [] for name, *_ in CONTEXT_BUCKETS}
    wpm: list[float] = []
    for s in ds.sessions:
        rs, k = s.replies, 0
        for i, p in enumerate(s.prompts):
            last = []
            while k < len(rs) and rs[k].when < p.when:
                last.append(rs[k])
                k += 1
            if i == 0 or not last:
                continue
            if last[-1].context_tokens:
                tok = last[-1].context_tokens
                by_size[next(n for n, lo, hi in CONTEXT_BUCKETS if lo <= tok < hi)].append(p.fix)
            words, gap = sum(r.words for r in last), p.when - last[-1].when
            if words >= 150 and timedelta(seconds=5) < gap <= READ_GAP:
                wpm.append(words / (gap.total_seconds() / 60))
    return {
        "by_context": {k: rate(v) for k, v in by_size.items() if v},
        "reading": {"n": len(wpm), "median_wpm": round(median(wpm)) if wpm else None},
    }
