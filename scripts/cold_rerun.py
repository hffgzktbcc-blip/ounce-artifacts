#!/usr/bin/env python3
"""Run the rerunnable receipts listed in RERUN.md, cold, one at a time.

RERUN.md is the allowlist, not a suggestion: a receipt is run only when the
index marks it rerunnable (it names a runner commit and records a command),
and only with the exact command the index records. A folder that is not
marked rerunnable is never run, even with --only.

Each command runs in its own receipt folder, in a small environment built
from a keep list (PATH, HOME, LANG, TMPDIR and a few more), so credentials,
agent sockets and the rest of this shell's state never reach a receipt. It
runs in its own process group, so a timeout kills the whole group and not
just the parent process.

Exit 0 alone is not a pass. When the receipt folder has an output.txt, the
command's stdout must match it byte for byte: PASS means exit 0 and a match,
FAIL means a difference. A receipt with no recorded output is reported RAN
(exit 0, nothing to compare), never PASS. stdout and stderr are captured
separately: output.txt holds stdout only, so stderr noise never fails a good
rerun; stderr is used only for the failure detail.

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
# The whole environment a receipt gets. Everything else is dropped, so a
# removal list can never miss a new credential name.
KEEP_ENV = (
    "PATH",
    "HOME",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "TMPDIR",
    "TMP",
    "TEMP",
    "TZ",
    "TERM",
    "SHELL",
)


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
    """A small environment for the receipts: enough to run, nothing to leak."""
    env = {key: os.environ[key] for key in KEEP_ENV if key in os.environ}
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
    """(status, reason): PASS, FAIL, SKIPPED, or RAN when there is nothing to compare."""
    placeholder = PLACEHOLDER_RE.search(command)
    if placeholder:
        return "SKIPPED", f"placeholder in the recorded command: {placeholder.group(0)}"
    if not folder.is_dir():
        return "FAIL", "the folder named in RERUN.md does not exist"
    process = subprocess.Popen(
        command,
        shell=True,
        cwd=str(folder),
        env=clean_env(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        output, errors = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        return "FAIL", f"timed out after {timeout}s"
    if process.returncode != 0:
        detail = last_line(errors.decode("utf-8", "replace")) or last_line(
            output.decode("utf-8", "replace")
        )
        reason = f"exit {process.returncode}"
        return "FAIL", f"{reason}: {detail}" if detail else reason
    recorded = folder / "output.txt"
    if not recorded.is_file():
        return "RAN", "exit 0, no recorded output to compare"
    if output != recorded.read_bytes():
        return "FAIL", "output differs from output.txt"
    return "PASS", "exit 0, output matches output.txt"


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
        status, reason = run(root / folder, command, args.timeout)
        results.append(status)
        print(f"{status} {folder} ({reason})")
    counts = {status: results.count(status) for status in ("PASS", "FAIL", "SKIPPED", "RAN")}
    print(
        f"{len(results)} receipts: {counts['PASS']} PASS, {counts['FAIL']} FAIL, "
        f"{counts['SKIPPED']} SKIPPED, {counts['RAN']} RAN"
    )
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
