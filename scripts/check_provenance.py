#!/usr/bin/env python3
"""Check the rerunnability invariant: every result folder carries an honest PROVENANCE.md.

A result folder is the outermost folder with its own MANIFEST.txt (the same
definition RERUN.md uses). Its PROVENANCE.md must have exactly four fields:

  runner-commit: the exact ounce-core commit(s) that produced the evidence,
                 comma separated 7-40 character lowercase hex, or "not recorded"
  environment:   the frozen environment (pins, image digest, lockfile or
                 versions-file reference), or "not recorded"
  hardware:      hardware | emulated | both | unknown
  rerun:         one exact command, or "not rerunnable, because <real reason>"

Fail-closed rules:
- all four fields are required, exactly once, with a non-empty value;
- a rerun command requires a recorded runner commit, a recorded environment and
  a known hardware target (otherwise the command cannot be tied to a build);
- "not recorded" for the runner commit, "unknown" hardware and an unrecorded
  environment may only appear on a receipt that is explicitly not rerunnable;
- a "not rerunnable" value must carry a real reason, not a placeholder;
- every named runner commit must also be named in the folder's other evidence
  files: PROVENANCE.md indexes a record, it does not create one.

Usage:
  python3 scripts/check_provenance.py            # check the repository
  python3 scripts/check_provenance.py --root DIR # check another tree
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rerun_index  # noqa: E402

FILE_NAME = "PROVENANCE.md"
FIELDS = ("runner-commit", "environment", "hardware", "rerun")
HARDWARE_VALUES = {"hardware", "emulated", "both", "unknown"}
NOT_RERUNNABLE = "not rerunnable, because "
NOT_RECORDED = "not recorded"
HEX_RE = re.compile(r"^[0-9a-f]{7,40}$")
FIELD_RE = re.compile(r"^([a-z][a-z-]*):\s*(.*)$")
MIN_REASON = 20


def parse(text):
    """(fields, errors) from a PROVENANCE.md text."""
    fields = {}
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = FIELD_RE.match(stripped)
        if not match:
            errors.append(f"line {number}: not a 'field: value' line: {stripped!r}")
            continue
        key, value = match.group(1), match.group(2).strip()
        if key not in FIELDS:
            errors.append(f"line {number}: unknown field {key!r}")
        elif key in fields:
            errors.append(f"line {number}: duplicate field {key!r}")
        elif not value:
            errors.append(f"line {number}: empty value for {key!r}")
        else:
            fields[key] = value
    for key in FIELDS:
        if key not in fields:
            errors.append(f"missing field {key!r}")
    return fields, errors


def commits_backed_by_folder(folder):
    """Commit hashes named in the folder's files other than PROVENANCE.md."""
    found = []
    for path in rerun_index.record_files(folder):
        if path.name == FILE_NAME:
            continue
        for commit, _kind in rerun_index.commits_in(rerun_index.read_text(path)):
            found.append(commit.lower())
    return found


def same_commit(a, b):
    """True when two hex spellings are the same commit (one is a prefix of the other)."""
    return a.startswith(b) or b.startswith(a)


def validate(folder, fields):
    """Errors for one folder's parsed fields."""
    errors = []
    commit = fields["runner-commit"]
    environment = fields["environment"]
    hardware = fields["hardware"]
    rerun = fields["rerun"]

    commits = []
    if commit != NOT_RECORDED:
        parts = [part.strip() for part in commit.split(",")]
        if len(set(parts)) != len(parts):
            errors.append("runner-commit lists the same commit twice")
        for part in parts:
            if HEX_RE.match(part):
                commits.append(part)
            else:
                errors.append(
                    f"runner-commit {part!r} is neither 7-40 lowercase hex nor 'not recorded'"
                )

    if hardware not in HARDWARE_VALUES:
        errors.append(
            f"hardware {hardware!r} is not one of {', '.join(sorted(HARDWARE_VALUES))}"
        )

    not_rerunnable = rerun.startswith(NOT_RERUNNABLE)
    if not_rerunnable:
        reason = rerun[len(NOT_RERUNNABLE):].strip()
        if len(reason) < MIN_REASON:
            errors.append(
                f"rerun gives no real reason: {reason!r} is shorter than {MIN_REASON} characters"
            )
    elif rerun == NOT_RECORDED:
        errors.append("rerun must be a command or 'not rerunnable, because ...'")
    elif rerun.lower().startswith("not rerunnable"):
        errors.append("rerun must spell the reason as 'not rerunnable, because ...'")

    if not not_rerunnable:
        if commit == NOT_RECORDED:
            errors.append("a rerun command needs a recorded runner commit")
        if environment == NOT_RECORDED:
            errors.append("a rerun command needs a recorded environment")
        if hardware == "unknown":
            errors.append("a rerun command needs a known hardware target")

    if commits:
        backed = commits_backed_by_folder(folder)
        for part in commits:
            if not any(same_commit(part, other) for other in backed):
                errors.append(
                    f"runner-commit {part} is not named in any of the folder's other files"
                )
    return errors


def check_root(root):
    """(checked, errors) for every result folder under root."""
    root = Path(root)
    folders = rerun_index.result_folders(root)
    errors = []
    for folder in folders:
        rel = folder.relative_to(root).as_posix()
        path = folder / FILE_NAME
        if not path.is_file():
            errors.append(f"{rel}: missing {FILE_NAME}")
            continue
        fields, problems = parse(rerun_index.read_text(path))
        problems += validate(folder, fields) if not problems else []
        errors.extend(f"{rel}/{FILE_NAME}: {problem}" for problem in problems)
    known = {folder.resolve() for folder in folders}
    for path in sorted(root.rglob(FILE_NAME)):
        if path.parent.resolve() not in known:
            errors.append(
                f"{path.relative_to(root).as_posix()}: {FILE_NAME} in a folder that is not a result folder"
            )
    return len(folders), errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    checked, errors = check_root(args.root)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"FAIL: {len(errors)} provenance error(s) in {checked} result folders", file=sys.stderr)
        return 1
    print(f"OK: {checked} result folders carry a valid {FILE_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
