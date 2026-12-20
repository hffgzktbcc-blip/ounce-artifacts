#!/bin/sh
# Check relative links in tracked Markdown files. Zero third-party
# dependencies: POSIX shell plus system python3 standard library only.
set -eu
python3 "$(dirname -- "$0")/check_links.py" "$@"
