#!/bin/sh
# Tamper regression tests for verify.sh. Distinct tampering classes covered:
#   1. an edited artifact file (top-level, under scripts/, under .github/)
#   2. an edited verify.sh (caught by the hash pinned in README.md)
#   3. a deleted artifact file
#   4. a deleted manifest (a sub-folder one and the root one)
#   5. an added untracked file (top-level and inside an artifact folder)
#   6. a malformed hash in a manifest line
# Each case runs on a scratch copy in a temp dir; the real tree is only read.
# Expected hashes are the real sha256 lines in this repo's MANIFEST.txt files
# (made with sha256sum from the real files), not invented values.
# Usage: tests/test_verify_tamper.sh [repo-root]
set -u
passed=0
failed=0

src=${1:-}
if [ -z "$src" ]; then
  src=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd) || {
    echo "FAIL setup: cannot find repo root from $0"
    exit 1
  }
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/verify-tamper.XXXXXX") || exit 1
trap 'rm -rf "$tmp"' 0
scratch="$tmp/tree"
mkdir -p "$scratch" || exit 1
if ! (cd "$src" && tar cf - --exclude=.git .) > "$tmp/tree.tar"; then
  echo "FAIL setup: cannot copy $src"
  exit 1
fi
if ! (cd "$scratch" && tar xf "$tmp/tree.tar"); then
  echo "FAIL setup: cannot unpack scratch copy"
  exit 1
fi

expect_pass() {
  out=$(cd "$scratch" && PATH="${2:-$PATH}" ./verify.sh 2>&1)
  rc=$?
  if [ "$rc" -eq 0 ]; then
    passed=$((passed + 1))
    echo "PASS $1: exit 0: $out"
  else
    failed=$((failed + 1))
    echo "FAIL $1: expected exit 0, got exit $rc:"
    echo "$out"
  fi
}

expect_fail() {
  out=$(cd "$scratch" && ./verify.sh 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ] && printf '%s\n' "$out" | grep -Fq "$2"; then
    passed=$((passed + 1))
    echo "PASS $1: exit $rc with expected message"
  else
    failed=$((failed + 1))
    echo "FAIL $1: expected non-zero exit with message '$2', got exit $rc:"
    echo "$out"
  fi
}

tamper() {
  printf '\n# tamper\n' >> "$scratch/$1"
}

restore() {
  cp "$src/$1" "$scratch/$1" || {
    echo "FAIL setup: cannot restore $1"
    exit 1
  }
}

expect_pass "baseline clean scratch copy"

# Exercise both hash implementations on the same complete archive, with a
# restricted PATH so the fallback cannot accidentally use sha256sum.
for tool in sha256sum shasum; do
  hashbin="$tmp/path-$tool"
  mkdir "$hashbin" || exit 1
  for t in sh find dirname awk cut; do
    ln -s "$(command -v "$t")" "$hashbin/$t" || exit 1
  done
  if command -v "$tool" >/dev/null 2>&1; then
    ln -s "$(command -v "$tool")" "$hashbin/$tool" || exit 1
    expect_pass "archive with only $tool" "$hashbin"
  else
    echo "SKIP archive with only $tool: not installed"
  fi
done

nohash="$tmp/path-nohash"
mkdir "$nohash" || exit 1
out=$(cd "$scratch" && PATH="$nohash" ./verify.sh 2>&1)
rc=$?
if [ "$rc" -eq 1 ] && [ "$out" = "ERROR: need sha256sum or shasum" ]; then
  passed=$((passed + 1))
  echo "PASS no hash tool: exit 1 with one clear message"
else
  failed=$((failed + 1))
  echo "FAIL no hash tool: exit $rc: $out"
fi

tamper SITEMAP.md
expect_fail "top-level file edit (SITEMAP.md)" "MISMATCH ./SITEMAP.md"
restore SITEMAP.md

tamper scripts/check_sitemap.sh
expect_fail "scripts/ file edit (scripts/check_sitemap.sh)" "MISMATCH ./scripts/check_sitemap.sh"
restore scripts/check_sitemap.sh

tamper .github/workflows/verify.yml
expect_fail ".github/ file edit (.github/workflows/verify.yml)" "MISMATCH ./.github/workflows/verify.yml"
restore .github/workflows/verify.yml

tamper verify.sh
expect_fail "verify.sh edit (pinned hash in README.md)" "does not match the hash pinned in README.md"
restore verify.sh

rm "$scratch/papers/2202.03401/2026-12-09/table4.csv"
expect_fail "deleted artifact file (papers/2202.03401/2026-12-09/table4.csv)" "MISSING ./papers/2202.03401/2026-12-09/table4.csv"
restore papers/2202.03401/2026-12-09/table4.csv

rm "$scratch/papers/2202.03401/2026-12-09/MANIFEST.txt"
expect_fail "deleted sub-folder manifest (papers/2202.03401/2026-12-09)" "UNLISTED papers/2202.03401/2026-12-09/RECEIPT.md"
restore papers/2202.03401/2026-12-09/MANIFEST.txt

rm "$scratch/MANIFEST.txt"
expect_fail "deleted root manifest" "NO MANIFEST covering README.md"
restore MANIFEST.txt

: > "$scratch/EXTRA.txt"
expect_fail "added untracked top-level file (EXTRA.txt)" "UNLISTED EXTRA.txt"
rm "$scratch/EXTRA.txt"

: > "$scratch/papers/EXTRA.txt"
expect_fail "added untracked file in an artifact folder (papers/EXTRA.txt)" "UNLISTED papers/EXTRA.txt"
rm "$scratch/papers/EXTRA.txt"

sed '1s/^[0-9a-f]*/zz/' "$scratch/probes/MANIFEST.txt" > "$scratch/probes/MANIFEST.txt.tmp" &&
  mv "$scratch/probes/MANIFEST.txt.tmp" "$scratch/probes/MANIFEST.txt"
expect_fail "malformed hash in a manifest line (probes/MANIFEST.txt)" "MALFORMED ./probes/MANIFEST.txt:1:"
restore probes/MANIFEST.txt

expect_pass "restored clean scratch copy"

echo "tamper tests: $passed passed, $failed failed"
[ "$failed" -eq 0 ]
