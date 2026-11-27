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
            buf = StringIO()
            with redirect_stdout(buf):
                self.assertEqual(main(["scan", "--dir", str(cfg), "--jobs", "1"]), 0)
                self.assertEqual(main(["analyse", "--dir", str(cfg), "--jobs", "1", "-o", str(out)]), 0)
            self.assertIn("6 prompts, 1 sessions, 3 replies", buf.getvalue())
            self.assertEqual(json.loads(out.read_text())["volume"]["prompts"], 6)
            with redirect_stderr(StringIO()):
                self.assertEqual(main(["render", "--dir", str(cfg)]), 2)


if __name__ == "__main__":
    unittest.main()
