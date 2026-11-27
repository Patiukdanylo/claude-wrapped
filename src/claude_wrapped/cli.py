"""claude-wrapped CLI: scan -> analyse -> render. Reads local files only, never uses the network."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .metrics import analyse
from .readers import find_config_dirs, load


def _args(argv):
    ap = argparse.ArgumentParser(prog="claude-wrapped", description="A local report on how you work with Claude Code.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, help_ in (("scan", "find history and count what is there"),
                        ("analyse", "compute aggregates and write them as JSON"),
                        ("render", "build the HTML report (not built yet)")):
        p = sub.add_parser(name, help=help_, aliases=["analyze"] if name == "analyse" else [])
        p.add_argument("--dir", action="append", default=[], help="Claude config dir (repeatable); default: auto-detect")
        p.add_argument("--jobs", type=int, default=0, help="worker processes for transcripts (0 = auto, 1 = off)")
        if name == "analyse":
            p.add_argument("-o", "--out", default="out/aggregates.json", help="where to write the JSON")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    a = _args(argv)
    if a.cmd == "render":
        print("render is not built yet. Run `claude-wrapped analyse` for the aggregates JSON.", file=sys.stderr)
        return 2
    dirs = [Path(d).expanduser() for d in a.dir] or find_config_dirs()
    if not dirs:
        print("No Claude Code history found. Pass --dir PATH to your config dir.", file=sys.stderr)
        return 1
    t0 = time.perf_counter()
    ds = load(dirs, jobs=a.jobs)
    took = time.perf_counter() - t0
    if a.cmd == "scan":
        for d in dirs:
            ps = [p for p in ds.typed if p.source == d.name]
            ss = [s for s in ds.sessions if s.source == d.name]
            print(f"{d}: {len(ps)} prompts, {len(ss)} sessions, {sum(len(s.replies) for s in ss)} replies")
        print(f"read in {took:.1f}s")
        return 0
    res = analyse(ds)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"{res['volume']['prompts']} prompts over {res['volume']['active_days']} days -> {out} ({took:.1f}s to read)")
    return 0
