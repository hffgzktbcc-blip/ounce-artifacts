#!/usr/bin/env python3
"""Check that every relative link in tracked Markdown files resolves.

Zero third-party dependencies: POSIX shell (the caller) plus the system
python3 standard library only. Fenced code blocks are skipped, and inline
links ``[text](url)`` plus reference-style links ``[text][ref]`` /
``[ref]: url`` are parsed. Exits non-zero if any relative link target is
missing or escapes the repository root.
"""
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

_FENCE = re.compile(r"^\s*```", re.M)
_INLINE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
_REF_LINK = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
_REF_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)", re.M)
_SCHEME = re.compile(r"^[a-zA-Z][\w+.-]*:")


def strip_fenced(text):
    """Return *text* with fenced code blocks removed so links inside them
    are not checked (they are examples, not references)."""
    kept = []
    inside = False
    for line in text.splitlines(keepends=True):
        if _FENCE.match(line):
            inside = not inside
            continue
        if not inside:
            kept.append(line)
    return "".join(kept)


def iter_targets(text):
    """Yield link targets in reading order, skipping fenced code blocks.

    Inline links ``[text](url)`` and reference-style links
    ``[text][ref]`` / ``[text][]`` are yielded; ``[ref]: url`` definitions
    are resolved first so forward references work.
    """
    text = strip_fenced(text)
    definitions = {}
    for match in _REF_DEF.finditer(text):
        definitions[match.group(1)] = match.group(2)
    for match in _INLINE.finditer(text):
        yield match.group(2)
    for match in _REF_LINK.finditer(text):
        ref = match.group(2) or match.group(1)
        target = definitions.get(ref)
        if target is not None:
            yield target


def check_links(root, files):
    """Check *files* (paths relative to *root*). Return (checked, broken)."""
    root = Path(root).resolve()
    checked = 0
    broken = []
    for name in files:
        source = Path(name)
        if not source.is_absolute():
            source = root / name
        if source.is_symlink():
            continue
        try:
            text = source.read_text(encoding="utf-8")
        except OSError as exc:
            broken.append("BROKEN {}: cannot read ({})".format(name, exc))
            continue
        for target in iter_targets(text):
            target = re.split(r"[?#]", target, maxsplit=1)[0]
            if not target or target.startswith("/") or _SCHEME.match(target):
                continue
            checked += 1
            path = source.parent / unquote(target)
            want_dir = target.endswith("/")
            exists = path.is_dir() if want_dir else path.exists()
            if not path.resolve().is_relative_to(root) or not exists:
                broken.append("BROKEN {}: {}".format(name, target))
    return checked, broken


def main(argv=None):
    root = Path.cwd()
    names = subprocess.check_output(["git", "ls-files", "-z", "--", "*.md"])
    files = [n for n in os.fsdecode(names).split("\0") if n]
    checked, broken = check_links(root, files)
    for message in broken:
        print(message)
    print("{} relative links checked, {} broken".format(checked, len(broken)))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
