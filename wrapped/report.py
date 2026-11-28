"""Draw: aggregates -> one self-contained HTML report, plus a share card SVG with numbers only."""
from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

TEMPLATE = Path(__file__).with_name("assets") / "report.html"

# Fields that hold your own words (single words, never whole prompts). --redact empties them.
WORDY = (("words", "top_words"), ("words", "one_word_prompts"), ("typos", "top"), ("juggling", "top_projects"),
         ("records", "top_commands"), ("corrections", "by_project"))


def redact(agg: dict) -> dict:
    agg = json.loads(json.dumps(agg))
    for fam, key in WORDY:
        if isinstance(agg.get(fam), dict) and key in agg[fam]:
            agg[fam][key] = []
    agg["meta"]["redacted"] = True
    return agg


def html(agg: dict) -> str:
    svg = share_card(agg).replace("</script", "<\\/script")
    return TEMPLATE.read_text(encoding="utf-8").replace("__SHARE__", svg).replace("__DATA__", _safe_json(agg))


def _safe_json(obj) -> str:
    """JSON that can sit inside a <script> tag: no '</' and no HTML comment openers."""
    return (json.dumps(obj, ensure_ascii=False, default=str)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


# ---- share card: 1080x1350, numbers and the hour fingerprint only ---------------------------------------

W, H = 1080, 1350
DISPLAY = "Avenir Next Condensed,Arial Narrow,Helvetica Neue,Arial,sans-serif"


def share_card(agg: dict) -> str:
    v, r, s = agg["volume"], agg["rhythm"], agg["streaks"]
    persona = (agg.get("persona") or {}).get("name") or "Just getting started"
    top = next((i for i in agg.get("insights", []) if i["layer"] == "coach"), None)
    peak = f"{r['peak_hour']:02d}:00" if r["peak_hour"] is not None else "–"
    stats = [(f"{v['prompts']:,}", "prompts"), (f"{v['active_days']:,}", "active days"),
             (f"{s['longest']}", "day streak"), (peak, "peak hour")]
    cells = "".join(
        f'<text x="{90 + (i % 2) * 470}" y="{1010 + (i // 2) * 150}" font-size="92" font-weight="800" fill="#f7f5ef" '
        f'font-family="{DISPLAY}">{escape(n)}</text>'
        f'<text x="{90 + (i % 2) * 470}" y="{1050 + (i // 2) * 150}" font-size="28" fill="#f7f5ef" opacity=".65" '
        f'font-family="Menlo,monospace">{escape(label)}</text>' for i, (n, label) in enumerate(stats))
    tip = (f'<text x="90" y="1290" font-size="30" fill="#c8f53c" font-family="Helvetica Neue,Arial,sans-serif">'
           f'{escape(top["title"])}: {escape(top["big"])}</text>') if top else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Claude Wrapped share card"><rect width="{W}" height="{H}" fill="#111113"/>'
            '<text x="90" y="130" font-size="30" letter-spacing="5" fill="#f7f5ef" opacity=".65" '
            'font-family="Menlo,monospace">CLAUDE WRAPPED</text>'
            f'<text x="90" y="215" font-size="86" font-weight="800" fill="#f7f5ef" font-family="{DISPLAY}">{escape(persona)}</text>'
            + _fingerprint(r["hours"], W / 2, 560, 70, 300) + cells + tip + "</svg>")


def _fingerprint(hours: list[int], cx: float, cy: float, r0: float, r1: float) -> str:
    """24 petals around a circle, one per hour, length = prompts in that hour."""
    m = max(hours) or 1
    pts, lines = [], []
    for h, n in enumerate(hours):
        a = h / 24 * 2 * math.pi - math.pi / 2
        r = r0 + (r1 - r0) * math.sqrt(n / m)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        pts.append(f"{x:.1f},{y:.1f}")
        lines.append(f'<line x1="{cx + math.cos(a) * r0:.1f}" y1="{cy + math.sin(a) * r0:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
                     'stroke="#c8f53c" stroke-width="10" stroke-linecap="round"/>')
    return (f'<path d="M{"L".join(pts)}Z" fill="#ff5ca8" opacity=".92"/>' + "".join(lines)
            + f'<circle cx="{cx}" cy="{cy}" r="{r0 * .55:.1f}" fill="#c8f53c"/>')
