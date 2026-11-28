"""Insight rules. Each insight needs a minimum sample, a baseline, a source and a caveat.
Below the threshold an insight is hidden, never guessed. Input is the aggregates dict only."""
from __future__ import annotations

SRC = {
    "laban": ("Laban et al., LLMs Get Lost in Multi-Turn Conversation (2026)", "https://arxiv.org/abs/2505.06120"),
    "chroma": ("Chroma, Context Rot", "https://trychroma.com/research/context-rot"),
    "chrono": ("Wharton, chronotype and performance", "https://knowledge.wharton.upenn.edu/article/whats-your-chronotype-how-brain-science-can-boost-performance/"),
    "huang": ("Huang et al., Professional developers don't vibe, they control (2025)", "https://arxiv.org/abs/2512.14012"),
    "yougov": ("YouGov 2025, politeness to AI", "https://today.yougov.com/topics/technology/survey-results/daily/2025/04/30/dcf71/2"),
    "semrush": ("Semrush, real ChatGPT conversations", "https://www.semrush.com/news/251916-user-strategies-and-insights-from-real-chatgpt-conversations/"),
    "skills": ("Anthropic, AI assistance and coding skill formation (2026)", "https://www.anthropic.com/research/AI-assistance-coding-skills"),
    "autonomy": ("Anthropic, Measuring AI agent autonomy in practice (2026)", "https://www.anthropic.com/research/measuring-agent-autonomy"),
    "google": ("Nam et al., Implicit sentiment in developer prompts (2025)", "https://arxiv.org/abs/2509.18361"),
    "gcode": ("Google, Prompting LLMs for code editing: struggles and remedies (2025)", "https://arxiv.org/abs/2504.20196"),
    "brysbaert": ("Brysbaert, How many words do we read per minute? (2019)", "https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower"),
    "yao": ("Yao, I audited 1,000 prompts", "https://dev.to/chrishohoho/i-audited-1000-prompts-i-sent-to-ai-coding-tools-heres-what-i-found-4bp9"),
    "aiwrapped": ("Fang et al., AI-Wrapped (MIT Media Lab, 2026)", "https://arxiv.org/abs/2602.18415"),
    "pennebaker": ("Pennebaker, The secret language code", "https://www.scientificamerican.com/article/the-secret-language-code/"),
}
MIN_RATE_N = 40     # per group, for any rate comparison
MIN_PROMPTS = 200   # for any whole-history share


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%" if 0 < x < 0.01 else f"{round(100 * x)}%"


def _ins(id_, layer, title, big, text, baseline, src, caveat, n):
    name, url = SRC[src]
    return {"id": id_, "layer": layer, "title": title, "big": big, "text": text, "baseline": baseline,
            "source": {"name": name, "url": url}, "caveat": caveat, "n": n}


def _ratio(a: dict | None, b: dict | None):
    if not a or not b or a["n"] < MIN_RATE_N or b["n"] < MIN_RATE_N or not b["rate"] or a["rate"] is None:
        return None
    return a["rate"] / b["rate"]


def build(agg: dict) -> list[dict]:
    out: list[dict] = []
    v, c, w, t = agg["volume"], agg["corrections"], agg["words"], agg["tone"]
    n = v["prompts"]

    chain = c["by_previous_corrections"]
    r = _ratio(chain.get("2+"), chain.get("0"))
    if r and r >= 1.3:
        out.append(_ins("chain", "coach", "Two strikes, then reset", f"{r:.1f}x",
                        f"After two failed fixes in a row, your next prompt is another correction {r:.1f}x as often "
                        f"({_pct(chain['2+']['rate'])} vs {_pct(chain['0']['rate'])}). Start a fresh session with a recap instead of a third patch.",
                        "Multi-turn conversations lose 39% on average; models lock onto early assumptions.", "laban",
                        "Harder bugs need more tries anyway, so part of this is the bug, not the loop.", chain["2+"]["n"]))

    bt = {k: x for k, x in c["by_time"].items() if x["n"] >= MIN_RATE_N}
    if len(bt) >= 2:
        worst = max(bt, key=lambda k: bt[k]["rate"])
        best = min(bt, key=lambda k: bt[k]["rate"])
        if bt[best]["rate"] and bt[worst]["rate"] / bt[best]["rate"] >= 1.25:
            out.append(_ins("time", "coach", f"Your {worst}s cost more", f"{bt[worst]['rate'] / bt[best]['rate']:.1f}x",
                            f"{_pct(bt[worst]['rate'])} of your {worst} prompts are corrections, against {_pct(bt[best]['rate'])} in the {best}. "
                            f"Save tricky fixes for the {best}.",
                            "Performance follows your own peak hours, not a universal one.", "chrono",
                            "Different hours bring different kinds of work.", bt[worst]["n"]))

    bd = c["by_depth"]
    r = _ratio(bd.get("41+") or bd.get("16-40"), bd.get("1-5"))
    if r and r >= 1.2:
        deep = "41+" if "41+" in bd and bd["41+"]["n"] >= MIN_RATE_N else "16-40"
        out.append(_ins("depth", "coach", "Long sessions drift", f"{r:.1f}x",
                        f"Deep into a session (prompt {deep}) your correction rate is {r:.1f}x the first five prompts. "
                        "Compact or restart when a session passes ~15 prompts.",
                        "Model quality drops as context grows, even on simple tasks.", "chroma",
                        "Long sessions are often the hard ones.", bd["1-5"]["n"]))

    bc = [(k, x) for k, x in agg.get("context", {}).get("by_context", {}).items() if x["n"] >= MIN_RATE_N]
    if len(bc) >= 2:
        (lo_k, lo), (hi_k, hi) = bc[0], bc[-1]
        r = _ratio(hi, lo)
        if r and r >= 1.2:
            out.append(_ins("context", "coach", "Heavy context, more fixes", f"{r:.1f}x",
                            f"When the context was {hi_k} tokens, your next prompt was a correction {r:.1f}x as often as at {lo_k} "
                            f"({_pct(hi['rate'])} vs {_pct(lo['rate'])}). Compact or start fresh before it gets that big.",
                            "Models get worse as input grows, even on simple tasks.", "chroma",
                            "Big contexts come with big, hard tasks.", hi["n"]))

    j = agg.get("juggling", {})
    r = _ratio(j.get("correction_after_switch"), j.get("correction_when_staying"))
    if r and r >= 1.2:
        out.append(_ins("juggle", "coach", "Switching has a price", f"+{round(100 * (r - 1))}%",
                        f"A prompt sent within 10 minutes of working on another project is a correction {r:.1f}x as often as one that stayed put.",
                        "Experienced developers keep agents on few tasks at a time.", "huang",
                        "You may switch away exactly when something is broken.", j["correction_after_switch"]["n"]))

    if n >= MIN_PROMPTS:
        polite = max(t["shares"]["please"] or 0, t["shares"]["thanks"] or 0)
        out.append(_ins("polite", "mirror", "Manners", _pct(polite),
                        f"{_pct(t['shares']['please'] or 0)} of your prompts say please, {_pct(t['shares']['thanks'] or 0)} say thanks.",
                        "43% of AI users say they regularly say please or thank you.", "yougov",
                        "The survey counts people, this counts prompts. Politeness barely changes output quality.", n))

        neg = c["overall"]["rate"] * n + t["counts"]["swear"]
        pos = t["counts"]["praise"] + t["counts"]["thanks"]
        if pos:
            out.append(_ins("mood", "mirror", "Mood ratio", f"{neg / pos:.1f} : 1",
                            f"For every happy prompt (praise or thanks) you send {neg / pos:.1f} unhappy ones (a correction or a swear).",
                            "Developers in Google's IDE agent ran about 7 negative turns per positive one.", "google",
                            "Word lists miss sarcasm and quiet satisfaction.", n))

        med = w["median_words"]
        out.append(_ins("length", "mirror", "Prompt length", f"{med:g} words",
                        f"Your median prompt is {med:g} words; {_pct(w['short_share'])} are three words or fewer.",
                        "Median ChatGPT message: 15 words. A self-audit found 50-70% of coding turns carried almost no information.",
                        "semrush", "Short is fine when the context is already there.", n))

    rp = c.get("reprompts")
    if rp and rp["n"] >= MIN_PROMPTS and rp["rate"] is not None:
        out.append(_ins("reprompt", "mirror", "Say it again", _pct(rp["rate"]),
                        f"{_pct(rp['rate'])} of your follow-ups repeat the prompt before almost word for word.",
                        "About 7% of in-IDE edit requests at Google were near-identical re-prompts, a sign of struggle.", "gcode",
                        "Some repeats are deliberate retries after a reset, which is the right move.", rp["n"]))

    rd = agg.get("context", {}).get("reading", {})
    if rd.get("n", 0) >= MIN_RATE_N and rd.get("median_wpm"):
        x = rd["median_wpm"] / 238
        out.append(_ins("reading", "mirror", "Do you read the replies?", f"{rd['median_wpm']:,} wpm",
                        f"Measured by the time until your next prompt, you get through Claude's longer replies at {rd['median_wpm']:,} words a minute, "
                        + (f"{x:.1f}x a careful reader: you skim." if x >= 1.5 else "close to a careful reader." if x >= 0.8
                           else "slower than a careful reader: you read, think, then answer."),
                        "Adults read non-fiction at about 238 words a minute.", "brysbaert",
                        "Skimming is often fine: not every reply needs a full read.", rd["n"]))

    cu = agg.get("curiosity", {})
    if cu.get("n", 0) >= MIN_PROMPTS:
        out.append(_ins("curious", "mirror", "Learning or delegating", _pct(cu["share"]),
                        f"{_pct(cu['share'])} of your prompts ask why, how or what something means.",
                        "People who asked conceptual follow-ups kept their skills; pure delegators scored 17% lower.", "skills",
                        "A regex catches the question words, not whether you read the answer.", cu["n"]))

    pr = agg.get("pronouns", {}).get("per_100_words", {})
    if n >= MIN_PROMPTS and pr.get("i") is not None and pr.get("we") is not None:
        lead = "I" if pr["i"] >= pr["we"] else "we"
        out.append(_ins("pronouns", "mirror", "I or we", f"{pr['i']:g} / {pr['we']:g}",
                        f"Per 100 words you say I {pr['i']:g} times and we {pr['we']:g} times. You talk to the agent as "
                        + ("a tool you direct." if lead == "I" else "a teammate."),
                        "Pronouns track focus and status: 'we' rises with shared work.", "pennebaker",
                        "English only; other languages are not counted.", n))

    a = agg.get("autonomy", {})
    if a.get("available") and a["turns"] >= MIN_PROMPTS:
        out.append(_ins("turn", "wrapped", "How long Claude works per prompt", f"{a['median_seconds']} s",
                        f"Median turn {a['median_seconds']} s, 90th percentile {round(a['p90_seconds'] / 60, 1)} min. "
                        f"Your longest run took {a['longest_turn']['minutes']:g} minutes and {a['longest_turn']['tool_calls']} tool calls.",
                        "Claude Code's median turn is about 45 s.", "autonomy", "Idle gaps over 5 minutes are cut out.", a["turns"]))
        ip = a["interrupts_per_turn"]
        if ip is not None:
            out.append(_ins("interrupt", "mirror", "Hand on the brake", _pct(ip) if ip >= 0.01 else f"{ip * 100:.1f}%",
                            f"You stop Claude mid-task in {ip * 100:.1f}% of turns; {_pct(a['auto_session_share'] or 0)} of your sessions auto-approve edits or more.",
                            "New users interrupt about 5% of turns, experienced ones about 9%, and auto-approve more.", "autonomy",
                            "Interrupts are a sign of oversight, not distrust.", a["turns"]))

    rh = agg["rhythm"]
    if n >= MIN_PROMPTS and rh["peak_hour"] is not None:
        out.append(_ins("peak", "wrapped", "Your peak hour", f"{rh['peak_hour']:02d}:00",
                        f"You prompt most at {rh['peak_hour']:02d}:00; {rh['after_midnight']} prompts were sent between midnight and 5.",
                        "AI-Wrapped users peak at 12-15h and 22-23h.", "aiwrapped", "That study was self-selected and small (82 users).", n))
    return out


PERSONAS = [
    ("The Night Shift", "Does the best (and worst) work after dark.", lambda g: (g["rhythm"]["after_midnight"] / max(1, g["volume"]["prompts"])) / 0.08),
    ("The Conductor", "Runs several sessions at once.", lambda g: (g.get("juggling", {}).get("parallel_hour_share") or 0) / 0.3),
    ("The Student", "Asks why, not just do.", lambda g: (g.get("curiosity", {}).get("share") or 0) / 0.18),
    ("The Marathoner", "Shows up every single day.", lambda g: g["streaks"]["longest"] / 30),
    ("The Sniper", "Few words, big runs.", lambda g: (g["words"]["short_share"] or 0) / 0.45),
    ("The Architect", "Writes long, careful briefs.", lambda g: (g["words"]["median_words"] or 0) / 30),
]


def persona(agg: dict) -> dict:
    scored = sorted(((f(agg), name, why) for name, why, f in PERSONAS), reverse=True)
    score, name, why = scored[0]
    return {"name": name, "why": why, "runner_up": scored[1][1]}


def judge(agg: dict) -> dict:
    """Add the tested insights and, with enough history, a persona."""
    agg["insights"] = build(agg)
    agg["persona"] = persona(agg) if agg["volume"]["prompts"] >= MIN_PROMPTS else None  # too little to type you
    return agg
