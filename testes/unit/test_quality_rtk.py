import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from roteiros.qa_rtk import compact_stdout, statistics

SCRIPT = Path(__file__).resolve().parents[2] / "roteiros/qa_rtk.py"


class RtkTests(unittest.TestCase):
    def test_repeated_output_compacted_with_count(self):
        original = "progress message long enough to compress\n" * 100
        result = compact_stdout(original)
        self.assertIn("99 identical consecutive lines omitted", result)
        self.assertLess(len(result), len(original))

    def test_failure_keeps_all_output(self):
        original = "progress message\n" * 100 + "FAILED\n"
        self.assertEqual(compact_stdout(original, 7), original)

    def test_warning_and_failure_lines_never_collapsed(self):
        for line in ("WARNING: flaky\n", "FAILED assertion\n", "error: invalid\n"):
            self.assertEqual(compact_stdout(line * 100), line * 100)

    def test_unique_lines_preserved(self):
        original = "a\nb\nc\n"
        self.assertEqual(compact_stdout(original), original)

    def test_diff_preserves_paths_and_hunks(self):
        original = ("diff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -1,100 +1,100 @@\n"
                    + "-old value\n" * 100 + "+new value\n" * 100
                    + "diff --git a/b b/b\n--- a/b\n+++ b/b\n@@ -1,50 +1,50 @@\n" + "+another value\n" * 50)
        result = compact_stdout(original, profile="diff-summary")
        self.assertIn("diff --git a/a b/a", result)
        self.assertIn("diff --git a/b b/b", result)
        self.assertIn("@@ -1,100 +1,100 @@", result)
        self.assertIn("+100 -100", result)
        self.assertIn("rerun --raw", result)
        self.assertNotIn("+new value", result)
        self.assertEqual(compact_stdout(original, profile="raw"), original)

    def test_unrecognized_diff_kept(self):
        text = "diff --cc file\n@@@ something\n+some lines\n"
        self.assertEqual(compact_stdout(text, profile="diff-summary"), text)

    def test_stats_include_stderr_and_bytes(self):
        self.assertEqual(statistics("á", "", "error")["input_bytes"], 7)
        self.assertEqual(statistics("á", "", "error")["bytes_saved"], 2)

    def test_cli_propagates_exit_and_stderr_without_compaction(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--", sys.executable, "-c",
                            "import sys; print('progress '*10); print('failure', file=sys.stderr); sys.exit(7)"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 7)
        self.assertIn("progress " * 10, r.stdout)
        self.assertEqual(r.stderr, "failure\n")

    def test_raw_dir_no_overwrite_and_exact_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "raw"
            cmd = [sys.executable, str(SCRIPT), "--raw-dir", str(target), "--", sys.executable, "-c",
                   "import sys; sys.stdout.buffer.write(b'abc\\xff'); sys.stderr.buffer.write(b'err')"]
            r = subprocess.run(cmd, capture_output=True)
            self.assertEqual(r.returncode, 0)
            self.assertEqual((target / "stdout.log").read_bytes(), b"abc\xff")
            self.assertEqual((target / "stderr.log").read_bytes(), b"err")
            self.assertEqual(r.stdout, b"abc\xff")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_diff_profile_rejects_other_command(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--profile", "diff-summary", "--", sys.executable, "-c", "print('x')"], capture_output=True)
        self.assertNotEqual(r.returncode, 0)

    def test_command_not_found(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--", "qa-rtk-unavailable-test-executable"], capture_output=True)
        self.assertEqual(r.returncode, 127)
