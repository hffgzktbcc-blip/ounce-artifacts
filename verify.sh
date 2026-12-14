#!/bin/sh
# Check every `<sha256>  <file>` line in each folder's MANIFEST.txt against the file on disk, and that
# every file under a manifest's folder is listed by a manifest at or above it (so an extra file,
# or a deleted manifest line, cannot go unnoticed).
# Lines with a space inside the name are output-hash records, not files, and are skipped.
# A hash that is not 64 lowercase hex characters is reported as malformed, never skipped; the message
# names the manifest line, the bad value, the file, and the command to regenerate the hash.
# Exits 1 on a malformed hash, a mismatch, a missing or unlisted file, or zero verified files.
# Run from the repository or extracted archive root.
fail=0; files=0
# An extracted archive may itself be inside another checkout.
if [ -e .git ] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  manifests=$(
    git -c core.quotepath=false ls-files '*MANIFEST.txt'
    git -c core.quotepath=false ls-files --others --exclude-standard '*MANIFEST.txt'
  ) || exit 1
  paths=$(git -c core.quotepath=false ls-files --cached --others --exclude-standard) || exit 1
else
  manifests=$(find . -path './.git' -prune -o -type f -name '*MANIFEST.txt' -print) || exit 1
  paths=$(find . -path './.git' -prune -o \( -type f -o -type l \) -print) || exit 1
fi

while IFS= read -r m; do
  [ -n "$m" ] || continue
  d=$(dirname "$m")
  line=0
  while read -r h f; do
    line=$((line+1))
    case "$f" in *' '*|"") continue ;; esac
    bad=
    case "$h" in *[!0-9a-f]*) bad="contains a character that is not lowercase hex" ;; esac
    if [ ${#h} -ne 64 ]; then
      bad="${bad:+$bad and }has ${#h} characters instead of 64"
    fi
    if [ -n "$bad" ]; then
      echo "MALFORMED $m:$line: malformed hash '$h' for '$f' $bad; expected exactly 64 lowercase hex characters in '<hash>  <file>'. Fix the line with the output of: sha256sum '$d/$f'"
      fail=1; continue
    fi
    if [ ! -f "$d/$f" ]; then echo "MISSING $d/$f"; fail=1; continue; fi
    got=$(sha256sum "$d/$f" | cut -d' ' -f1)
    if [ "$got" != "$h" ]; then echo "MISMATCH $d/$f"; fail=1; else files=$((files+1)); fi
  done < "$m"
done <<EOF
$manifests
EOF
if [ "$files" -eq 0 ]; then
  echo "ERROR: No files were verified." >&2
  exit 1
fi

# Every file inside a manifest-covered tree must be listed somewhere in that tree.
while IFS= read -r f; do
  f=${f#./}
  case "$f" in *MANIFEST.txt) continue ;; esac
  case "$f" in scripts/*|.github/*) continue ;; esac
  case "$f" in */*) ;; *) continue ;; esac
  dir=$(dirname "$f")
  anc=$dir
  has=0; covered=0
  while :; do
    if [ -f "$anc/MANIFEST.txt" ]; then
      has=1
      rel=$f
      [ "$anc" = "." ] || rel=${f#"$anc"/}
      if awk -v want="$rel" 'NF == 2 && $1 ~ /^[0-9a-f]+$/ && $2 == want { found = 1 } END { exit !found }' "$anc/MANIFEST.txt"; then
        covered=1
        break
      fi
    fi
    [ "$anc" = "." ] && break
    anc=$(dirname "$anc")
  done
  if [ $has -eq 0 ]; then echo "NO MANIFEST covering $f (add one at $dir or above)"; fail=1
  elif [ $covered -eq 0 ]; then echo "UNLISTED $f"; fail=1; fi
done <<EOF
$paths
EOF
echo "verified $files files"
exit $fail
