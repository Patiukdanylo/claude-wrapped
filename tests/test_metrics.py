import json
import tempfile
import unittest
from pathlib import Path

from claude_wrapped.metrics import analyse
from claude_wrapped.readers import load

from .fixtures import NOW, TYPED_TEXTS, make_config


class MetricsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.res = analyse(load([make_config(Path(cls.tmp.name))], jobs=1, now=NOW))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_volume(self):
        v = self.res["volume"]
        self.assertEqual((v["prompts"], v["commands"], v["shell"], v["words"]), (6, 1, 1, 17))
        self.assertEqual((v["active_days"], v["span_days"], v["sessions"], v["projects"]), (3, 3, 2, 2))

    def test_rhythm_and_streaks(self):
        r = self.res["rhythm"]
        self.assertEqual((r["peak_hour"], r["after_midnight"], r["peak_month"]), (10, 1, "2026-03"))
        self.assertEqual(r["busiest_day"], {"date": "2026-03-31", "prompts": 4})
        self.assertEqual(r["weekdays"][1], 4)  # 31 Mar 2026 is a Tuesday
        s = self.res["streaks"]
        self.assertEqual((s["longest"], s["current"], s["longest_from"]), (3, 3, "2026-03-31"))

    def test_command_only_day_keeps_streak(self):
        from datetime import datetime
        from claude_wrapped.metrics import streaks
        from claude_wrapped.model import Dataset, Prompt
        mk = lambda d, kind: Prompt(datetime(2026, 4, d, 9), "x", kind, 0, 0, "", "", "t")
        ds = Dataset([mk(1, "prompt"), mk(2, "command"), mk(3, "prompt")], [], ["t"], datetime(2026, 4, 3, 12))
        self.assertEqual(streaks.compute(ds)["longest"], 3)

    def test_words_and_tone(self):
        w = self.res["words"]
        self.assertEqual((w["median_words"], w["longest_words"]), (2.5, 5))
        self.assertIn(["still", 2], [list(x) for x in w["top_words"]])
        t = self.res["tone"]["counts"]
        self.assertEqual(t, {"please": 1, "thanks": 1, "praise": 1, "swear": 0})

    def test_corrections_chain(self):
        c = self.res["corrections"]
        self.assertEqual(c["overall"], {"n": 6, "rate": 0.333})
        self.assertEqual(c["by_previous_corrections"]["0"], {"n": 5, "rate": 0.2})
        self.assertEqual(c["by_previous_corrections"]["1"], {"n": 1, "rate": 1.0})
        self.assertEqual(set(c["by_time"]), {"morning", "evening", "night"})
        self.assertEqual(c["reprompts"]["n"], 4)  # 3 pairs in s1, 1 pair in s2 (texts differ)
        self.assertEqual(c["run_endings"], {"session ended": 1})  # s1 ends on "still not working"

    def test_context_and_scripts(self):
        self.assertEqual(self.res["context"]["by_context"], {"<40k": {"n": 1, "rate": 1.0}})  # "still broken" after a 1k reply
        from claude_wrapped.text import script_of
        self.assertEqual(script_of("зроби кнопку синьою"), "Cyrillic")
        self.assertIsNone(script_of("make the button blue"))

    def test_pronouns_lone_i(self):
        from datetime import datetime
        from claude_wrapped.metrics import pronouns
        from claude_wrapped.model import Dataset, Prompt
        ds = Dataset([Prompt(datetime(2026, 4, 1), "i think i, we and you", "prompt", 0, 0, "", "s", "t")], [], ["t"], datetime(2026, 4, 2))
        self.assertEqual(pronouns.compute(ds)["per_100_words"], {"i": 33.33, "we": 16.67, "you": 16.67})

    def test_fluency_proxies(self):
        from claude_wrapped.metrics.fluency import RX
        self.assertTrue(RX["questions reasoning"].search("are you sure that is the bug?"))
        self.assertTrue(RX["consults on approach"].search("what do you think, should we use redis"))
        self.assertFalse(RX["checks facts"].search("make the button blue"))
        self.assertEqual(self.res["fluency"]["sessions"], 1)  # s1 has 4 typed prompts, s2 only 2

    def test_reprompt_rule(self):
        from datetime import datetime
        from claude_wrapped.metrics.corrections import is_reprompt
        from claude_wrapped.model import Prompt
        mk = lambda t: Prompt(datetime(2026, 4, 1), t, "prompt", 0, 0, "", "s", "t")
        self.assertTrue(is_reprompt(mk("add a dark mode toggle"), mk("add a dark mode toggle please")))
        self.assertFalse(is_reprompt(mk("add a dark mode toggle"), mk("now write the tests for login")))

    def test_sessions_and_tools(self):
        s, t = self.res["sessions"], self.res["tools"]
        self.assertEqual((s["sessions"], s["interrupts"], s["tool_errors"], s["tool_error_share"]), (1, 1, 1, 0.5))
        self.assertEqual((t["replies"], t["tool_calls"], t["subagents"], t["output_tokens"]), (3, 3, 1, 70))
        self.assertEqual(t["models"], {"claude-test-1": 3})

    def test_no_prompt_text_in_output(self):
        dump = json.dumps(self.res).lower()
        for text in TYPED_TEXTS:
            if len(text.split()) >= 2:
                self.assertNotIn(text.lower(), dump)


if __name__ == "__main__":
    unittest.main()
