#!/usr/bin/env python3
"""Self-test of .claude/tools/privacy_check.py: it still finds leaks, and a huge commit does not fill the memory.

Builds a temporary git repo with made-up personal data and runs the checker on it as CI does.

    python3 .claude/tools/tests/test_privacy_check.py
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECKER = Path(__file__).resolve().parent.parent / "privacy_check.py"
HOME = "/home/" + "somebody"  # split so that this file does not trip the check itself
# Runs the checker and prints the most memory it used itself (git's own use not counted).
MEASURE = """import resource, runpy, sys
sys.argv = sys.argv[1:]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    print("peak", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
"""


class PrivacyCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {**os.environ, "CWP_PRIVACY_KNOWN_REV": "HEAD", "CWP_PRIVACY_IDENTITY": os.devnull,
                    "CWP_PRIVACY_EXTRA": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Claude")
        self.git("config", "user.email", "noreply@anthropic.com")
        self.commit({"a.txt": "one\n"})

    def git(self, *args, check=True):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=check, capture_output=True, text=True)

    def commit(self, files, message="change"):
        for name, text in files.items():
            (self.repo / name).write_text(text, encoding="utf-8", newline="")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def check(self, *args):
        return subprocess.run([sys.executable, "-I", str(CHECKER), *args], cwd=self.repo, env=self.env,
                              capture_output=True, text=True)

    def test_clean(self):
        self.commit({"a.txt": "two\n"})
        r = self.check("--range", "HEAD~1..HEAD")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_added_line_found_and_removed_line_ignored(self):
        self.commit({"a.txt": f"see {HOME}/x\n"})
        r = self.check("--range", "HEAD~1..HEAD")
        self.assertEqual(r.returncode, 1)
        self.assertIn(f"a.txt  home path: {HOME}", r.stderr)
        self.commit({"a.txt": "gone\n"})
        self.assertEqual(self.check("--range", "HEAD~1..HEAD").returncode, 0)

    def test_deleted_file_ignored_and_next_file_scanned(self):
        self.commit({"b.txt": f"{HOME}/b\n"})
        (self.repo / "b.txt").unlink()
        self.commit({"c.txt": f"{HOME}/c\r\n"})
        r = self.check("--range", "HEAD~1..HEAD")
        self.assertEqual(r.returncode, 1)
        self.assertIn("c.txt", r.stderr)
        self.assertNotIn("b.txt", r.stderr)

    def test_allow_marker_covers_only_its_own_line(self):
        self.commit({"a.txt": f"{HOME}/ok privacy-ok\n"})
        self.assertEqual(self.check("--range", "HEAD~1..HEAD").returncode, 0)
        for sep in ("\r", "\u2028"):
            self.commit({"a.txt": f"{HOME}/x{sep}privacy-ok{sep}"})
            self.assertEqual(self.check("--range", "HEAD~1..HEAD").returncode, 1)

    def test_commit_message_and_staged(self):
        self.commit({"a.txt": "x\n"}, f"ran in {HOME}")
        self.assertIn("<commit message>", self.check("--range", "HEAD~1..HEAD").stderr)
        (self.repo / "a.txt").write_text(f"{HOME}\n", encoding="utf-8")
        self.git("add", "-A")
        self.assertEqual(self.check("--staged").returncode, 1)

    def test_merge_resolution_scanned(self):
        self.git("checkout", "-q", "-b", "side")
        self.commit({"a.txt": "side\n"})
        self.git("checkout", "-q", "main")
        self.commit({"a.txt": "main\n"})
        self.git("merge", "side", check=False)  # conflicts
        self.commit({"a.txt": f"{HOME}/merged\n"}, "merge")
        r = self.check("--range", "HEAD^1..HEAD")
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.txt", r.stderr)

    def test_bad_range_fails(self):
        self.assertNotEqual(self.check("--range", "HEAD..nosuchref").returncode, 0)

    @unittest.skipIf(sys.platform == "win32", "no resource module on Windows")
    def test_huge_commit_is_not_held_in_memory(self):
        # Written in pieces: on Linux a child process starts from its parent's memory peak, so this one must stay small.
        with open(self.repo / "big.txt", "w", encoding="utf-8") as f:
            for _ in range(80):
                f.write(("x" * 1023 + "\n") * 1024)  # 1 MB
        self.commit({"z.txt": f"{HOME}/z\n"})
        r = subprocess.run([sys.executable, "-I", "-c", MEASURE, str(CHECKER), "--range", "HEAD~1..HEAD"],
                           cwd=self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stderr[-500:])
        self.assertIn("z.txt", r.stderr)
        unit = 1024 * 1024 if sys.platform == "darwin" else 1024  # macOS counts bytes, Linux KB
        self.assertLess(int(r.stdout.split("peak ")[1]) // unit, 60, "MB used by the checker")


if __name__ == "__main__":
    unittest.main()
