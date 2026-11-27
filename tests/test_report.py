import json
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from claude_wrapped.cli import main
from claude_wrapped.demo import make_demo
from claude_wrapped.insights import build, persona
from claude_wrapped.metrics import analyse
from claude_wrapped.readers import load
from claude_wrapped.render import redact, render_html
from claude_wrapped.share import share_card

from .fixtures import NOW, TYPED_TEXTS, make_config


class ReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.res = analyse(load([make_config(Path(cls.tmp.name))], jobs=1, now=NOW))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_small_history_hides_insights(self):
        self.assertEqual(build(self.res), [])  # 6 prompts: nothing is guessed
        self.assertIsNone(self.res["persona"])  # and no persona either
        self.assertIn("Just getting started", share_card(self.res))

    def test_html_is_self_contained_and_has_no_prompt_text(self):
        html = render_html(self.res)
        # Source links are fine (a click is a navigation); loading anything from the network is not.
        self.assertNotRegex(html, r"src=[\"']?(https?:)?//")
        self.assertNotRegex(html, r"<link\b|@import|url\(\s*[\"']?https?:")
        self.assertIn("default-src 'none'", html)
        low = html.lower()
        for text in TYPED_TEXTS:
            if len(text.split()) >= 2:
                self.assertFalse(text.lower() in low, text)
        data = re.search(r'id="data" type="application/json">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(data)["volume"]["prompts"], 6)

    def test_redact_and_share_card(self):
        r = redact(self.res)
        self.assertEqual(r["words"]["top_words"], [])
        self.assertTrue(r["meta"]["redacted"])
        svg = share_card(self.res)
        self.assertTrue(svg.startswith("<svg") and "still" not in svg)

    def test_script_breakout_is_escaped(self):
        res = json.loads(json.dumps(self.res))
        res["words"]["top_words"] = [["</script><img src=x>", 3]]
        html = render_html(res)
        self.assertEqual(html.count("</script>"), 3)  # data, share card, app


class DemoTest(unittest.TestCase):
    def test_demo_has_insights_and_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = analyse(load([make_demo(Path(tmp), days=60)], jobs=1))
            self.assertGreater(res["volume"]["prompts"], 500)
            ids = {i["id"] for i in res["insights"]}
            self.assertIn("chain", ids)
            for i in res["insights"]:
                self.assertTrue(i["source"]["url"].startswith("https://") and i["caveat"] and i["n"] >= 40)
            self.assertIsNotNone(persona(res)["name"])
            out = Path(tmp) / "r.html"
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["render", "--dir", str(Path(tmp) / ".claude"), "--jobs", "1", "-o", str(out)]), 0)
            self.assertTrue(out.with_name("r-share.svg").is_file())


if __name__ == "__main__":
    unittest.main()
