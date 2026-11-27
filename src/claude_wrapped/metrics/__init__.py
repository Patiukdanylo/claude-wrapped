"""analyse stage: run every metric family over a Dataset. Output holds aggregates only, no prompts."""
from __future__ import annotations

from .. import __version__
from ..model import Dataset
from . import corrections, rhythm, sessions, streaks, tone, tools, volume, words

FAMILIES = {m.__name__.rsplit(".", 1)[-1]: m.compute
            for m in (volume, rhythm, streaks, words, tone, corrections, sessions, tools)}


def analyse(ds: Dataset) -> dict:
    out: dict = {"meta": {"version": __version__, "generated": ds.now.isoformat(timespec="seconds"),
                          "sources": ds.sources, "prompt_text_included": False}}
    for name, fn in FAMILIES.items():
        out[name] = fn(ds)
    return out
