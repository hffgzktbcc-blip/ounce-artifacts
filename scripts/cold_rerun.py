#!/usr/bin/env python3
"""Run the rerunnable receipts listed in RERUN.md, cold, one at a time.

RERUN.md is the allowlist, not a suggestion: a receipt is run only when the
index marks it rerunnable (it names a runner commit and records a command),
and only with the exact command the index records. A folder that is not
marked rerunnable is never run, even with --only.

Each command runs in its own receipt folder, in a copy of this environment
with credentials removed (GITHUB_*, GH_*, *_TOKEN, *_SECRET, *_PASSWORD,
*_API_KEY), and in its own process group, so a timeout kills the whole group
and not just the parent process.

Usage:
  python3 scripts/cold_rerun.py                      # every rerunnable receipt
  python3 scripts/cold_rerun.py --list               # show what would run
  python3 scripts/cold_rerun.py --only papers/32678530/2026-12-09
  python3 scripts/cold_rerun.py --timeout 60

Exit codes: 0 when no receipt failed, 1 when at least one failed,
2 for bad usage or an unreadable RERUN.md.
"""

import argparse
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

LINE_RE = re.compile(
    r"^- `(?P<folder>.+?)/` \| ran: (?P<ran>.+?) \| "
    r"(?:stored: .+? \| )?rerun: (?P<rerun>.+?)(?: \| inputs: .+)?$"
)
PLACEHOLDER_RE = re.compile(r"<[^<>]*>")
DEFAULT_TIMEOUT = 600
SECRET_PREFIXES = ("GITHUB_", "GH_")
SECRET_SUFFIXES = ("_TOKEN", "_SECRET", "_PASSWORD", "_API_KEY")


def parse_index(text):
    """[(folder, command)] for the receipts RERUN.md marks rerunnable."""
    entries = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("- `"):
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"RERUN.md line {number} is not an index entry: {line}")
        if match.group("ran") == "not rerunnable":
            continue
        value = match.group("rerun")
        if not (value.startswith("`") and value.endswith("`")):
            continue
        entries.append((match.group("folder"), value[1:-1]))
    return entries


def clean_env():
    """This environment minus credentials the receipts must never see."""
    env = {}
    for key, value in os.environ.items():
        if key.startswith(SECRET_PREFIXES) or key.endswith(SECRET_SUFFIXES):
            continue
        env[key] = value
    env["PYTHONDONTWRITEBYTECODE"] = "1"  # a __pycache__ would be an unlisted file
    return env


def last_line(text):
    """The last non-empty output line, squeezed onto one line and shortened."""
    for line in reversed(text.splitlines()):
        line = " ".join(line.split())
        if line:
            return line if len(line) <= 160 else line[:157] + "..."
    return ""


def run(folder, command, timeout):
    """(passed, reason): passed is True, False, or None when the command was skipped."""
    placeholder = PLACEHOLDER_RE.search(command)
    if placeholder:
        return None, f"placeholder in the recorded command: {placeholder.group(0)}"
    if not folder.is_dir():
        return False, "the folder named in RERUN.md does not exist"
    process = subprocess.Popen(
        command,
        shell=True,
        cwd=str(folder),
        env=clean_env(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        return False, f"timed out after {timeout}s"
    if process.returncode == 0:
        return True, "exit 0"
    detail = last_line(output)
    reason = f"exit {process.returncode}"
    return False, f"{reason}: {detail}" if detail else reason


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--list", action="store_true", help="show what would run, run nothing")
    parser.add_argument("--only", metavar="FOLDER", help="run one receipt, as named in RERUN.md")
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        metavar="SECONDS",
        help=f"per-receipt timeout (default {DEFAULT_TIMEOUT})",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    index = root / "RERUN.md"
    if not index.is_file():
        print(f"no {index}", file=sys.stderr)
        return 2
    try:
        entries = parse_index(index.read_text(encoding="utf-8"))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    if args.only is not None:
        only = args.only.strip("/")
        entries = [entry for entry in entries if entry[0] == only]
        if not entries:
            print(f"refusing {args.only!r}: not a rerunnable receipt in RERUN.md", file=sys.stderr)
            return 2
    if args.list:
        for folder, command in entries:
            print(f"{folder}: {command}")
        return 0
    results = []
    for folder, command in entries:
        passed, reason = run(root / folder, command, args.timeout)
        status = "SKIPPED" if passed is None else ("PASS" if passed else "FAIL")
        results.append(status)
        print(f"{status} {folder} ({reason})")
    counts = {status: results.count(status) for status in ("PASS", "FAIL", "SKIPPED")}
    print(
        f"{len(results)} receipts: {counts['PASS']} PASS, {counts['FAIL']} FAIL, "
        f"{counts['SKIPPED']} SKIPPED"
    )
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
