"""Read session transcripts (projects/<folder>/<session>.jsonl).

Fast path: lines of types we never use are skipped before JSON parsing, and big histories are read in
parallel. Assistant messages are streamed as several lines with one message id, so they are merged;
resumed sessions copy earlier messages, so replies and prompts are de-duplicated by id across files.
"""
from __future__ import annotations

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from datetime import datetime
from pathlib import Path

from ..model import Reply, Session, TurnPrompt
from ..text import AGREE, clean, is_fix, is_typed

SKIP = tuple(f'"type":"{t}' for t in ("file-history-snapshot", "attachment", "summary", "queue-operation",
                                       "last-prompt", "ai-title", "api-request", "tools-used", "data-flow"))
MAX_LINE = 5_000_000
PARALLEL_FROM = 32
CONTEXT_KEYS = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def _int(v) -> int:
    return v if isinstance(v, int) else 0


def parse_ts(s) -> datetime | None:
    if not isinstance(s, str):
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except ValueError:
        return None


def read_session(path: Path, source: str) -> Session | None:
    replies: dict[str, Reply] = {}
    s = Session(id="", source=source, project="")
    modes: Counter[str] = Counter()
    try:
        fh = path.open(encoding="utf-8", errors="replace")
    except OSError:
        return None
    with fh:
        for n, line in enumerate(fh):
            if len(line) > MAX_LINE or any(k in line[:200] for k in SKIP):
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            t = r.get("type")
            if t == "permission-mode":
                modes[str(r.get("permissionMode"))] += 1
                continue
            if t not in ("user", "assistant") or r.get("isSidechain"):
                continue
            when = parse_ts(r.get("timestamp"))
            if when is None:
                continue
            s.id = s.id or str(r.get("sessionId") or "")
            s.project = s.project or str(r.get("cwd") or "")
            msg = r.get("message") if isinstance(r.get("message"), dict) else {}
            content = msg.get("content")
            parts = [p for p in content if isinstance(p, dict)] if isinstance(content, list) else []
            if t == "assistant":
                if msg.get("model") == "<synthetic>":
                    continue
                mid = str(msg.get("id") or f"{path.name}:{n}")
                rep = replies.get(mid)
                if rep is None:
                    rep = replies[mid] = Reply(mid, when, str(msg.get("model") or ""))
                for p in parts:
                    if p.get("type") == "tool_use":
                        rep.tools.append(str(p.get("name") or "?"))
                    elif p.get("type") == "text":
                        txt = str(p.get("text") or "")
                        rep.words += len(txt.split())
                        rep.agrees = rep.agrees or bool(AGREE.search(txt[:400]))
                u = msg.get("usage") if isinstance(msg.get("usage"), dict) else {}
                rep.output_tokens = max(rep.output_tokens, _int(u.get("output_tokens")))
                rep.context_tokens = max(rep.context_tokens, sum(_int(u.get(k)) for k in CONTEXT_KEYS))
                continue
            results = [p for p in parts if p.get("type") == "tool_result"]
            if results:
                s.tool_results += len(results)
                s.tool_errors += sum(bool(p.get("is_error")) for p in results)
                continue
            if isinstance(content, str):
                text, imgs = content, 0
            else:
                text = " ".join(str(p.get("text") or "") for p in parts if p.get("type") == "text")
                imgs = sum(p.get("type") == "image" for p in parts)
            if text.lstrip().startswith("[Request interrupted"):
                s.interrupts += 1
                continue
            if r.get("isMeta") or r.get("isCompactSummary") or not is_typed(text, imgs):
                continue
            ct = clean(text)
            s.prompts.append(TurnPrompt(str(r.get("uuid") or f"{path.name}:{n}"), when, len(ct.split()), imgs, is_fix(ct)))
    s.id = s.id or path.stem
    s.replies = list(replies.values())
    s.modes = dict(modes)
    return s


def read_transcripts(root: Path, source: str, jobs: int = 0) -> list[Session]:
    """Top-level transcripts only; subagent runs live deeper and are sidechains anyway."""
    if not root.is_dir():
        return []
    files = sorted(root.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime)
    parts = None
    if jobs != 1 and len(files) >= PARALLEL_FROM:
        try:
            with ProcessPoolExecutor(max_workers=jobs or None) as ex:
                parts = list(ex.map(read_session, files, [source] * len(files), chunksize=8))
        except (BrokenProcessPool, OSError):  # e.g. run from stdin or a notebook, where workers cannot start
            parts = None
    if parts is None:
        parts = [read_session(f, source) for f in files]
    seen_r: set[str] = set()
    seen_p: set[str] = set()
    merged: dict[str, Session] = {}
    for s in parts:
        if s is None:
            continue
        s.replies = [r for r in s.replies if not (r.id in seen_r or seen_r.add(r.id))]
        s.prompts = [p for p in s.prompts if not (p.uuid in seen_p or seen_p.add(p.uuid))]
        m = merged.get(s.id)
        if m is None:
            merged[s.id] = s
            continue
        m.replies += s.replies
        m.prompts += s.prompts
        m.interrupts += s.interrupts
        m.tool_results += s.tool_results
        m.tool_errors += s.tool_errors
        for k, v in s.modes.items():
            m.modes[k] = m.modes.get(k, 0) + v
    out = [s for s in merged.values() if s.prompts or s.replies]
    for s in out:
        s.prompts.sort(key=lambda p: p.when)
        s.replies.sort(key=lambda r: r.when)
    return out
