#!/bin/sh
# From the repository root, with .github/requirements-docs.txt installed.
set -eu

python3 - <<'PY'
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

from packready.readers import markdown

names = subprocess.check_output(["git", "ls-files", "-z", "--", "*.md"])
checked = broken = 0
root = Path.cwd()
for name in os.fsdecode(names).split("\0"):
    if not name:
        continue
    source = Path(name)
    if source.is_symlink():
        continue
    for link in markdown(source.read_text(encoding="utf-8")):
        target = re.split(r"[?#]", link.target, maxsplit=1)[0]
        if not target or target.startswith("/") or re.match(r"^[a-zA-Z][\w+.-]*:", target):
            continue
        checked += 1
        path = source.parent / unquote(target)
        if not path.resolve().is_relative_to(root) or not (
            path.is_dir() if target.endswith("/") else path.exists()
        ):
            print(f"BROKEN {name}: {target}")
            broken += 1

print(f"{checked} relative links checked, {broken} broken")
raise SystemExit(int(broken > 0))
PY
