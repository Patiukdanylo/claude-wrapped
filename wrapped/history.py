"""Read Claude Code history from disk into one Dataset.

Two sources per config dir (~/.claude, ~/.claude-*, $CLAUDE_CONFIG_DIR):
- history.jsonl: one line per prompt you sent, with its text.
- projects/<folder>/<session>.jsonl: session transcripts. Only counts and flags are kept, never text.

Bad lines are skipped, never fatal: real history gets truncated, hand-edited and mixed across versions.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from datetime import datetime
from pathlib import Path

from .model import Dataset, Prompt, Reply, Session, TurnPrompt
from .text import AGREE, clean, count_images, is_fix, is_typed, kind_of, pasted_lines

# Transcript line types we never use; skipped before JSON parsing, which is most of the read time.
SKIP = tuple(f'"type":"{t}' for t in ("file-history-snapshot", "attachment", "summary", "queue-operation",
                                       "last-prompt", "ai-title", "api-request", "tools-used", "data-flow"))
MAX_LINE = 5_000_000
PARALLEL_FROM = 32  # files; below this, starting worker processes costs more than it saves
CONTEXT_KEYS = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


# ---- where the history lives ------------------------------------------------------------------------

def find_config_dirs(home: Path | None = None) -> list[Path]:
    """$CLAUDE_CONFIG_DIR, ~/.claude and any ~/.claude-* (extra accounts) that hold history."""
    home = home or Path.home()
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    cands = ([Path(env).expanduser()] if env else []) + [home / ".claude", *sorted(home.glob(".claude-*"))]
    out, seen = [], set()
    for d in cands:
        try:
            key = d.resolve()
        except OSError:
            continue
        if key not in seen and d.is_dir() and _has_history(d):
            seen.add(key)
            out.append(d)
    return out


def _has_history(d: Path) -> bool:
    return (d / "history.jsonl").is_file() or next((d / "projects").glob("*/*.jsonl"), None) is not None


def load(dirs: list[Path], now: datetime | None = None) -> Dataset:
    prompts, sessions = [], []
    for d in dirs:
        if (d / "history.jsonl").is_file():
            prompts.extend(read_history(d / "history.jsonl", d.name))
        sessions.extend(read_transcripts(d / "projects", d.name))
    prompts.sort(key=lambda p: p.when)
    return Dataset(prompts=prompts, sessions=sessions, sources=[d.name for d in dirs], now=now or datetime.now())


def window(ds: Dataset, start: datetime | None = None, end: datetime | None = None) -> Dataset:
    """Keep only what happened in [start, end)."""
    if start is None and end is None:
        return ds
    inside = lambda t: (start is None or t >= start) and (end is None or t < end)
    sessions = []
    for s in ds.sessions:
        s.prompts, s.replies = [p for p in s.prompts if inside(p.when)], [r for r in s.replies if inside(r.when)]
        if s.prompts or s.replies:
            sessions.append(s)
    return Dataset(prompts=[p for p in ds.prompts if inside(p.when)], sessions=sessions, sources=ds.sources,
                   now=min(ds.now, end) if end else ds.now)


# ---- history.jsonl --------------------------------------------------------------------------------------

def read_history(path: Path, source: str) -> Iterator[Prompt]:
    seen: set[tuple[float, str]] = set()
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            r = _json(line)
            if r is None:
                continue
            raw, ts = r.get("display"), r.get("timestamp")
            if not isinstance(raw, str) or not raw.strip() or not isinstance(ts, (int, float)) or (ts, raw) in seen:
                continue
            seen.add((ts, raw))
            try:
                when = datetime.fromtimestamp(ts / 1000)
            except (ValueError, OverflowError, OSError):  # outside what datetime can hold
                continue
            yield Prompt(when=when, text=clean(raw), kind=kind_of(raw), images=count_images(raw),
                         pasted_lines=pasted_lines(raw), project=str(r.get("project") or ""),
                         session=str(r.get("sessionId") or ""), source=source)


# ---- session transcripts --------------------------------------------------------------------------------

def read_transcripts(root: Path, source: str) -> list[Session]:
    """Top-level transcripts only (subagent runs live deeper). Resumed sessions copy earlier messages,
    so replies and prompts are de-duplicated by id across files, then merged per session id."""
    if not root.is_dir():
        return []
    files = sorted(root.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime)
    parts = _read_parallel(files, source) if len(files) >= PARALLEL_FROM else None
    if parts is None:
        parts = [read_session(f, source) for f in files]
    seen_r: set[str] = set()
    seen_p: set[str] = set()
    merged: dict[str, Session] = {}
    for s in filter(None, parts):
        s.replies = [r for r in s.replies if not (r.id in seen_r or seen_r.add(r.id))]
        s.prompts = [p for p in s.prompts if not (p.uuid in seen_p or seen_p.add(p.uuid))]
        m = merged.setdefault(s.id, s)
        if m is not s:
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


def _read_parallel(files: list[Path], source: str) -> list[Session | None] | None:
    try:
        with ProcessPoolExecutor() as ex:
            return list(ex.map(read_session, files, [source] * len(files), chunksize=8))
    except (BrokenProcessPool, OSError):  # e.g. run from stdin, where workers cannot start
        return None


def read_session(path: Path, source: str) -> Session | None:
    """One transcript file. Assistant messages stream as several lines with one id, so they are merged."""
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
            r = _json(line)
            if r is None:
                continue
            t = r.get("type")
            if t == "permission-mode":
                modes[str(r.get("permissionMode"))] += 1
                continue
            if t not in ("user", "assistant") or r.get("isSidechain"):
                continue
            when = _timestamp(r.get("timestamp"))
            if when is None:
                continue
            s.id = s.id or str(r.get("sessionId") or "")
            s.project = s.project or str(r.get("cwd") or "")
            msg = r.get("message") if isinstance(r.get("message"), dict) else {}
            content = msg.get("content")
            parts = [p for p in content if isinstance(p, dict)] if isinstance(content, list) else []
            if t == "assistant":
                _add_reply(replies, msg, parts, when, f"{path.name}:{n}")
            else:
                _add_user_line(s, r, content, parts, when, f"{path.name}:{n}")
    s.id = s.id or path.stem
    s.replies = list(replies.values())
    s.modes = dict(modes)
    return s


def _add_reply(replies: dict[str, Reply], msg: dict, parts: list[dict], when: datetime, fallback_id: str) -> None:
    if msg.get("model") == "<synthetic>":
        return
    mid = str(msg.get("id") or fallback_id)
    rep = replies.get(mid) or replies.setdefault(mid, Reply(mid, when, str(msg.get("model") or "")))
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


def _add_user_line(s: Session, r: dict, content, parts: list[dict], when: datetime, fallback_id: str) -> None:
    """A user line is a tool result, an interrupt, harness noise, or a prompt the person typed."""
    results = [p for p in parts if p.get("type") == "tool_result"]
    if results:
        s.tool_results += len(results)
        s.tool_errors += sum(bool(p.get("is_error")) for p in results)
        return
    if isinstance(content, str):
        text, imgs = content, 0
    else:
        text = " ".join(str(p.get("text") or "") for p in parts if p.get("type") == "text")
        imgs = sum(p.get("type") == "image" for p in parts)
    if text.lstrip().startswith("[Request interrupted"):
        s.interrupts += 1
    elif not (r.get("isMeta") or r.get("isCompactSummary")) and is_typed(text, imgs):
        ct = clean(text)
        s.prompts.append(TurnPrompt(str(r.get("uuid") or fallback_id), when, len(ct.split()), imgs, is_fix(ct)))


# ---- small parsers ----------------------------------------------------------------------------------------

def _json(line: str) -> dict | None:
    line = line.strip()
    if not line:
        return None
    try:
        r = json.loads(line)
    except ValueError:
        return None
    return r if isinstance(r, dict) else None


def _timestamp(s) -> datetime | None:
    if not isinstance(s, str):
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except ValueError:
        return None


def _int(v) -> int:
    return v if isinstance(v, int) else 0
