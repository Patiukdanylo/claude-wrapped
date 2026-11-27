"""Pronouns (Pennebaker): how often you say I, we and you to the agent, per 100 words and per month."""
from collections import Counter, defaultdict

from ..model import Dataset
import re

from ..text import tokens

LONE_I = re.compile(r"(?<![\w'])i(?![\w'])", re.I)  # tokens() skips one-letter words

GROUPS = {"i": {"i", "i'm", "i've", "i'll", "i'd", "im", "me", "my", "mine", "myself"},
          "we": {"we", "we're", "we've", "we'll", "let's", "lets", "us", "our", "ours"},
          "you": {"you", "you're", "you've", "you'll", "your", "yours", "u"}}
WHICH = {w: g for g, ws in GROUPS.items() for w in ws}


def _rates(c: Counter, n: int) -> dict:
    return {g: (round(100 * c[g] / n, 2) if n else None) for g in GROUPS}


def compute(ds: Dataset) -> dict:
    total, words = Counter(), 0
    months: dict[str, list] = defaultdict(lambda: [Counter(), 0])
    for p in ds.typed:
        toks = tokens(p.text) + ["i"] * len(LONE_I.findall(p.text))
        m = months[p.when.strftime("%Y-%m")]
        for t in toks:
            g = WHICH.get(t)
            if g:
                total[g] += 1
                m[0][g] += 1
        words += p.words
        m[1] += p.words
    return {"per_100_words": _rates(total, words),
            "by_month": {k: _rates(c, n) for k, (c, n) in sorted(months.items())}}
