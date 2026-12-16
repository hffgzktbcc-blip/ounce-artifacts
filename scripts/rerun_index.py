#!/usr/bin/env python3
"""Build RERUN.md: for every archived result folder, the ounce-core commit it names and the rerun command it records.

Rules, kept deliberately strict so nothing is guessed:

- A result folder is the outermost folder with its own MANIFEST.txt; nested
  manifests belong to the parent archive.
- A commit is recorded only when a text file inside the folder ties a 7-40
  character hex hash to "ounce-core" on the same line. Hashes next to
  sha256/md5, or with an ellipsis, are ignored. No commit is inferred from a
  date, a branch, a PR number or a version tag; a folder that names none is
  written exactly as "not rerunnable".
- A rerun command is recorded from an explicit rerun/reproduce line, else the
  first ounce-core command in commands.txt, else a top-level run.sh.

Usage:
  python3 scripts/rerun_index.py            # write RERUN.md
  python3 scripts/rerun_index.py --check    # exit 1 if RERUN.md is stale
"""

import argparse
import os
import re
import sys
from pathlib import Path

TEXT_SUFFIXES = {".md", ".txt", ".json", ".sh", ".py", ".log"}
# Not inside a longer name such as analogue-hawking/2026-12-13-ounce-core-science.
OUNCE_CORE = r"ounce[-_ ]core(?!-[a-z])"
HEX = r"(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])"
COMMIT_RE = re.compile(OUNCE_CORE + r"[^\n]{0,100}?" + HEX, re.IGNORECASE)
LABEL_RE = re.compile(r"(?i)\b(rerun|re-run|reproduce|check, from|to verify)\b")
CODE_SPAN_RE = re.compile(r"`([^`]+)`")
COMMAND_RE = re.compile(
    r"^(?:\$ )?(?:sudo )?(?:env\b|OUNCE_CORE=|python3?\b|bash\b|sh\b|cargo\b|ounce-core\b|\./)"
)


def result_folders(root):
    """Outermost folders below root that hold their own MANIFEST.txt, sorted by path."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        if Path(dirpath) == Path(root):
            continue
        if "MANIFEST.txt" in filenames:
            found.append(Path(dirpath))
            dirnames[:] = []  # nested manifests belong to this archive
    return sorted(found)


def record_files(folder):
    """Text files whose contents can name a commit or a command, sorted by path."""
    files = []
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for name in sorted(filenames):
            if name == "MANIFEST.txt" or name.endswith("MANIFEST.txt"):
                continue
            if Path(name).suffix.lower() in TEXT_SUFFIXES:
                files.append(Path(dirpath) / name)
    return sorted(files)


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def commit_ok(hash_, window):
    # A real commit hash is hex and almost always mixes digits with a-f.
    # Requiring both keeps counters, years and prose words out.
    if not re.search(r"[0-9]", hash_) or not re.search(r"[a-f]", hash_):
        return False
    low = window.lower()
    if "sha256" in low or "sha-256" in low or "md5" in low:
        return False
    return True


def commits_in(text):
    """Commits named next to ounce-core, in order of first appearance, no duplicates."""
    seen = set()
    out = []
    for match in COMMIT_RE.finditer(text):
        hash_ = match.group(1)
        before = text[max(0, match.start(1) - 3):match.start(1)]
        after = text[match.end(1):match.end(1) + 3]
        if before.endswith("...") or after.startswith("..."):
            continue
        if not commit_ok(hash_, match.group(0)):
            continue
        key = hash_.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(hash_)
    return out


def looks_like_command(line):
    line = line.strip()
    if not COMMAND_RE.match(line):
        return False
    # The bare executable name is not a command; it needs an argument (./run.sh is fine).
    return line.startswith("./") or len(line.split()) > 1


def labeled_command(files):
    """First command on a line that explicitly says how to rerun or reproduce."""
    for path in files:
        lines = read_text(path).splitlines()
        for number, line in enumerate(lines):
            if not LABEL_RE.search(line):
                continue
            for span in CODE_SPAN_RE.findall(line):
                if looks_like_command(span):
                    return span.strip()
            if line.rstrip().endswith(":"):
                for follow in lines[number + 1:number + 4]:
                    if looks_like_command(follow):
                        return follow.strip()
    return None


def joined_commands(path):
    """Command lines from commands.txt, with backslash continuations joined."""
    commands = []
    pending = ""
    for line in read_text(path).splitlines():
        stripped = line.strip()
        if pending:
            pending += " " + stripped
        else:
            if not stripped or stripped.startswith("#"):
                continue
            pending = stripped
        if pending.endswith("\\"):
            pending = pending[:-1].rstrip()
            continue
        commands.append(re.sub(r"\s+", " ", pending))
        pending = ""
    if pending:
        commands.append(re.sub(r"\s+", " ", pending))
    return commands


def recorded_command(folder, files):
    command = labeled_command(files)
    if command:
        return command
    commands_txt = folder / "commands.txt"
    if commands_txt.is_file():
        commands = joined_commands(commands_txt)
        for command in commands:
            if "ounce-core" in command or "run-elf" in command:
                return command
        # A commands.txt with no ounce-core line is setup for a reference run, not a rerun.
    run_sh = folder / "run.sh"
    if run_sh.is_file():
        return "./run.sh"
    return None


def fold_commits(commits):
    """Drop duplicates and a short hash when a longer listed hash starts with it.

    The same commit is often written both short and full; keeping the longer
    spelling is not a guess, it is the same leading hex.
    """
    folded = []
    for commit in commits:
        low = commit.lower()
        for index, other in enumerate(folded):
            other_low = other.lower()
            if other_low == low or other_low.startswith(low):
                break
            if low.startswith(other_low):
                folded[index] = commit
                break
        else:
            folded.append(commit)
    return folded


def entry(folder, root):
    rel = folder.relative_to(root).as_posix()
    files = record_files(folder)
    commits = []
    for path in files:
        commits.extend(commits_in(read_text(path)))
    commits = fold_commits(commits)
    command = recorded_command(folder, files)
    commit_field = ", ".join(f"`{c}`" for c in commits) if commits else "not rerunnable"
    rerun_field = f"`{command}`" if command else "not recorded"
    return f"- `{rel}/` | commit: {commit_field} | rerun: {rerun_field}", bool(commits), bool(command)


NOTE = """\
# Rerun index

One line per archived result folder, sorted by path. A result folder is the
outermost folder with its own `MANIFEST.txt`. Generated by
`scripts/rerun_index.py` from the folders' own files: regenerate with
`python3 scripts/rerun_index.py`, check with `--check`.

- **rerunnable** - the folder names an exact `ounce-core` commit and records a rerun command.
- **commit only** - the folder names an exact `ounce-core` commit but records no rerun command.
- **not rerunnable** - the folder names no `ounce-core` commit; the field says exactly `not rerunnable`. No commit is guessed or backfilled from dates, branches, PR numbers or version tags, even when a rerun command is recorded.

A commit is recorded only when a file inside the folder ties a 7-40 character
hex hash to `ounce-core` on the same line (hashes next to `sha256`/`md5`, or
with an ellipsis, are ignored). When several commits are listed, the folder
names all of them, for example a before and an after build; read its README for
which is which.
"""


def build(root):
    lines = []
    rerunnable = commit_only = not_rerunnable = 0
    for folder in result_folders(root):
        line, has_commit, has_command = entry(folder, root)
        lines.append(line)
        if not has_commit:
            not_rerunnable += 1
        elif has_command:
            rerunnable += 1
        else:
            commit_only += 1
    total = rerunnable + commit_only + not_rerunnable
    counts = (
        f"\n{total} results: {rerunnable} rerunnable, "
        f"{commit_only} commit only, {not_rerunnable} not rerunnable.\n"
    )
    return NOTE + counts + "\n" + "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--check", action="store_true", help="exit 1 if RERUN.md is stale")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    text = build(root)
    target = root / "RERUN.md"
    if args.check:
        current = target.read_text(encoding="utf-8") if target.is_file() else ""
        if current != text:
            print("RERUN.md is stale; run python3 scripts/rerun_index.py", file=sys.stderr)
            return 1
        print(f"RERUN.md is current ({len(text.splitlines())} lines)")
        return 0
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
