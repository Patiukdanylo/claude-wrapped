"""Measure: turn a Dataset into aggregates. The output holds counts, rates and single words, never prompts."""
from __future__ import annotations

from .. import __version__
from ..model import Dataset
from . import activity, agent, corrections, language

# Report key -> function. Keys are the JSON contract with insights.py and report.html.
FAMILIES = {
    "volume": activity.volume, "rhythm": activity.rhythm, "streaks": activity.streaks,
    "records": activity.records, "sessions": activity.sessions,
    "words": language.words, "tone": language.tone, "typos": language.typos,
    "curiosity": language.curiosity, "pronouns": language.pronouns, "fluency": language.fluency,
    "corrections": corrections.corrections, "juggling": corrections.juggling,
    "tools": agent.tools, "autonomy": agent.autonomy, "context": agent.context,
}


def measure(ds: Dataset) -> dict:
    out: dict = {"meta": {"version": __version__, "generated": ds.now.isoformat(timespec="seconds"),
                          "sources": ds.sources, "prompt_text_included": False}}
    for name, fn in FAMILIES.items():
        out[name] = fn(ds)
    return out
