"""A synthetic Claude Code config dir for the demo report and README screenshots. No real data: every
prompt is built from the word lists below with a fixed random seed."""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

PROJECTS = ["/home/demo/garden-app", "/home/demo/api-server", "/home/demo/portfolio", "/home/demo/thesis-notes",
            "/home/demo/game-jam"]
ASKS = ["add a dark mode toggle to the settings page", "write tests for the login flow", "refactor the cart into smaller components",
        "make the chart load faster", "why does the build take so long?", "explain how the cache layer works",
        "add pagination to the search results", "set up github actions for the tests", "fix the flaky date test",
        "rename userId to accountId everywhere", "what is the difference between these two hooks?",
        "can we move the config into env variables please", "add a loading skeleton to the dashboard",
        "write a migration for the new orders table", "clean up the unused imports", "make the mobile menu work",
        "how does the auth middleware decide who is logged in?", "plan the next feature with me before coding",
        "add an export to csv button", "summarise what changed today",
        "i want the settings to save automatically so that nobody loses work", "make it look like this example: a clean stripe-style checkout",
        "are you sure that is the bug?", "what do you think, should we use redis for this?", "explain why the test fails, step by step",
        "keep it concise and show it as a table", "for context: the api runs on node 20", "double-check the migration before we run it"]
FIXES = ["still broken", "still not working, same error", "that didn't fix it", "wrong file, i said the header",
         "it broke again after the last change", "not what i meant", "still doesnt work"]
HAPPY = ["perfect, thanks", "nice, works now", "great job", "thank you!", "love it", "ok"]
TOOLS = ["Read", "Edit", "Bash", "Grep", "Write", "Glob", "TodoWrite", "Task", "WebSearch", "Skill"]
TOOL_WEIGHTS = [30, 22, 20, 10, 6, 5, 4, 1.2, 1.5, .6]
MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]


def _typo(text: str, rng: random.Random) -> str:
    words = text.split()
    i = rng.randrange(len(words))
    w = words[i]
    if len(w) >= 4:
        j = rng.randrange(len(w) - 1)
        words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
    return " ".join(words)


def make_demo(root: Path, days: int = 150, seed: int = 7, end: datetime | None = None) -> Path:
    rng = random.Random(seed)
    cfg = root / ".claude"
    end = (end or datetime.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    history, n_msg = [], 0
    for d in range(days, -1, -1):
        day = end - timedelta(days=d)
        if rng.random() < (0.18 if day.weekday() >= 5 else 0.08):
            continue
        for _ in range(rng.choice([1, 1, 2, 2, 3])):
            hour = rng.choices(range(24), weights=[3, 2, 1, .5, .2, .1, .3, 1, 3, 5, 6, 6, 4, 5, 7, 8, 8, 6, 4, 4, 5, 6, 6, 5])[0]
            t = day + timedelta(hours=hour, minutes=rng.randrange(60))
            project = rng.choices(PROJECTS, weights=[5, 4, 2, 1, 1])[0]
            sid = f"demo-{day:%Y%m%d}-{hour:02d}-{rng.randrange(10**6):06d}"
            lines, fails = [], 0
            if rng.random() < 0.3:
                history.append(("/clear", t, project, sid))
            for k in range(rng.choice([3, 5, 8, 12, 18, 30])):
                late = hour < 5 or hour >= 22
                p_fix = 0.10 + 0.12 * min(fails, 2) + (0.08 if late else 0) + 0.004 * k
                if k and rng.random() < p_fix:
                    text, fails = rng.choice(FIXES), fails + 1
                    if rng.random() < .4:
                        text += " [Image #1]"
                elif k and fails and rng.random() < .5:
                    text, fails = rng.choice(HAPPY), 0
                else:
                    text, fails = rng.choice(ASKS), 0
                    if rng.random() < .25:
                        text = text + " " + rng.choice(ASKS)
                if rng.random() < .06:
                    text = _typo(text, rng)
                history.append((text, t, project, sid))
                n_msg += 1
                uid = f"u{n_msg}"
                lines.append({"type": "user", "uuid": uid, "sessionId": sid, "cwd": project,
                              "timestamp": t.astimezone().isoformat(),
                              "message": {"role": "user", "content": text.replace(" [Image #1]", "")}})
                work = rng.choice([4, 8, 15, 25, 40, 70, 120, 300, 900]) * (1 + len(text) / 60)
                steps = max(1, int(work // 12))
                model = rng.choices(MODELS, weights=[6, 3, 1])[0]
                for st in range(steps):
                    t += timedelta(seconds=work / steps)
                    tools = rng.choices(TOOLS, weights=TOOL_WEIGHTS) if st < steps - 1 else []
                    parts = [{"type": "tool_use", "name": x, "input": {}} for x in tools] or \
                            [{"type": "text", "text": "Done. " * rng.choice([20, 60, 150, 250, 400])}]
                    lines.append({"type": "assistant", "sessionId": sid, "cwd": project, "timestamp": t.astimezone().isoformat(),
                                  "message": {"id": f"m{n_msg}-{st}", "model": model, "content": parts,
                                              "usage": {"output_tokens": rng.randint(40, 900), "input_tokens": 50,
                                                        "cache_read_input_tokens": 25_000 + 9_000 * k + rng.randint(0, 30_000)}}})
                    if tools:
                        lines.append({"type": "user", "uuid": f"r{n_msg}-{st}", "sessionId": sid, "cwd": project,
                                      "timestamp": t.astimezone().isoformat(),
                                      "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "x",
                                                                               "content": "ok", "is_error": rng.random() < .06}]}})
                if rng.random() < .03:
                    lines.append({"type": "user", "uuid": f"i{n_msg}", "sessionId": sid, "cwd": project,
                                  "timestamp": t.astimezone().isoformat(),
                                  "message": {"role": "user", "content": [{"type": "text", "text": "[Request interrupted by user]"}]}})
                t += timedelta(seconds=rng.choice([30, 60, 90, 120, 180, 400]))
            folder = cfg / "projects" / project.replace("/", "-")
            folder.mkdir(parents=True, exist_ok=True)
            mode = rng.choices(["default", "acceptEdits", "plan"], weights=[6, 3, 1])[0]
            rows = [{"type": "permission-mode", "permissionMode": mode, "sessionId": sid}, *lines]
            (folder / f"{sid}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    cfg.mkdir(parents=True, exist_ok=True)
    with (cfg / "history.jsonl").open("w", encoding="utf-8") as fh:
        for text, t, project, sid in history:
            fh.write(json.dumps({"display": text, "pastedContents": {}, "timestamp": int(t.timestamp() * 1000),
                                 "project": project, "sessionId": sid}) + "\n")
    return cfg
