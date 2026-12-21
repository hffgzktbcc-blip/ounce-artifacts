#!/usr/bin/env python3
"""Tests for scripts/check_provenance.py on small temporary trees."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_provenance  # noqa: E402

GOOD_COMMIT = "1234abc"

GOOD = f"""\
# Provenance

runner-commit: {GOOD_COMMIT}
environment: Ubuntu 24.04 arm64 rootfs, python 3.12.3 (versions.txt)
hardware: both
rerun: ounce-core run-elf ./guest.elf --cpu=tier4
"""


def write(path, text=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        # A result folder: its own manifest, plus a file that names the runner commit.
        write(self.root / "result/2026-01-01/MANIFEST.txt", "")
        write(
            self.root / "result/2026-01-01/README.md",
            f"The check ran at ounce-core `{GOOD_COMMIT}`.\n",
        )
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD)

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        return check_provenance.check_root(self.root)

    def errors(self):
        return self.check()[1]

    def assert_error(self, fragment):
        errors = self.errors()
        self.assertTrue(
            any(fragment in error for error in errors),
            f"no error contains {fragment!r}: {errors}",
        )

    def test_valid_receipt_passes(self):
        self.assertEqual(self.errors(), [])

    def test_missing_file_fails(self):
        (self.root / "result/2026-01-01/PROVENANCE.md").unlink()
        self.assert_error("missing PROVENANCE.md")

    def test_missing_field_fails(self):
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: 1234abc\nenvironment: pinned\nhardware: both\n",
        )
        self.assert_error("missing field 'rerun'")

    def test_unknown_field_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD + "verdict: green\n")
        self.assert_error("unknown field 'verdict'")

    def test_duplicate_field_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD + "hardware: emulated\n")
        self.assert_error("duplicate field 'hardware'")

    def test_empty_value_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace("hardware: both", "hardware: "))
        self.assert_error("empty value for 'hardware'")

    def test_bad_hardware_value_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace("hardware: both", "hardware: chip"))
        self.assert_error("hardware 'chip' is not one of")

    def test_short_hash_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace(GOOD_COMMIT, "123"))
        self.assert_error("neither 7-40 lowercase hex")

    def test_unbacked_commit_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace(GOOD_COMMIT, "deadbee"))
        self.assert_error("not named in any of the folder's other files")

    def test_unbacked_commit_in_manifest_is_ignored(self):
        # MANIFEST.txt is checksums, never a runner record.
        write(
            self.root / "result/2026-01-01/MANIFEST.txt",
            f"ounce-core {GOOD_COMMIT}\n",
        )
        write(self.root / "result/2026-01-01/README.md", "nothing here\n")
        self.assert_error("not named in any of the folder's other files")

    def test_rerun_command_needs_commit(self):
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            GOOD.replace(f"runner-commit: {GOOD_COMMIT}", "runner-commit: not recorded"),
        )
        self.assert_error("a rerun command needs a recorded runner commit")

    def test_rerun_command_needs_environment(self):
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            GOOD.replace("environment: Ubuntu 24.04 arm64 rootfs, python 3.12.3 (versions.txt)", "environment: not recorded"),
        )
        self.assert_error("a rerun command needs a recorded environment")

    def test_rerun_command_needs_known_hardware(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace("hardware: both", "hardware: unknown"))
        self.assert_error("a rerun command needs a known hardware target")

    def test_not_rerunnable_reason_is_required(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace("rerun: ounce-core run-elf ./guest.elf --cpu=tier4", "rerun: not rerunnable, because no commit"))
        self.assert_error("shorter than 20 characters")

    def test_not_rerunnable_without_because_fails(self):
        write(self.root / "result/2026-01-01/PROVENANCE.md", GOOD.replace("rerun: ounce-core run-elf ./guest.elf --cpu=tier4", "rerun: not rerunnable, no runner commit is recorded"))
        self.assert_error("must spell the reason as 'not rerunnable, because ...'")

    def test_bare_not_recorded_rerun_fails(self):
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            GOOD.replace("rerun: ounce-core run-elf ./guest.elf --cpu=tier4", "rerun: not recorded"),
        )
        self.assert_error("rerun must be a command or 'not rerunnable, because ...'")

    def test_not_rerunnable_receipt_can_omit_everything(self):
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            "environment: not recorded\n"
            "hardware: unknown\n"
            "rerun: not rerunnable, because no runner commit is recorded in this folder\n",
        )
        self.assertEqual(self.errors(), [])

    def test_stray_file_outside_result_folder_fails(self):
        write(self.root / "notes/PROVENANCE.md", GOOD)
        self.assert_error("in a folder that is not a result folder")

    def test_nested_manifest_belongs_to_parent(self):
        write(self.root / "result/2026-01-01/sub/MANIFEST.txt", "")
        # sub/ is not a result folder, so its missing PROVENANCE.md is not an error.
        self.assertEqual(self.errors(), [])

    def test_native_check_with_check_pin_sha256_passes(self):
        import hashlib
        body = "print('ok')\n"
        sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
        write(self.root / "result/2026-01-01/check.py", body)
        write(self.root / "result/2026-01-01/RECEIPT.md", f"- `check.py` SHA-256: `{sha}`\n")
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            f"check-pin: {sha}\n"
            "environment: macOS arm64, Python 3.9.6\n"
            "hardware: hardware\n"
            "rerun: python3 -I check.py\n",
        )
        self.assertEqual(self.errors(), [])

    def test_tampered_check_py_fails_even_if_text_matches(self):
        import hashlib
        real = "print('ok')\n"
        fake_sha = hashlib.sha256(real.encode("utf-8")).hexdigest()
        write(self.root / "result/2026-01-01/check.py", "print('tampered')\n")
        write(self.root / "result/2026-01-01/RECEIPT.md", f"- `check.py` SHA-256: `{fake_sha}`\n")
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            f"check-pin: {fake_sha}\n"
            "environment: macOS arm64, Python 3.9.6\n"
            "hardware: hardware\n"
            "rerun: python3 -I check.py\n",
        )
        self.assert_error("does not match check.py sha256 on disk")

    def test_assay_check_with_check_pin_commit_passes(self):
        write(
            self.root / "result/2026-01-01/README.md",
            "Check code lives in Assay commit `d4f21b6`.\n",
        )
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            "check-pin: d4f21b6\n"
            "environment: macOS arm64, Python 3.14.7\n"
            "hardware: hardware\n"
            "rerun: python3 check.py\n",
        )
        self.assertEqual(self.errors(), [])

    def test_assay_check_without_assay_commit_fails(self):
        sha = "a1b2c3d4" * 8
        write(
            self.root / "result/2026-01-01/README.md",
            f"Assay check; `check.py` SHA-256: `{sha}`.\n",
        )
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            f"check-pin: {sha}\n"
            "environment: macOS arm64, Python 3.14.7\n"
            "hardware: hardware\n"
            "rerun: python3 check.py\n",
        )
        self.assert_error("Assay check-pin must include a backed Assay commit")

    def test_unbacked_check_pin_fails(self):
        sha = "b" * 64
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            f"check-pin: {sha}\n"
            "environment: macOS arm64, Python 3.9.6\n"
            "hardware: hardware\n"
            "rerun: python3 -I check.py\n",
        )
        self.assert_error("not named in any of the folder's other files")

    def test_check_pin_without_runner_commit_rejects_emulated(self):
        body = "print('ok')\n"
        import hashlib
        sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
        write(self.root / "result/2026-01-01/check.py", body)
        write(self.root / "result/2026-01-01/RECEIPT.md", f"- `check.py` SHA-256: `{sha}`\n")
        write(
            self.root / "result/2026-01-01/PROVENANCE.md",
            "runner-commit: not recorded\n"
            f"check-pin: {sha}\n"
            "environment: macOS arm64\n"
            "hardware: emulated\n"
            "rerun: python3 -I check.py\n",
        )
        self.assert_error("check-pin without runner-commit is only allowed for hardware checks")

    def test_repository_is_valid(self):
        checked, errors = check_provenance.check_root(Path(__file__).resolve().parents[1])
        self.assertGreaterEqual(checked, 30)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
