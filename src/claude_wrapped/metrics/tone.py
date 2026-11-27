"""Tone: share of prompts with please, thanks, praise or swearing, overall and per month."""
import re
from collections import defaultdict

from ..model import Dataset
from .common import share

PATTERNS = {
    "please": re.compile(r"\b(please|pls|plz)\b", re.I),
    "thanks": re.compile(r"\b(thanks|thank you|thx|ty)\b", re.I),
    "praise": re.compile(r"\b(perfect|nice|great|amazing|awesome|love it|beautiful|excellent|brilliant|well done|good job)\b", re.I),
    "swear": re.compile(r"\b(fuck\w*|shit\w*|bullshit|wtf|damn|crap)\b", re.I),
}


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.text]
    counts = {k: sum(bool(rx.search(p.text)) for p in T) for k, rx in PATTERNS.items()}
    by_month: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(["n", *PATTERNS], 0))
    for p in T:
        m = by_month[p.when.strftime("%Y-%m")]
        m["n"] += 1
        for k, rx in PATTERNS.items():
            m[k] += bool(rx.search(p.text))
    return {
        "counts": counts,
        "shares": {k: share(v, len(T)) for k, v in counts.items()},
        "by_month": dict(sorted(by_month.items())),
    }
