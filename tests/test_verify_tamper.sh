#!/bin/sh
# Tamper regression tests for verify.sh: edits to a top-level file, a file
# under scripts/, a file under .github/, and verify.sh itself must each make
# ./verify.sh fail. Each case runs on a scratch copy in a temp dir; the real
# tree is only read. Expected hashes are the real sha256 lines in this repo's
# root MANIFEST.txt (made with sha256sum from the real files), not invented
# values. Usage: tests/test_verify_tamper.sh [repo-root]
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
  out=$(cd "$scratch" && ./verify.sh 2>&1)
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

expect_pass "restored clean scratch copy"

echo "tamper tests: $passed passed, $failed failed"
[ "$failed" -eq 0 ]
