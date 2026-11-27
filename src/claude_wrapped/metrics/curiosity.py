"""Curiosity: prompts that ask to understand (why, how does, explain) versus prompts that only delegate.
Anthropic's skill-formation study found conceptual follow-ups protect learning."""
import re
from collections import defaultdict

from ..model import Dataset
from .common import share

ASK = re.compile(r"\b(why|how does|how do|how is|what is|what does|what's the difference|explain|teach me|"
                 r"what are|understand|so (?:it|this|that) (?:is|means))\b", re.I)


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.text]
    hits = [bool(ASK.search(p.text)) for p in T]
    by_month: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for p, h in zip(T, hits):
        m = by_month[p.when.strftime("%Y-%m")]
        m[0] += h
        m[1] += 1
    return {
        "n": len(T),
        "share": share(sum(hits), len(T)),
        "by_month": {k: {"n": n, "share": share(a, n)} for k, (a, n) in sorted(by_month.items())},
    }
