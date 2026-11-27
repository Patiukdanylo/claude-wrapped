import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from claude_wrapped.cli import main

from .fixtures import make_config


class CliTest(unittest.TestCase):
    def test_scan_analyse_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = make_config(Path(tmp))
            out = Path(tmp) / "agg.json"
            html = Path(tmp) / "r.html"
            buf = StringIO()
            with redirect_stdout(buf):
                self.assertEqual(main(["scan", "--dir", str(cfg), "--jobs", "1"]), 0)
                self.assertEqual(main(["analyse", "--dir", str(cfg), "--jobs", "1", "-o", str(out)]), 0)
                self.assertEqual(main(["render", "--from", str(out), "-o", str(html), "--redact"]), 0)
            self.assertIn("6 prompts, 1 sessions, 3 replies", buf.getvalue())
            self.assertEqual(json.loads(out.read_text())["volume"]["prompts"], 6)
            self.assertIn("Claude Wrapped", html.read_text())

    def test_bare_flags_mean_render(self):
        from claude_wrapped.cli import _args
        a = _args(["--redact", "-o", "x.html"])
        self.assertEqual((a.cmd, a.redact, a.out), ("render", True, "x.html"))
        self.assertEqual(_args([]).cmd, "render")

    def test_window(self):
        from claude_wrapped.readers import load, window
        from .fixtures import NOW
        from datetime import datetime
        with tempfile.TemporaryDirectory() as tmp:
            ds = window(load([make_config(Path(tmp))], jobs=1, now=NOW), datetime(2026, 4, 1))
            self.assertEqual(len(ds.typed), 2)  # only the 1-2 April prompts
            self.assertEqual(ds.sessions, [])   # the transcript is from 31 March
            buf = StringIO()
            with redirect_stdout(buf):
                self.assertEqual(main(["analyse", "--dir", str(Path(tmp) / ".claude"), "--jobs", "1", "--year", "2026",
                                       "-o", str(Path(tmp) / "a.json")]), 0)
            self.assertIn("6 prompts", buf.getvalue())

    def test_no_history(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(StringIO()), redirect_stdout(StringIO()):
            empty = Path(tmp) / ".claude"
            empty.mkdir()
            self.assertEqual(main(["render", "--dir", str(empty)]), 1)


if __name__ == "__main__":
    unittest.main()
