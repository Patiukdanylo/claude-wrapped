"""AI Fluency fingerprint: regex proxies for behaviours in Anthropic's AI Fluency Index (Feb 2026), as the share
of your sessions (4+ typed prompts) that show each one at least once. The index used a classifier on Claude.ai
chats; these proxies are much rougher and coding sessions differ, so read it as a shape, not a score.
'Iterates' is left out: almost every multi-prompt coding session iterates."""
import re
from collections import defaultdict

from ..model import Dataset
from .common import share

MIN_SESSION = 4
BEHAVIOURS = {  # name: (index share, proxy)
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
RX = {k: re.compile(p, re.I) for k, (_, p) in BEHAVIOURS.items()}


def compute(ds: Dataset) -> dict:
    sessions: dict[str, list[str]] = defaultdict(list)
    for p in ds.typed:
        if p.session and p.text:
            sessions[p.session].append(p.text)
    S = [ts for ts in sessions.values() if len(ts) >= MIN_SESSION]
    return {
        "sessions": len(S),
        "behaviours": {k: {"you": share(sum(any(RX[k].search(t) for t in ts) for ts in S), len(S)), "index": BEHAVIOURS[k][0]}
                       for k in BEHAVIOURS},
    }
