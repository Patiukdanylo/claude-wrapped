"""Claude's side: tool calls, models, words and tokens written back, subagents and skills."""
from collections import Counter

from ..model import Dataset


def compute(ds: Dataset) -> dict:
    R = [r for s in ds.sessions for r in s.replies]
    if not R:
        return {"available": False}
    tools = Counter(t for r in R for t in r.tools)
    typed_words = sum(p.words for p in ds.typed)
    words_back = sum(r.words for r in R)
    return {
        "available": True,
        "replies": len(R),
        "tool_calls": sum(tools.values()),
        "top_tools": tools.most_common(12),
        "subagents": tools["Task"] + tools["Agent"],
        "skills": tools["Skill"],
        "models": dict(Counter(r.model for r in R if r.model).most_common()),
        "words_back": words_back,
        "words_back_per_word_typed": round(words_back / typed_words, 1) if typed_words else None,
        "output_tokens": sum(r.output_tokens for r in R),
        "you_are_right": sum(r.agrees for r in R),
    }
