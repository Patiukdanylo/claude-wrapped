"""Typos without a dictionary: a rare word that becomes one of your own common words by swapping two
neighbouring letters (a transposition), plus a short list of classic misspellings. Only single words leave."""
from collections import Counter

from ..model import Dataset
from ..text import tokens
from .common import share

CLASSIC = {"teh": "the", "adn": "and", "taht": "that", "wiht": "with", "hte": "the", "thsi": "this", "waht": "what",
           "recieve": "receive", "seperate": "separate", "definately": "definitely", "occured": "occurred",
           "untill": "until", "wierd": "weird", "becuase": "because", "beacuse": "because", "fucntion": "function",
           "lenght": "length", "widht": "width", "heigth": "height", "pyhton": "python", "javscript": "javascript",
           "componet": "component", "retrun": "return", "improt": "import", "srever": "server", "acces": "access"}
COMMON_FROM = 15   # a word you used this often counts as "yours"
RARE_UPTO = 3      # a word seen this rarely may be a slip
BANDS = (("night", 0, 5), ("morning", 6, 11), ("afternoon", 12, 17), ("evening", 18, 23))


def _swaps(w: str):
    for i in range(len(w) - 1):
        if w[i] != w[i + 1]:
            yield w[:i] + w[i + 1] + w[i] + w[i + 2:]


def find_typos(counts: Counter) -> dict[str, str]:
    common = {w for w, c in counts.items() if c >= COMMON_FROM}
    out = {w: fix for w, fix in CLASSIC.items() if w in counts}
    for w, c in counts.items():
        if c <= RARE_UPTO and len(w) >= 4 and w not in common:
            fix = next((s for s in _swaps(w) if s in common), None)
            if fix:
                out[w] = fix
    return out


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.text]
    counts = Counter(w for p in T for w in tokens(p.text))
    typos = find_typos(counts)
    total_words = sum(counts.values())
    hits = Counter({w: counts[w] for w in typos})
    by_band = {name: [0, 0] for name, *_ in BANDS}
    for p in T:
        name = next(n for n, lo, hi in BANDS if lo <= p.when.hour <= hi)
        toks = tokens(p.text)
        by_band[name][0] += sum(t in typos for t in toks)
        by_band[name][1] += len(toks)
    swaps = sum(c for w, c in hits.items() if w not in CLASSIC)
    return {
        "typos": sum(hits.values()),
        "per_1000_words": round(1000 * sum(hits.values()) / total_words, 2) if total_words else None,
        "transposition_share": share(swaps, sum(hits.values())),
        "top": [[w, typos[w], c] for w, c in hits.most_common(8)],
        "per_1000_by_time": {k: (round(1000 * t / n, 2) if n >= 200 else None) for k, (t, n) in by_band.items()},
    }
