from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parent

class ReviewCLI(unittest.TestCase):
    def invoke(self, *args, deck="sample.json"):
        return subprocess.run([sys.executable, "cards.py", str(deck), "--today", "2026-12-17", *args], cwd=BASE, capture_output=True, text=True)

    def test_due_and_show(self):
        due = self.invoke("due")
        self.assertEqual(due.returncode, 0)
        self.assertIn("tcp:", due.stdout)
        self.assertNotIn("dns:", due.stdout)
        self.assertIn("reliable byte stream", self.invoke("show", "tcp").stdout)

    def test_rate_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            out = str(Path(folder) / "updated.json")
            self.assertIn("2026-12-20", self.invoke("rate", "tcp", "remembered", out).stdout)
            self.assertEqual(self.invoke("rate", "tcp", "again", out).returncode, 2)
            self.assertEqual(self.invoke("due", deck=out).stdout.strip(), "Nothing due.")

    def test_invalid_deck_and_early_review(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bad = root / "invalid.json"
            bad.write_text("[{}]", encoding="utf-8")
            self.assertEqual(self.invoke("due", deck=bad).returncode, 2)
            out = root / "updated.json"
            self.assertIn("not due yet", self.invoke("rate", "dns", "again", str(out)).stderr)
            self.assertFalse(out.exists())
