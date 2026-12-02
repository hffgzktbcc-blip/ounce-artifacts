#!/bin/sh
# Check every `<sha256>  <file>` line in each folder's MANIFEST.txt against the file on disk.
# Lines with a space inside the name are output-hash records, not files, and are skipped.
# Exits 1 on a mismatch or a missing file. Run from the repository root.
fail=0; files=0
for m in $(git ls-files '*MANIFEST.txt'); do
  d=$(dirname "$m")
  while read -r h f; do
    case "$h" in *[!0-9a-f]*|"") continue ;; esac
    [ ${#h} -eq 64 ] || continue
    case "$f" in *' '*|"") continue ;; esac
    if [ ! -f "$d/$f" ]; then echo "MISSING $d/$f"; fail=1; continue; fi
    got=$(sha256sum "$d/$f" | cut -d' ' -f1)
    if [ "$got" != "$h" ]; then echo "MISMATCH $d/$f"; fail=1; else files=$((files+1)); fi
  done < "$m"
done
echo "verified $files files"
exit $fail
