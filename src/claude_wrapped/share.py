"""Share card: a 1080x1350 SVG with numbers and the hour fingerprint only. Never any prompt text or words."""
from __future__ import annotations

import math
from html import escape

W, H = 1080, 1350


def _fingerprint(hours: list[int], cx: float, cy: float, r0: float, r1: float) -> str:
    m = max(hours) or 1
    pts, lines = [], []
    for h, v in enumerate(hours):
        a = h / 24 * 2 * math.pi - math.pi / 2
        r = r0 + (r1 - r0) * math.sqrt(v / m)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        pts.append(f"{x:.1f},{y:.1f}")
        lines.append(f'<line x1="{cx + math.cos(a) * r0:.1f}" y1="{cy + math.sin(a) * r0:.1f}" x2="{x:.1f}" y2="{y:.1f}" '
                     'stroke="#c8f53c" stroke-width="10" stroke-linecap="round"/>')
    return (f'<path d="M{"L".join(pts)}Z" fill="#ff5ca8" opacity=".92"/>' + "".join(lines)
            + f'<circle cx="{cx}" cy="{cy}" r="{r0 * .55:.1f}" fill="#c8f53c"/>')


def share_card(agg: dict) -> str:
    v, r, s = agg["volume"], agg["rhythm"], agg["streaks"]
    persona = (agg.get("persona") or {}).get("name") or "Just getting started"
    top = next((i for i in agg.get("insights", []) if i["layer"] == "coach"), None)
    stats = [(f"{v['prompts']:,}", "prompts"), (f"{v['active_days']:,}", "active days"),
             (f"{s['longest']}", "day streak"), (f"{r['peak_hour']:02d}:00" if r["peak_hour"] is not None else "–", "peak hour")]
    cells = "".join(
        f'<text x="{90 + (i % 2) * 470}" y="{1010 + (i // 2) * 150}" font-size="92" font-weight="800" fill="#f7f5ef" '
        f'font-family="Avenir Next Condensed,Arial Narrow,Helvetica Neue,Arial,sans-serif">{escape(n)}</text>'
        f'<text x="{90 + (i % 2) * 470}" y="{1050 + (i // 2) * 150}" font-size="28" fill="#f7f5ef" opacity=".65" '
        f'font-family="Menlo,monospace">{escape(lbl)}</text>' for i, (n, lbl) in enumerate(stats))
    tip = (f'<text x="90" y="1290" font-size="30" fill="#c8f53c" font-family="Helvetica Neue,Arial,sans-serif">'
           f'{escape(top["title"])}: {escape(top["big"])}</text>') if top else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Claude Wrapped share card">'
            f'<rect width="{W}" height="{H}" fill="#111113"/>'
            '<text x="90" y="130" font-size="30" letter-spacing="5" fill="#f7f5ef" opacity=".65" font-family="Menlo,monospace">CLAUDE WRAPPED</text>'
            f'<text x="90" y="215" font-size="86" font-weight="800" fill="#f7f5ef" font-family="Avenir Next Condensed,Arial Narrow,Helvetica Neue,Arial,sans-serif">{escape(persona)}</text>'
            + _fingerprint(r["hours"], W / 2, 560, 70, 300) + cells + tip + "</svg>")
