"""Between turns, from transcripts: how big the context was when you replied, and how fast you read.

Context: the correction rate of your next prompt, split by context tokens at Claude's last reply.
Reading: words Claude wrote in a turn divided by the minutes until your next prompt (replies of 150+ words,
gaps up to 10 minutes). It is an upper bound on reading speed: people skim, and some prompts need no reading."""
from datetime import timedelta
from statistics import median

from ..model import Dataset
from .common import rate

BUCKETS = (("<40k", 0, 40_000), ("40-80k", 40_000, 80_000), ("80-150k", 80_000, 150_000), ("150k+", 150_000, 10**12))
MAX_GAP = timedelta(minutes=10)


def compute(ds: Dataset) -> dict:
    ctx: dict[str, list[bool]] = {name: [] for name, *_ in BUCKETS}
    wpm: list[float] = []
    for s in ds.sessions:
        rs, k = s.replies, 0
        prev = None
        for p in s.prompts:
            last = []
            while k < len(rs) and rs[k].when < p.when:
                last.append(rs[k])
                k += 1
            if prev is not None and last:
                tokens = last[-1].context_tokens
                if tokens:
                    ctx[next(n for n, lo, hi in BUCKETS if lo <= tokens < hi)].append(p.fix)
                words = sum(r.words for r in last)
                gap = p.when - last[-1].when
                if words >= 150 and timedelta(seconds=5) < gap <= MAX_GAP:
                    wpm.append(words / (gap.total_seconds() / 60))
            prev = p
    return {
        "by_context": {k: rate(v) for k, v in ctx.items() if v},
        "reading": {"n": len(wpm), "median_wpm": round(median(wpm)) if wpm else None},
    }
