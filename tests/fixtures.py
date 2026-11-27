"""A synthetic Claude config dir: no real data, every number in the tests is derivable from here."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

NOW = datetime(2026, 4, 3, 12, 0)
S1, S2 = "s1", "s2"

HISTORY = [  # (local time, text, session, project)
    (datetime(2026, 3, 31, 10, 0), "hey", S1, "/p/alpha"),
    (datetime(2026, 3, 31, 10, 5), "make the button blue please", S1, "/p/alpha"),
    (datetime(2026, 3, 31, 10, 7), "still broken", S1, "/p/alpha"),
    (datetime(2026, 3, 31, 10, 9), "still not working [Image #1]", S1, "/p/alpha"),
    (datetime(2026, 4, 1, 23, 30), "/clear", S2, "/p/beta"),
    (datetime(2026, 4, 1, 23, 31), "thanks, perfect", S2, "/p/beta"),
    (datetime(2026, 4, 2, 1, 15), "why does this fail? [Pasted text #1 +12 lines]", S2, "/p/beta"),
    (datetime(2026, 4, 2, 1, 16), "!ls", S2, "/p/beta"),
]
TYPED_TEXTS = ["hey", "make the button blue please", "still broken", "still not working", "thanks, perfect", "why does this fail?"]


def _ms(d: datetime) -> int:
    return int(d.timestamp() * 1000)


def _iso(d: datetime) -> str:
    return d.astimezone().isoformat()


def _user(uuid, d, content, **extra):
    return {"type": "user", "uuid": uuid, "sessionId": S1, "cwd": "/p/alpha", "timestamp": _iso(d),
            "message": {"role": "user", "content": content}, **extra}


def _asst(mid, d, parts, out=0, model="claude-test-1"):
    return {"type": "assistant", "sessionId": S1, "cwd": "/p/alpha", "timestamp": _iso(d),
            "message": {"id": mid, "model": model, "content": parts,
                        "usage": {"output_tokens": out, "input_tokens": 100, "cache_read_input_tokens": 900}}}


def _write(path: Path, rows, mtime: float):
    path.write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    os.utime(path, (mtime, mtime))


def make_config(root: Path) -> Path:
    cfg = root / ".claude"
    proj = cfg / "projects" / "-p-alpha"
    proj.mkdir(parents=True)
    hist = [{"display": t, "pastedContents": {}, "timestamp": _ms(d), "project": p, "sessionId": s} for d, t, s, p in HISTORY]
    hist.insert(1, dict(hist[0]))  # exact duplicate line
    _write(cfg / "history.jsonl", [*hist, "not json"], 1_000)

    t = datetime(2026, 3, 31, 10, 5)
    first = [
        {"type": "permission-mode", "permissionMode": "acceptEdits", "sessionId": S1},
        {"type": "file-history-snapshot", "snapshot": {}},
        _user("u1", t, "make the button blue please"),
        _asst("m1", t, [{"type": "text", "text": "Sure, on it."}], out=10),
        _asst("m1", t, [{"type": "tool_use", "name": "Edit", "input": {}}], out=25),
        _user("r1", t, [{"type": "tool_result", "tool_use_id": "x", "content": "ok"}]),
        _asst("m2", t, [{"type": "tool_use", "name": "Bash", "input": {}}], out=5),
        _user("r2", t, [{"type": "tool_result", "tool_use_id": "y", "content": "boom", "is_error": True}]),
        _user("i1", t, [{"type": "text", "text": "[Request interrupted by user]"}]),
        _user("c1", t, "<command-name>/clear</command-name>", isMeta=True),
        _user("sc", t, "subagent prompt here", isSidechain=True),
        _asst("syn", t, [{"type": "text", "text": "No response requested."}], model="<synthetic>"),
    ]
    _write(proj / "a.jsonl", first, 2_000)
    t2 = datetime(2026, 3, 31, 10, 7)
    resumed = [first[2], first[3], first[4],  # copied history
               _user("u3", t2, [{"type": "text", "text": "still broken"}, {"type": "image", "source": {}}]),
               _asst("m3", t2, [{"type": "tool_use", "name": "Task", "input": {}}, {"type": "text", "text": "Looking into it now"}], out=40)]
    _write(proj / "b.jsonl", resumed, 3_000)
    return cfg
