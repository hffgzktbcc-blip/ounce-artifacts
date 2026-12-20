#!/usr/bin/env python3
"""Unit tests for scripts/check_links.py (stdlib-only relative link checking)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_links  # noqa: E402


class IterTargetsTest(unittest.TestCase):
    def targets(self, text):
        return list(check_links.iter_targets(text))

    def test_inline_link(self):
        self.assertEqual(self.targets("[a](b.md)"), ["b.md"])

    def test_multiple_inline_links(self):
        self.assertEqual(self.targets("[a](b.md) and [c](d.md)"), ["b.md", "d.md"])

    def test_fenced_code_block_skipped(self):
        text = "```\n[not](a-link.md)\n```\n[yes](real.md)\n"
        self.assertEqual(self.targets(text), ["real.md"])

    def test_indented_fence_skipped(self):
        text = "  ```\n[not](a-link.md)\n  ```\n[yes](real.md)\n"
        self.assertEqual(self.targets(text), ["real.md"])

    def test_reference_link(self):
        text = "[a][ref]\n\n[ref]: real.md\n"
        self.assertEqual(self.targets(text), ["real.md"])

    def test_forward_reference(self):
        # definitions are collected before any link is yielded, so a link may
        # use a ref whose definition appears later in the file
        text = "[a][ref] and [b][ref]\n\n[ref]: real.md\n"
        self.assertEqual(self.targets(text), ["real.md", "real.md"])

    def test_collapsed_reference(self):
        text = "[real.md][]\n\n[real.md]: real.md\n"
        self.assertEqual(self.targets(text), ["real.md"])

    def test_undefined_reference_skipped(self):
        self.assertEqual(self.targets("[a][nope]\n"), [])

    def test_image_link_checked_too(self):
        self.assertEqual(self.targets("![alt](img.png)"), ["img.png"])


class CheckLinksTest(unittest.TestCase):
    def make_tree(self, files):
        root = Path(tempfile.mkdtemp())
        for rel, content in files.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        return root

    def run_check(self, root, rel_files):
        files = sorted(rel_files)
        return check_links.check_links(root, files)

    def test_existing_inline_link_ok(self):
        root = self.make_tree({"a.md": "[b](b.md)", "b.md": "x"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, [])

    def test_missing_inline_link_broken(self):
        root = self.make_tree({"a.md": "[b](nope.md)"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, ["BROKEN a.md: nope.md"])

    def test_fenced_block_link_not_checked(self):
        root = self.make_tree({"a.md": "```\n[missing](nope.md)\n```\n"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 0)
        self.assertEqual(broken, [])

    def test_reference_link_resolved(self):
        root = self.make_tree({"a.md": "[b][ref]\n\n[ref]: b.md", "b.md": "x"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, [])

    def test_absolute_and_scheme_skipped(self):
        root = self.make_tree(
            {
                "a.md": "[abs](/foo.md) [web](https://example.com) [rel](b.md)",
                "b.md": "x",
            }
        )
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, [])

    def test_query_and_fragment_stripped(self):
        root = self.make_tree({"a.md": "[b](b.md#section) [c](c.md?v=1)", "b.md": "x", "c.md": "y"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 2)
        self.assertEqual(broken, [])

    def test_directory_target(self):
        root = self.make_tree({"a.md": "[d](subdir/)", "subdir/README.md": "x"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, [])

    def test_outside_root_broken(self):
        root = self.make_tree({"a.md": "[b](../outside.md)"})
        checked, broken = self.run_check(root, ["a.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, ["BROKEN a.md: ../outside.md"])

    def test_symlink_source_skipped(self):
        root = self.make_tree({"a.md": "[b](b.md)", "b.md": "x"})
        (root / "link.md").symlink_to("a.md")
        checked, broken = self.run_check(root, ["a.md", "link.md"])
        self.assertEqual(checked, 1)
        self.assertEqual(broken, [])

    def test_unreadable_source_broken(self):
        # a markdown file that fails to read (OSError) is reported as BROKEN
        # instead of skipped silently, so check_links (and thus main) fails
        root = self.make_tree({"a.md": "[b](b.md)"})
        source = root / "a.md"
        source.chmod(0o000)
        try:
            checked, broken = self.run_check(root, ["a.md"])
        finally:
            source.chmod(0o644)
        self.assertEqual(checked, 0)
        self.assertEqual(len(broken), 1)
        self.assertTrue(broken[0].startswith("BROKEN a.md: cannot read"))


if __name__ == "__main__":
    unittest.main()
