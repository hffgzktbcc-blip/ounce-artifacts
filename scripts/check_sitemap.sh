#!/bin/sh
# Fail if any dated evidence folder with a MANIFEST.txt is missing from SITEMAP.md or README.md.
set -eu

fail=0
count=0

for m in $(find . -path './.git' -prune -o -name 'MANIFEST.txt' -print | sort); do
  dir=${m#./}
  dir=${dir%/MANIFEST.txt}
  base=$(basename "$dir")
  case "$base" in
    [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*)
      count=$((count + 1))
      if ! grep -Fq "$dir/" SITEMAP.md; then
        echo "MISSING from SITEMAP.md: $dir/"
        fail=1
      fi
      if ! grep -Fq "$dir/" README.md; then
        echo "MISSING from README.md: $dir/"
        fail=1
      fi
      ;;
  esac
done

echo "checked $count dated evidence folders"
exit "$fail"
