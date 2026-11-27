import tempfile
import unittest
from pathlib import Path

from claude_wrapped.readers import find_config_dirs, load
from claude_wrapped.text import clean, is_typed, kind_of

from .fixtures import NOW, make_config


class TextTest(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(kind_of("/clear"), "command")
        self.assertEqual(kind_of("/review-pr 12"), "command")
        self.assertEqual(kind_of("/Users/me/shot.png what is this"), "prompt")
        self.assertEqual(kind_of("!ls -la"), "shell")

    def test_clean_and_typed(self):
        self.assertEqual(clean("fix this [Image #2] [Pasted text #1 +3 lines]"), "fix this")
        self.assertFalse(is_typed("<command-name>/clear</command-name>"))
        self.assertTrue(is_typed("", images=1))


class ReaderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = make_config(Path(self.tmp.name))
        self.ds = load([self.cfg], jobs=1, now=NOW)

    def tearDown(self):
        self.tmp.cleanup()

    def test_history(self):
        self.assertEqual(len(self.ds.prompts), 8)  # duplicate and broken lines dropped
        self.assertEqual([p.text for p in self.ds.typed][:2], ["hey", "make the button blue please"])
        self.assertEqual(sum(p.images for p in self.ds.typed), 1)
        self.assertEqual(sum(p.pasted_lines for p in self.ds.typed), 12)

    def test_transcripts_merge_and_dedupe(self):
        self.assertEqual(len(self.ds.sessions), 1)  # resumed file merged into the same session
        s = self.ds.sessions[0]
        self.assertEqual(sorted(r.id for r in s.replies), ["m1", "m2", "m3"])
        m1 = next(r for r in s.replies if r.id == "m1")
        self.assertEqual((m1.tools, m1.words, m1.output_tokens, m1.context_tokens), (["Edit"], 3, 25, 1000))
        self.assertEqual([p.uuid for p in s.prompts], ["u1", "u3"])
        self.assertEqual(s.prompts[1].images, 1)
        self.assertEqual((s.interrupts, s.tool_results, s.tool_errors), (1, 2, 1))
        self.assertEqual(s.modes, {"acceptEdits": 1})

    def test_parallel_matches_serial(self):
        import claude_wrapped.readers.transcripts as tr
        old, tr.PARALLEL_FROM = tr.PARALLEL_FROM, 1
        try:
            par = load([self.cfg], jobs=2, now=NOW)
        finally:
            tr.PARALLEL_FROM = old
        self.assertEqual([len(s.replies) for s in par.sessions], [len(s.replies) for s in self.ds.sessions])

    def test_find_config_dirs(self):
        home = Path(self.tmp.name)
        (home / ".claude-other").mkdir()
        (home / ".claude-empty").mkdir()
        (home / ".claude-other" / "history.jsonl").write_text("")
        names = [d.name for d in find_config_dirs(home)]
        self.assertEqual(names, [".claude", ".claude-other"])


if __name__ == "__main__":
    unittest.main()
