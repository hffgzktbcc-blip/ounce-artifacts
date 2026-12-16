#!/usr/bin/env python3
"""Tests for scripts/rerun_index.py on small temporary trees."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import rerun_index  # noqa: E402


def make_file(path, text=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RerunIndexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        # A rerunnable result: commit and command.
        make_file(
            self.root / "good/2026-01-01/README.md",
            "# Good result\n\nounce-core commit: abc1234\nRerun: `python3 -I check.py`\n",
        )
        # A manifest is checksums, not a record: its ounce-core hash must be ignored.
        make_file(
            self.root / "good/2026-01-01/MANIFEST.txt",
            "# ounce-core commit cafebabe1 must be ignored\n"
            + "0" * 64 + "  README.md\n",
        )
        # A nested manifest belongs to the parent archive, not a second result.
        make_file(self.root / "good/2026-01-01/sub/MANIFEST.txt", "")
        # No commit, but a recorded command: still exactly "not rerunnable".
        make_file(
            self.root / "none/2026-01-02/README.md",
            "Ran from a branch; the build was not recorded.\nRerun: `./run.sh`\n",
        )
        make_file(self.root / "none/2026-01-02/MANIFEST.txt", "")
        # Nothing recorded at all.
        make_file(self.root / "empty/2026-01-03/MANIFEST.txt", "")
        # The same commit short and full: the longer spelling is kept.
        make_file(
            self.root / "prefix/2026-01-04/README.md",
            "ounce-core `abc1234` and later ounce-core `abc1234def5678`\n",
        )
        make_file(self.root / "prefix/2026-01-04/MANIFEST.txt", "")
        # A hash that is not tied to ounce-core is not a commit.
        make_file(
            self.root / "unrelated/2026-01-05/README.md",
            "upstream libfoo commit deadbeef1\n",
        )
        make_file(self.root / "unrelated/2026-01-05/MANIFEST.txt", "")
        self.text = rerun_index.build(self.root)
        self.lines = {line.split("`")[1]: line for line in self.text.splitlines() if line.startswith("- `")}

    def tearDown(self):
        self.tmp.cleanup()

    def test_result_folders_are_outermost_manifests_sorted(self):
        folders = [p.relative_to(self.root).as_posix() for p in rerun_index.result_folders(self.root)]
        self.assertEqual(
            folders,
            ["empty/2026-01-03", "good/2026-01-01", "none/2026-01-02", "prefix/2026-01-04", "unrelated/2026-01-05"],
        )
        self.assertEqual(len([k for k in self.lines if k.startswith("good/")]), 1)
        self.assertNotIn("good/2026-01-01/sub/", self.lines)

    def test_commit_and_command_are_recorded(self):
        line = self.lines["good/2026-01-01/"]
        self.assertIn("commit: `abc1234`", line)
        self.assertIn("rerun: `python3 -I check.py`", line)
        self.assertNotIn("not rerunnable", line)

    def test_manifest_hashes_are_not_commits(self):
        self.assertNotIn("cafebabe1", self.text)

    def test_no_commit_is_exactly_not_rerunnable(self):
        line = self.lines["none/2026-01-02/"]
        self.assertIn("| commit: not rerunnable |", line)
        self.assertIn("rerun: `./run.sh`", line)

    def test_empty_folder(self):
        line = self.lines["empty/2026-01-03/"]
        self.assertIn("| commit: not rerunnable |", line)
        self.assertIn("rerun: not recorded", line)

    def test_short_hash_folds_into_longer(self):
        line = self.lines["prefix/2026-01-04/"]
        self.assertIn("commit: `abc1234def5678`", line)
        self.assertNotIn("`abc1234`", line)

    def test_unrelated_hash_is_ignored(self):
        self.assertIn("| commit: not rerunnable |", self.lines["unrelated/2026-01-05/"])

    def test_counts_line(self):
        self.assertIn("5 results: 1 rerunnable, 1 commit only, 3 not rerunnable.", self.text)

    def test_check_mode(self):
        target = self.root / "RERUN.md"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rerun_index.main(["--root", str(self.root)]), 0)
        self.assertEqual(target.read_text(encoding="utf-8"), self.text)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rerun_index.main(["--root", str(self.root), "--check"]), 0)
        target.write_text("stale\n", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rerun_index.main(["--root", str(self.root), "--check"]), 1)


if __name__ == "__main__":
    unittest.main()
