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
        # A rerunnable result: runner commit and command.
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
        # A command that only rebuilds the inputs is not a rerun command.
        make_file(
            self.root / "input/2026-01-06/README.md",
            "ounce-core commit: abc1234\n"
            "Reproduce: `python3 gen_inputs.py OUT` rebuilds the inputs byte for byte.\n",
        )
        make_file(self.root / "input/2026-01-06/MANIFEST.txt", "")
        # A merge commit stored the receipt; a different commit ran the check.
        make_file(
            self.root / "merge/2026-01-07/README.md",
            "Receipt from ounce-core PR #1 (merged at `abc1234`). "
            "The check ran at ounce-core `def5678`.\n",
        )
        make_file(self.root / "merge/2026-01-07/MANIFEST.txt", "")
        # Only a merge commit is named: there is no runner commit.
        make_file(
            self.root / "mergedonly/2026-01-08/README.md",
            "Receipt stored by ounce-core PR #2 (merge `abc1234`).\n",
        )
        make_file(self.root / "mergedonly/2026-01-08/MANIFEST.txt", "")
        self.text = rerun_index.build(self.root)
        self.lines = {line.split("`")[1]: line for line in self.text.splitlines() if line.startswith("- `")}

    def tearDown(self):
        self.tmp.cleanup()

    def test_result_folders_are_outermost_manifests_sorted(self):
        folders = [p.relative_to(self.root).as_posix() for p in rerun_index.result_folders(self.root)]
        self.assertEqual(
            folders,
            [
                "empty/2026-01-03",
                "good/2026-01-01",
                "input/2026-01-06",
                "merge/2026-01-07",
                "mergedonly/2026-01-08",
                "none/2026-01-02",
                "prefix/2026-01-04",
                "unrelated/2026-01-05",
            ],
        )
        self.assertEqual(len([k for k in self.lines if k.startswith("good/")]), 1)
        self.assertNotIn("good/2026-01-01/sub/", self.lines)

    def test_commit_and_command_are_recorded(self):
        line = self.lines["good/2026-01-01/"]
        self.assertIn("ran: `abc1234`", line)
        self.assertIn("rerun: `python3 -I check.py`", line)
        self.assertNotIn("not rerunnable", line)

    def test_manifest_hashes_are_not_commits(self):
        self.assertNotIn("cafebabe1", self.text)

    def test_no_commit_is_exactly_not_rerunnable(self):
        line = self.lines["none/2026-01-02/"]
        self.assertIn("| ran: not rerunnable |", line)
        self.assertIn("rerun: `./run.sh`", line)

    def test_empty_folder(self):
        line = self.lines["empty/2026-01-03/"]
        self.assertIn("| ran: not rerunnable |", line)
        self.assertIn("rerun: not recorded", line)

    def test_short_hash_folds_into_longer(self):
        line = self.lines["prefix/2026-01-04/"]
        self.assertIn("ran: `abc1234def5678`", line)
        self.assertNotIn("`abc1234`", line)

    def test_unrelated_hash_is_ignored(self):
        self.assertIn("| ran: not rerunnable |", self.lines["unrelated/2026-01-05/"])

    def test_input_only_command_is_not_a_rerun(self):
        line = self.lines["input/2026-01-06/"]
        self.assertIn("rerun: not recorded", line)
        self.assertIn("inputs: `python3 gen_inputs.py OUT`", line)

    def test_merge_commit_is_not_the_runner(self):
        line = self.lines["merge/2026-01-07/"]
        ran = line.split("| ran: ")[1].split(" |")[0]
        self.assertEqual(ran, "`def5678`")
        self.assertIn("stored: `abc1234`", line)
        self.assertNotIn("abc1234", ran)

    def test_merge_commit_only_is_not_rerunnable(self):
        line = self.lines["mergedonly/2026-01-08/"]
        self.assertIn("| ran: not rerunnable |", line)
        self.assertIn("stored: `abc1234`", line)

    def test_counts_line(self):
        self.assertIn("8 results: 1 rerunnable, 3 commit only, 4 not rerunnable.", self.text)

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

    def test_native_check_pin_and_assay_commit_count_as_rerunnable(self):
        sha = "a1b2c3d4" * 8
        make_file(
            self.root / "native/2026-01-09/RECEIPT.md",
            f"- `check.py` SHA-256: `{sha}`\nRerun: `python3 -I check.py`\n",
        )
        make_file(self.root / "native/2026-01-09/MANIFEST.txt", "")
        make_file(
            self.root / "assay/2026-01-10/README.md",
            "Assay commit `d4f21b6`.\nRerun: `gh workflow run check.yml`\n",
        )
        make_file(self.root / "assay/2026-01-10/MANIFEST.txt", "")
        text = rerun_index.build(self.root)
        lines = {line.split("`")[1]: line for line in text.splitlines() if line.startswith("- `")}
        self.assertIn(f"ran: check `{sha}` | rerun: `python3 -I check.py`", lines["native/2026-01-09/"])
        self.assertIn("ran: check `d4f21b6` | rerun: `gh workflow run check.yml`", lines["assay/2026-01-10/"])
        self.assertIn("10 results: 3 rerunnable, 3 commit only, 4 not rerunnable.", text)


if __name__ == "__main__":
    unittest.main()
