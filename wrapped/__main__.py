"""python -m wrapped: read your history -> measure -> judge -> draw, then open the report.

Reads local files only and never uses the network."""
from __future__ import annotations

import argparse
import sys
import tempfile
import webbrowser
from datetime import datetime
from pathlib import Path

from . import __version__
from .history import find_config_dirs, load, window
from .insights import judge
from .metrics import measure
from .report import html, redact, share_card


def default_out() -> Path:
    downloads = Path.home() / "Downloads"
    return (downloads if downloads.is_dir() else Path.cwd()) / "claude-wrapped.html"


def parse(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="python -m wrapped", description="A local report on how you work with Claude Code.")
    ap.add_argument("--version", action="version", version=f"claude-wrapped {__version__}")
    period = ap.add_mutually_exclusive_group()
    period.add_argument("--year", type=int, help="only this calendar year, e.g. 2026")
    period.add_argument("--since", type=datetime.fromisoformat, help="only from this date on (YYYY-MM-DD)")
    ap.add_argument("--dir", action="append", default=[], help="Claude config dir (repeatable); default: auto-detect")
    ap.add_argument("--out", type=Path, default=None, help="where to write the HTML (default: ~/Downloads)")
    ap.add_argument("--redact", action="store_true", help="leave out your top words, typos, project and command names")
    ap.add_argument("--demo", action="store_true", help="build the report for a synthetic demo user instead")
    ap.add_argument("--no-open", action="store_true", help="do not open the report in a browser")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = parse(argv)
    with tempfile.TemporaryDirectory() as tmp:
        if a.demo:
            from .demo import make_demo
            dirs = [make_demo(Path(tmp))]
        else:
            dirs = [Path(d).expanduser() for d in a.dir] or find_config_dirs()
        if not dirs:
            print("No Claude Code history found. Pass --dir PATH to your Claude config dir.", file=sys.stderr)
            return 1
        ds = load(dirs)
    if a.year or a.since:
        start = datetime(a.year, 1, 1) if a.year else a.since
        ds = window(ds, start, datetime(a.year + 1, 1, 1) if a.year else None)
    if not ds.typed:
        print("No typed prompts in that period." if a.year or a.since else "History found, but no typed prompts yet.",
              file=sys.stderr)
        return 1

    agg = judge(measure(ds))
    if a.demo:
        agg["meta"]["sources"] = ["demo (synthetic)"]
        agg["meta"]["demo"] = True
    if a.redact:
        agg = redact(agg)

    out = (a.out or default_out()).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html(agg), encoding="utf-8")
    card = out.with_name(out.stem + "-share.svg")
    card.write_text(share_card(agg), encoding="utf-8")

    v, persona = agg["volume"], agg.get("persona") or {}
    print(f"report: {out}\nshare card: {card}")
    print(f"{v['prompts']:,} prompts over {v['active_days']} active days, {agg['streaks']['longest']}-day best streak"
          + (f", persona: {persona['name']}" if persona else ""))
    for i in agg["insights"]:
        if i["layer"] == "coach":
            print(f"tip: {i['title']} ({i['big']})")
    if not a.no_open:
        webbrowser.open(out.resolve().as_uri())
    return 0


if __name__ == "__main__":  # the guard keeps worker processes from re-running main
    sys.exit(main())
