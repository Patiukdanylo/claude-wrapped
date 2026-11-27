"""Records: fastest burst (prompts in 10 minutes), longest prompt, first prompt, favourite slash command."""
from collections import Counter
from datetime import timedelta

from ..model import Dataset

BURST = timedelta(minutes=10)


def compute(ds: Dataset) -> dict:
    T = ds.typed
    best, at, j = 0, None, 0
    for i, p in enumerate(T):
        while p.when - T[j].when > BURST:
            j += 1
        if i - j + 1 > best:
            best, at = i - j + 1, T[j].when
    cmds = Counter(p.text.split()[0] for p in ds.prompts if p.kind == "command" and p.text)
    longest = max(T, key=lambda p: p.words, default=None)
    return {
        "burst_10min": {"prompts": best, "at": at.isoformat(timespec="minutes") if at else None},
        "longest_prompt": {"words": longest.words, "at": longest.when.date().isoformat()} if longest else None,
        "first_prompt": T[0].when.isoformat(timespec="minutes") if T else None,
        "top_commands": cmds.most_common(5),
    }
