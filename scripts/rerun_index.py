#!/usr/bin/env python3
"""Build RERUN.md: for every archived result folder, the runner/check pin that ran it and the rerun command it records.

Rules, kept deliberately strict so nothing is guessed:

- A result folder is the outermost folder with its own MANIFEST.txt; nested
  manifests belong to the parent archive.
- A runner commit is recorded only when a text file inside the folder ties a
  7-40 character hex hash to "ounce-core" on the same line. Hashes next to
  sha256/md5, or with an ellipsis, are ignored.
- For native/Assay checks with no ounce-core commit, a check-code pin is
  recorded when a text file inside the folder ties a 7-40 hex commit to "Assay"
  on the same line or pins `check.py` with a 64-character SHA-256 hash.
- A hash introduced by "merge"/"merged"/"squash-merged" is a storage commit and
  goes under "stored", never under "ran": it stored the receipt, it did not run
  the check. No commit is inferred from a date, a branch, a PR number or a
  version tag; a folder with no runner commit or check pin says exactly
  "not rerunnable".
- A rerun command must rerun the result: an explicit rerun/check line, or the
  first ounce-core command in commands.txt, or a top-level run.sh. A command
  that only rebuilds the archived inputs (a generator verb on its line, and no
  ounce-core in the command) is shown as "inputs" and does not count.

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
SHA256_HEX = r"(?<![0-9A-Za-z])([0-9a-f]{64})(?![0-9A-Za-z])"
COMMIT_RE = re.compile(OUNCE_CORE + r"[^\n]{0,100}?" + HEX, re.IGNORECASE)
ASSAY_COMMIT_RE = re.compile(r"\bAssay\b[^\n]{0,60}?" + HEX, re.IGNORECASE)
CHECK_SHA256_RE = re.compile(r"`check\.py`[^\n]{0,40}?" + SHA256_HEX)
# "merged at `x`", "(merge `x`)", "squash-merged as `x`": a storage commit.
STORED_RE = re.compile(r"(?i)\b(merge[sd]?|squash(?:ed)?)\b[^\n]{0,25}$")
LABEL_RE = re.compile(r"(?i)\b(rerun|re-run|reproduce|check, from|to verify)\b")
GENERATOR_RE = re.compile(r"(?i)\b(generates?|regenerates?|rebuilds?|recreates?)\b")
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
    """Text files whose contents can name a commit or a command, sorted by path.

    PROVENANCE.md is excluded: it is the structured record checked by
    scripts/check_provenance.py, not new prose evidence, and must not feed back
    into this index.
    """
    files = []
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for name in sorted(filenames):
            if name in ("MANIFEST.txt", "PROVENANCE.md") or name.endswith("MANIFEST.txt"):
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
    """(hash, "ran"|"stored") pairs named next to ounce-core, in order of appearance."""
    out = []
    for match in COMMIT_RE.finditer(text):
        hash_ = match.group(1)
        before = text[max(0, match.start(1) - 3):match.start(1)]
        after = text[match.end(1):match.end(1) + 3]
        if before.endswith("...") or after.startswith("..."):
            continue
        if not commit_ok(hash_, match.group(0)):
            continue
        prefix = match.group(0)[:match.start(1) - match.start(0)]
        kind = "stored" if STORED_RE.search(prefix) else "ran"
        out.append((hash_, kind))
    return out


def assay_commits_in(text):
    """Assay commits named next to Assay in order of appearance."""
    out = []
    for match in ASSAY_COMMIT_RE.finditer(text):
        hash_ = match.group(1)
        before = text[max(0, match.start(1) - 3):match.start(1)]
        after = text[match.end(1):match.end(1) + 3]
        if before.endswith("...") or after.startswith("..."):
            continue
        if commit_ok(hash_, match.group(0)):
            out.append(hash_)
    return out


def check_pins_in(text):
    """Check-code pins (Assay commit or `check.py` sha256) in order of appearance."""
    found = []
    for match in ASSAY_COMMIT_RE.finditer(text):
        hash_ = match.group(1)
        before = text[max(0, match.start(1) - 3):match.start(1)]
        after = text[match.end(1):match.end(1) + 3]
        if before.endswith("...") or after.startswith("..."):
            continue
        if commit_ok(hash_, match.group(0)):
            found.append((match.start(1), hash_))
    for match in CHECK_SHA256_RE.finditer(text):
        hash_ = match.group(1)
        before = text[max(0, match.start(1) - 3):match.start(1)]
        after = text[match.end(1):match.end(1) + 3]
        if before.endswith("...") or after.startswith("..."):
            continue
        found.append((match.start(1), hash_))
    found.sort(key=lambda item: item[0])
    return [pin for _pos, pin in found]


def looks_like_command(line):
    line = line.strip()
    if not COMMAND_RE.match(line):
        return False
    # The bare executable name is not a command; it needs an argument (./run.sh is fine).
    return line.startswith("./") or len(line.split()) > 1


def labeled_command(files):
    """First labeled command as (command, input_only), or None.

    input_only means the command only rebuilds the archived inputs: the line
    says generate/regenerate/rebuild/recreate and the command runs no emulator.
    """
    for path in files:
        lines = read_text(path).splitlines()
        for number, line in enumerate(lines):
            if not LABEL_RE.search(line):
                continue
            command = None
            for span in CODE_SPAN_RE.findall(line):
                if looks_like_command(span):
                    command = span.strip()
                    break
            if not command and line.rstrip().endswith(":"):
                for follow in lines[number + 1:number + 4]:
                    if looks_like_command(follow):
                        command = follow.strip()
                        break
            if command:
                input_only = bool(GENERATOR_RE.search(line)) and not (
                    "ounce-core" in command or "run-elf" in command
                )
                return command, input_only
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


def recorded_commands(folder, files):
    """(rerun command, input-only command); each is None when not recorded."""
    rerun = inputs = None
    labeled = labeled_command(files)
    if labeled:
        command, input_only = labeled
        if input_only:
            inputs = command
        else:
            rerun = command
    commands_txt = folder / "commands.txt"
    if not rerun and commands_txt.is_file():
        for command in joined_commands(commands_txt):
            if "ounce-core" in command or "run-elf" in command:
                rerun = command
                break
        # A commands.txt with no ounce-core line is setup for a reference run, not a rerun.
    if not rerun and (folder / "run.sh").is_file():
        rerun = "./run.sh"
    return rerun, inputs


def fold_commits(pairs):
    """Drop duplicates and a short hash when a longer listed hash starts with it.

    The same commit is often written both short and full; keeping the longer
    spelling is not a guess, it is the same leading hex. Kinds are unioned.
    """
    folded = []  # [spelling, {kinds}]
    for commit, kind in pairs:
        low = commit.lower()
        for item in folded:
            other = item[0].lower()
            if other == low or other.startswith(low):
                item[1].add(kind)
                break
            if low.startswith(other):
                item[0] = commit
                item[1].add(kind)
                break
        else:
            folded.append([commit, {kind}])
    return folded


def entry(folder, root):
    rel = folder.relative_to(root).as_posix()
    files = record_files(folder)
    pairs = []
    pin_pairs = []
    for path in files:
        text = read_text(path)
        pairs.extend(commits_in(text))
        pin_pairs.extend((pin, "pin") for pin in check_pins_in(text))
    folded = fold_commits(pairs)
    ran = [commit for commit, kinds in folded if "ran" in kinds]
    stored = [commit for commit, kinds in folded if "stored" in kinds]
    check_pins = [pin for pin, _kinds in fold_commits(pin_pairs)]
    rerun, inputs = recorded_commands(folder, files)

    if ran:
        ran_field = "ran: " + ", ".join(f"`{c}`" for c in ran)
    elif check_pins:
        ran_field = "ran: check " + ", ".join(f"`{p}`" for p in check_pins)
    else:
        ran_field = "ran: not rerunnable"
    fields = [ran_field]
    if stored:
        fields.append("stored: " + ", ".join(f"`{c}`" for c in stored))
    fields.append("rerun: " + (f"`{rerun}`" if rerun else "not recorded"))
    if inputs:
        fields.append(f"inputs: `{inputs}`")
    return f"- `{rel}/` | " + " | ".join(fields), bool(ran or check_pins), bool(rerun)


NOTE = """\
# Rerun index

One line per archived result folder, sorted by path. A result folder is the
outermost folder with its own `MANIFEST.txt`. Generated by
`scripts/rerun_index.py` from the folders' own files: regenerate with
`python3 scripts/rerun_index.py`, check with `--check`.

- **rerunnable** - the folder names an exact `ounce-core` commit (or a check-code pin for a native/Assay check) and records a rerun command.
- **commit only** - the folder names an exact `ounce-core` commit or check-code pin that ran it, but records no rerun command.
- **not rerunnable** - the folder names neither a runner commit nor a check-code pin; the field says exactly `not rerunnable`. No commit or hash is guessed or backfilled from dates, branches, PR numbers or version tags, even when a rerun command is recorded.

`stored:` lists merge or squash commits that only stored the receipt; they are
never counted as the commit that ran it. `inputs:` lists a command that only
rebuilds the archived inputs; it is not a rerun command. Runner commits are
recorded only when a file inside the folder ties a 7-40 character hex hash to
`ounce-core` on the same line (hashes next to `sha256`/`md5`, or with an
ellipsis, are ignored). For native/Assay checks without `ounce-core`, check-code
pins (`ran: check ...`) come from an `Assay` commit or a pinned `check.py`
SHA-256 hash on the same line. When several pins are listed, read the folder's
README/RECEIPT for which is which.
"""


def build(root):
    lines = []
    rerunnable = commit_only = not_rerunnable = 0
    for folder in result_folders(root):
        line, has_runner, has_command = entry(folder, root)
        lines.append(line)
        if not has_runner:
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
