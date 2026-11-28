"""Language: how you write to the agent. Only single words leave this module, never whole prompts."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from statistics import median

from ..model import Dataset
from ..text import script_of, tokens
from .common import BANDS, band, share

STOP = frozenset("""the and it to can of is that for in this on so be we what me you with like make all its will more
just do should one but how my also have or if want not are as from need dont then now about no there give get an our
them when some by up at was which they has here other those im any would much right why tell use look work see lets
very new only well first each sure okay where after try into your than could did been because cause ok oke yes it's
i'm don't can't let's""".split())

TONE = {
    "please": re.compile(r"\b(please|pls|plz)\b", re.I),
    "thanks": re.compile(r"\b(thanks|thank you|thx|ty)\b", re.I),
    "praise": re.compile(r"\b(perfect|nice|great|amazing|awesome|love it|beautiful|excellent|brilliant|well done|good job)\b", re.I),
    "swear": re.compile(r"\b(fuck\w*|shit\w*|bullshit|wtf|damn|crap)\b", re.I),
}

# Typos without a dictionary: a rare word that turns into one of your own common words by swapping two
# neighbouring letters, plus a short list of classic misspellings.
CLASSIC_TYPOS = {"teh": "the", "adn": "and", "taht": "that", "wiht": "with", "hte": "the", "thsi": "this", "waht": "what",
                 "recieve": "receive", "seperate": "separate", "definately": "definitely", "occured": "occurred",
                 "untill": "until", "wierd": "weird", "becuase": "because", "beacuse": "because", "fucntion": "function",
                 "lenght": "length", "widht": "width", "heigth": "height", "pyhton": "python", "javscript": "javascript",
                 "componet": "component", "retrun": "return", "improt": "import", "srever": "server", "acces": "access"}
COMMON_FROM = 15  # a word you used this often counts as "yours"
RARE_UPTO = 3     # a word seen this rarely may be a slip

# Curiosity: asking to understand, not only to get it done (Anthropic's skill-formation study).
ASK = re.compile(r"\b(why|how does|how do|how is|what is|what does|what's the difference|explain|teach me|"
                 r"what are|understand|so (?:it|this|that) (?:is|means))\b", re.I)

# Pronouns (Pennebaker): I, we and you per 100 words.
LONE_I = re.compile(r"(?<![\w'])i(?![\w'])", re.I)  # tokens() skips one-letter words
PRONOUNS = {"i": {"i", "i'm", "i've", "i'll", "i'd", "im", "me", "my", "mine", "myself"},
            "we": {"we", "we're", "we've", "we'll", "let's", "lets", "us", "our", "ours"},
            "you": {"you", "you're", "you've", "you'll", "your", "yours", "u"}}
PRONOUN_OF = {w: g for g, ws in PRONOUNS.items() for w in ws}

# AI Fluency fingerprint: regex proxies for behaviours in Anthropic's AI Fluency Index (Feb 2026), as the share of
# sessions (4+ prompts) showing each at least once. Much rougher than the index's classifier: a shape, not a score.
FLUENCY_MIN_SESSION = 4
FLUENCY = {  # behaviour: (share in the index, proxy)
    "clarifies goal": (0.511, r"\b(i want|the goal|goal is|so that|in order to|because i|what i need)\b"),
    "gives examples": (0.411, r"\b(for example|e\.g\.|for instance|such as|like this|example)\b"),
    "specifies format": (0.300, r"\b(as a (table|list|json|markdown|csv)|format|bullet|in \d+ (words|lines|sentences))\b"),
    "sets interaction mode": (0.300, r"\b(step by step|ask me|don'?t (code|write|change)|just (explain|plan)|plan first|before (you )?(code|start))\b"),
    "sets tone or style": (0.227, r"\b(tone|style|casual|formal|concise|shorter|simpler|plain english)\b"),
    "flags missing context": (0.203, r"\b(for context|context:|note that|fyi|keep in mind|you don'?t know|i forgot to (say|mention))\b"),
    "defines audience": (0.176, r"\b(audience|for (a )?beginners?|for my (team|teacher|boss|users|clients?)|non.?technical)\b"),
    "questions reasoning": (0.158, r"\b(why did you|are you sure|how do you know|why not|why would|explain why)\b"),
    "consults on approach": (0.101, r"\b(best way to|should (i|we)|which approach|what do you (think|recommend|suggest)|options for)\b"),
    "checks facts": (0.087, r"\b(double.?check|verify|is that (true|correct|right)|source for|fact.?check)\b"),
}
FLUENCY_RX = {k: re.compile(p, re.I) for k, (_, p) in FLUENCY.items()}


def _texts(ds: Dataset):
    return [p for p in ds.typed if p.text]


def words(ds: Dataset) -> dict:
    T = _texts(ds)
    lengths = [p.words for p in T]
    one_word = Counter(p.text.lower().strip(".!?") for p in T if p.words == 1)
    top = Counter(w for p in T for w in tokens(p.text) if len(w) >= 3 and w not in STOP)
    scripts = Counter(sc for p in T if (sc := script_of(p.text)))
    return {
        "scripts": dict(scripts.most_common()),
        "non_latin_share": share(sum(scripts.values()), len(T)),
        "median_words": median(lengths) if lengths else None,
        "mean_words": round(sum(lengths) / len(lengths), 1) if lengths else None,
        "longest_words": max(lengths, default=0),
        "short_share": share(sum(n <= 3 for n in lengths), len(lengths)),
        "question_share": share(sum(p.text.rstrip().endswith("?") for p in T), len(T)),
        "top_words": top.most_common(30),
        "one_word_prompts": one_word.most_common(10),
    }


def tone(ds: Dataset) -> dict:
    """Share of prompts with please, thanks, praise or swearing; per month and by time of day."""
    T = _texts(ds)
    counts = {k: sum(bool(rx.search(p.text)) for p in T) for k, rx in TONE.items()}
    by_month: dict[str, dict[str, int]] = defaultdict(lambda: dict.fromkeys(["n", *TONE], 0))
    heat = {b: [0, 0] for b, *_ in BANDS}  # prompts with praise or swearing, all prompts
    for p in T:
        m = by_month[p.when.strftime("%Y-%m")]
        m["n"] += 1
        for k, rx in TONE.items():
            m[k] += bool(rx.search(p.text))
        h = heat[band(p.when.hour)]
        h[0] += bool(TONE["swear"].search(p.text) or TONE["praise"].search(p.text))
        h[1] += 1
    return {
        "counts": counts,
        "shares": {k: share(v, len(T)) for k, v in counts.items()},
        "temperature_by_time": {k: share(hot, n) for k, (hot, n) in heat.items() if n >= 40},
        "by_month": dict(sorted(by_month.items())),
    }


def find_typos(counts: Counter) -> dict[str, str]:
    common = {w for w, c in counts.items() if c >= COMMON_FROM}
    out = {w: fix for w, fix in CLASSIC_TYPOS.items() if w in counts}
    for w, c in counts.items():
        if c <= RARE_UPTO and len(w) >= 4 and w not in common:
            swaps = (w[:i] + w[i + 1] + w[i] + w[i + 2:] for i in range(len(w) - 1) if w[i] != w[i + 1])
            fix = next((s for s in swaps if s in common), None)
            if fix:
                out[w] = fix
    return out


def typos(ds: Dataset) -> dict:
    T = _texts(ds)
    counts = Counter(w for p in T for w in tokens(p.text))
    found = find_typos(counts)
    hits = Counter({w: counts[w] for w in found})
    by_band = {b: [0, 0] for b, *_ in BANDS}  # typos, words
    for p in T:
        toks = tokens(p.text)
        b = by_band[band(p.when.hour)]
        b[0] += sum(t in found for t in toks)
        b[1] += len(toks)
    total = sum(hits.values())
    all_words = sum(counts.values())
    return {
        "typos": total,
        "per_1000_words": round(1000 * total / all_words, 2) if all_words else None,
        "transposition_share": share(sum(c for w, c in hits.items() if w not in CLASSIC_TYPOS), total),
        "top": [[w, found[w], c] for w, c in hits.most_common(8)],
        "per_1000_by_time": {k: (round(1000 * t / n, 2) if n >= 200 else None) for k, (t, n) in by_band.items()},
    }


def curiosity(ds: Dataset) -> dict:
    T = _texts(ds)
    by_month: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    asks = 0
    for p in T:
        hit = bool(ASK.search(p.text))
        asks += hit
        m = by_month[p.when.strftime("%Y-%m")]
        m[0] += hit
        m[1] += 1
    return {
        "n": len(T),
        "share": share(asks, len(T)),
        "by_month": {k: {"n": n, "share": share(a, n)} for k, (a, n) in sorted(by_month.items())},
    }


def pronouns(ds: Dataset) -> dict:
    def per_100(c: Counter, n: int) -> dict:
        return {g: (round(100 * c[g] / n, 2) if n else None) for g in PRONOUNS}

    total, n_words = Counter(), 0
    months: dict[str, list] = defaultdict(lambda: [Counter(), 0])
    for p in ds.typed:
        m = months[p.when.strftime("%Y-%m")]
        for t in tokens(p.text) + ["i"] * len(LONE_I.findall(p.text)):
            g = PRONOUN_OF.get(t)
            if g:
                total[g] += 1
                m[0][g] += 1
        n_words += p.words
        m[1] += p.words
    return {"per_100_words": per_100(total, n_words),
            "by_month": {k: per_100(c, n) for k, (c, n) in sorted(months.items())}}


def fluency(ds: Dataset) -> dict:
    by_session: dict[str, list[str]] = defaultdict(list)
    for p in ds.typed:
        if p.session and p.text:
            by_session[p.session].append(p.text)
    S = [texts for texts in by_session.values() if len(texts) >= FLUENCY_MIN_SESSION]
    return {
        "sessions": len(S),
        "behaviours": {k: {"you": share(sum(any(FLUENCY_RX[k].search(t) for t in texts) for texts in S), len(S)),
                           "index": FLUENCY[k][0]} for k in FLUENCY},
    }
