"""Run with: python -m unittest discover tests"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import free_issues as free  # noqa: E402


class SkillFile(unittest.TestCase):
    def test_header_and_links(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        name, about = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text).groups()
        self.assertEqual(name, "find-an-issue")
        self.assertLessEqual(len(about), 1024)
        self.assertNotRegex(about, r"[<>]|: ")
        for path in re.findall(r"\b(?:scripts|examples)/[\w.]+", text):
            self.assertTrue((ROOT / path).exists(), path)


class Issues(unittest.TestCase):
    def pull(self, state, merged=None, repo="a/b"):
        return {"event": "cross-referenced", "source": {"issue": {"state": state, "repository": {"full_name": repo},
                                                                  "pull_request": {"merged_at": merged}}}}

    def test_taken(self):
        self.assertIn("open", free.taken("A/b", [self.pull("open")]))
        self.assertIn("merged", free.taken("a/b", [self.pull("closed", "2026-01-01")]))
        self.assertIsNone(free.taken("a/b", [self.pull("closed"), self.pull("open", repo="x/y"), {"event": "labeled"}]))

    def test_claims(self):
        for text in ("I can work on this. I'll add it", "Hey, would like to work on this", "I'd like to look into this", "assign me please", "/take"):
            with self.subTest(text):
                self.assertTrue(free.CLAIM.search(text))
        for text in ("I can reproduce this on Windows 11", "This would be useful", "Does it work on this version?"):
            with self.subTest(text):
                self.assertFalse(free.CLAIM.search(text))


if __name__ == "__main__":
    unittest.main()
