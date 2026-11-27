"""render stage: aggregates JSON -> one self-contained HTML report (plus the share card SVG)."""
from __future__ import annotations

import json
from importlib.resources import files

from .share import share_card

# Fields that hold your own words (single words, never whole prompts). --redact drops them.
WORDY = (("words", "top_words"), ("words", "one_word_prompts"), ("typos", "top"), ("juggling", "top_projects"),
         ("records", "top_commands"), ("corrections", "by_project"))


def redact(agg: dict) -> dict:
    agg = json.loads(json.dumps(agg))
    for fam, key in WORDY:
        if isinstance(agg.get(fam), dict) and key in agg[fam]:
            agg[fam][key] = []
    agg["meta"]["redacted"] = True
    return agg


def _safe_json(obj) -> str:
    """JSON that can sit inside a <script> tag: no '</' and no HTML comment openers."""
    return (json.dumps(obj, ensure_ascii=False, default=str)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def render_html(agg: dict) -> str:
    tpl = files("claude_wrapped").joinpath("templates/report.html").read_text(encoding="utf-8")
    svg = share_card(agg).replace("</script", "<\\/script")
    return tpl.replace("__SHARE__", svg).replace("__DATA__", _safe_json(agg))
