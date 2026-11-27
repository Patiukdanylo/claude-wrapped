"""claude-wrapped CLI: scan -> analyse -> render. Reads local files only, never uses the network."""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
import webbrowser
from datetime import datetime
from pathlib import Path

from . import __version__
from .metrics import analyse
from .readers import find_config_dirs, load, window


COMMANDS = ("scan", "analyse", "analyze", "render", "demo")


def _args(argv):
    ap = argparse.ArgumentParser(prog="claude-wrapped", description="A local report on how you work with Claude Code.")
    ap.add_argument("--version", action="version", version=f"claude-wrapped {__version__}")
    sub = ap.add_subparsers(dest="cmd")
    for name, help_ in (("scan", "find history and count what is there"),
                        ("analyse", "compute aggregates and write them as JSON"),
                        ("render", "build the HTML report and share card (default)"),
                        ("demo", "build a report for a synthetic demo user")):
        p = sub.add_parser(name, help=help_, aliases=["analyze"] if name == "analyse" else [])
        if name != "demo":
            p.add_argument("--dir", action="append", default=[], help="Claude config dir (repeatable); default: auto-detect")
            p.add_argument("--jobs", type=int, default=0, help="worker processes for transcripts (0 = auto, 1 = off)")
            period = p.add_mutually_exclusive_group()
            period.add_argument("--year", type=int, help="only this calendar year, e.g. 2026")
            period.add_argument("--since", type=datetime.fromisoformat, help="only from this date on (YYYY-MM-DD)")
        if name == "analyse":
            p.add_argument("-o", "--out", default="out/aggregates.json", help="where to write the JSON")
        if name in ("render", "demo"):
            p.add_argument("-o", "--out", default=f"out/{'demo-' if name == 'demo' else ''}wrapped.html", help="where to write the HTML")
            p.add_argument("--redact", action="store_true", help="leave out your top words, typos, project and command names")
            p.add_argument("--open", action="store_true", help="open the report in your browser")
        if name == "render":
            p.add_argument("--from", dest="src", help="render from an aggregates JSON instead of reading history")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or (argv[0] not in COMMANDS and argv[0] not in ("-h", "--help", "--version")):
        argv = ["render", *argv]  # `claude-wrapped --open` means `claude-wrapped render --open`
    return ap.parse_args(argv)


def _write_report(res: dict, a) -> int:
    from .render import redact, render_html
    from .share import share_card
    if a.redact:
        res = redact(res)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(res), encoding="utf-8")
    card = out.with_name(out.stem + "-share.svg")
    card.write_text(share_card(res), encoding="utf-8")
    print(f"report -> {out}\nshare card -> {card}")
    if a.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def main(argv: list[str] | None = None) -> int:
    a = _args(argv)
    if a.cmd == "demo":
        from .demo import make_demo
        with tempfile.TemporaryDirectory() as tmp:
            res = analyse(load([make_demo(Path(tmp))], jobs=1))
        res["meta"]["sources"] = ["demo (synthetic)"]
        return _write_report(res, a)
    if a.cmd == "render" and a.src:
        return _write_report(json.loads(Path(a.src).read_text(encoding="utf-8")), a)
    dirs = [Path(d).expanduser() for d in a.dir] or find_config_dirs()
    if not dirs:
        print("No Claude Code history found. Pass --dir PATH to your config dir.", file=sys.stderr)
        return 1
    t0 = time.perf_counter()
    ds = load(dirs, jobs=a.jobs)
    if a.year or a.since:
        start = datetime(a.year, 1, 1) if a.year else a.since
        ds = window(ds, start, datetime(a.year + 1, 1, 1) if a.year else None)
    took = time.perf_counter() - t0
    if a.cmd == "scan":
        for d in dirs:
            ps = [p for p in ds.typed if p.source == d.name]
            ss = [s for s in ds.sessions if s.source == d.name]
            print(f"{d}: {len(ps)} prompts, {len(ss)} sessions, {sum(len(s.replies) for s in ss)} replies")
        print(f"read in {took:.1f}s")
        return 0
    if not ds.typed:
        print("No typed prompts in that period." if a.year or a.since else "History found, but no typed prompts in it yet.",
              file=sys.stderr)
        return 1
    res = analyse(ds)
    if a.cmd == "render":
        return _write_report(res, a)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"{res['volume']['prompts']} prompts over {res['volume']['active_days']} days -> {out} ({took:.1f}s to read)")
    return 0
