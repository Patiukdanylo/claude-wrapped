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


BANDS = (("night", 0, 5), ("morning", 6, 11), ("afternoon", 12, 17), ("evening", 18, 23))


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.text]
    counts = {k: sum(bool(rx.search(p.text)) for p in T) for k, rx in PATTERNS.items()}
    by_month: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(["n", *PATTERNS], 0))
    for p in T:
        m = by_month[p.when.strftime("%Y-%m")]
        m["n"] += 1
        for k, rx in PATTERNS.items():
            m[k] += bool(rx.search(p.text))
    bands: dict[str, list[int]] = {b: [0, 0] for b, *_ in BANDS}
    for p in T:
        b = bands[next(n for n, lo, hi in BANDS if lo <= p.when.hour <= hi)]
        b[0] += bool(PATTERNS["swear"].search(p.text) or PATTERNS["praise"].search(p.text))
        b[1] += 1
    return {
        "counts": counts,
        "temperature_by_time": {k: share(h, n) for k, (h, n) in bands.items() if n >= 40},
        "shares": {k: share(v, len(T)) for k, v in counts.items()},
        "by_month": dict(sorted(by_month.items())),
    }
