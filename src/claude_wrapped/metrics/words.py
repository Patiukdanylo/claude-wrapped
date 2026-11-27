"""How long and with which words. Only single words leave this module, never whole prompts."""
from collections import Counter
from statistics import median

from ..model import Dataset
from ..text import script_of, tokens
from .common import share

STOP = frozenset("""the and it to can of is that for in this on so be we what me you with like make all its will more
just do should one but how my also have or if want not are as from need dont then now about no there give get an our
them when some by up at was which they has here other those im any would much right why tell use look work see lets
very new only well first each sure okay where after try into your than could did been because cause ok oke yes it's
i'm don't can't let's""".split())


def compute(ds: Dataset) -> dict:
    T = [p for p in ds.typed if p.text]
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
