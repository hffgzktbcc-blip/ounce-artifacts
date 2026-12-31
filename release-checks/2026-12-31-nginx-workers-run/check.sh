#!/bin/sh
# Checks tier3.log and tier4.log: both downloads are the file made by `seq 2000`, and every request was answered.
cd "$(dirname "$0")" || exit 1
want="$(seq 2000 | sha256sum)"
for f in tier3.log tier4.log; do
  if grep -q 'rc=0' "$f" && grep -qx 'hello from nginx' "$f" && [ "$(grep -cxF "$want" "$f")" = 2 ] &&
    grep -qx 30 "$f" && grep -qx 33 "$f"; then
    echo "$f ok"
  else
    echo "$f FAILED"
    exit 1
  fi
done
