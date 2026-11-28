"""One end-to-end check: messy history in, a private self-contained report out."""
import json
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from wrapped.__main__ import main

SECRETS = ["please refactor the payment module secretly", "why is the build broken again"]


def fake_config(root: Path) -> Path:
    cfg = root / ".claude"
    (cfg / "projects" / "app").mkdir(parents=True)
    t0 = 1_780_000_000_000  # ms
    lines = [json.dumps({"display": text, "timestamp": t0 + i * 60_000, "project": "/home/x/app", "sessionId": "s1"})
             for i, text in enumerate(SECRETS * 3)]
    lines += ["not json", "[1, 2]", json.dumps({"display": "no timestamp"}),
              json.dumps({"display": "far future", "timestamp": 10**20}), ""]
    (cfg / "history.jsonl").write_text("\n".join(lines), encoding="utf-8")
    transcript = [{"type": "user", "sessionId": "s1", "cwd": "/home/x/app", "uuid": "u1",
                   "timestamp": "2026-05-28T10:00:00Z", "message": {"content": SECRETS[0]}},
                  {"type": "assistant", "sessionId": "s1", "timestamp": "2026-05-28T10:00:30Z",
                   "message": {"id": "m1", "model": "claude-opus-5-5", "content": [{"type": "tool_use", "name": "Edit"}],
                               "usage": {"output_tokens": 10, "input_tokens": 5000}}}]
    (cfg / "projects" / "app" / "s1.jsonl").write_text("\n".join(map(json.dumps, transcript)) + "\n{broken", encoding="utf-8")
    return cfg


def run(*args: str) -> int:
    with redirect_stdout(StringIO()):
        return main([*args, "--no-open"])


class Smoke(unittest.TestCase):
    def test_messy_history_gives_a_private_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.html"
            self.assertEqual(run("--dir", str(fake_config(Path(tmp))), "--out", str(out)), 0)
            html = out.read_text(encoding="utf-8")
            data = json.loads(re.search(r'id="data" type="application/json">(.*?)</script>', html, re.S).group(1))
            self.assertEqual(data["volume"]["prompts"], 6)  # junk lines skipped, nothing guessed
            self.assertEqual(data["insights"], [])
            self.assertIsNone(data["persona"])
            self.assertTrue(out.with_name("r-share.svg").is_file())
            for text in SECRETS:  # prompt text never reaches the report
                self.assertNotIn(text, html)
            self.assertIn("default-src 'none'", html)  # and nothing loads from the network
            self.assertNotRegex(html, r"src=[\"']?(https?:)?//|<link\b|@import|url\(\s*[\"']?https?:")

    def test_demo_has_insights(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo.html"
            self.assertEqual(run("--demo", "--out", str(out)), 0)
            html = out.read_text(encoding="utf-8")
            self.assertIn('"demo": true', html)
            self.assertIn('"layer": "coach"', html)


if __name__ == "__main__":
    unittest.main()
