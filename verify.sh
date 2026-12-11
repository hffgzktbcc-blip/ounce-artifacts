#!/bin/sh
# Check every `<sha256>  <file>` line in each folder's MANIFEST.txt against the file on disk.
# Lines with a space inside the name are output-hash records, not files, and are skipped.
# Hash-like fields that are not 64 lowercase hex characters are reported as malformed.
# Exits 1 on a malformed hash, a mismatch, or a missing file. Run from the repository root.
fail=0; files=0
for m in $(git ls-files '*MANIFEST.txt'); do
  d=$(dirname "$m")
  line=0
  while read -r h f; do
    line=$((line+1))
    case "$f" in *' '*|"") continue ;; esac
    case "$h" in *[!0-9A-Fa-f]*|"") continue ;; esac
    [ ${#h} -ge 32 ] || continue
    case "$h" in
      *[!0-9a-f]*) echo "MALFORMED $m:$line"; fail=1; continue ;;
    esac
    if [ ${#h} -ne 64 ]; then echo "MALFORMED $m:$line"; fail=1; continue; fi
    if [ ! -f "$d/$f" ]; then echo "MISSING $d/$f"; fail=1; continue; fi
    got=$(sha256sum "$d/$f" | cut -d' ' -f1)
    if [ "$got" != "$h" ]; then echo "MISMATCH $d/$f"; fail=1; else files=$((files+1)); fi
  done < "$m"
done
echo "verified $files files"
exit $fail
