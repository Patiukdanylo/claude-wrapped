"""analyse stage: run every metric family over a Dataset. Output holds aggregates only, no prompts."""
from __future__ import annotations

from .. import __version__
from ..model import Dataset
from . import (autonomy, context, corrections, curiosity, fluency, juggling, pronouns, records, rhythm, sessions, streaks, tone,
               tools, typos, volume, words)

FAMILIES = {m.__name__.rsplit(".", 1)[-1]: m.compute
            for m in (volume, rhythm, streaks, records, words, tone, typos, curiosity, pronouns, fluency, corrections,
                      juggling, sessions, autonomy, context, tools)}


def analyse(ds: Dataset) -> dict:
    out: dict = {"meta": {"version": __version__, "generated": ds.now.isoformat(timespec="seconds"),
                          "sources": ds.sources, "prompt_text_included": False}}
    for name, fn in FAMILIES.items():
        out[name] = fn(ds)
    from ..insights import MIN_PROMPTS, build, persona
    out["insights"] = build(out)
    out["persona"] = persona(out) if out["volume"]["prompts"] >= MIN_PROMPTS else None  # too little to type you
    return out
