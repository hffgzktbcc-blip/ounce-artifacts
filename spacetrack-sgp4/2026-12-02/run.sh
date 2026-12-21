#!/usr/bin/env bash
# End-to-end rerun of spacetrack-sgp4/2026-12-02 over the archived spacetrack-tles.tle.
# Never calls spacetrack_fetch.sh or re-downloads Space-Track data.
#
# Required:
#   ZIG=/path/to/zig-0.17.1
#   OUNCE_CORE=/path/to/ounce-core   (release build with --features native-jit; 61904a5 for local runs, 0b58f11 for ARM run)
#   OUNCE_CORE_REPO=/path/to/ounce-core-checkout (for docs/verify/bigtech/sgp4_drv.cpp and scripts/verify/sgp4_ulp.py)
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
TLE="$HERE/spacetrack-tles.tle"
EXPECTED_TLE_SHA256="dca6f900fd0501eb9fc0d769ce9d848d1320ffcd84af571f7515b831fe97b4cb"
EXPECTED_OUT_SHA256="530a725b7f1198bc24f4733e1040dc9e933f5caf2b065c1332d0766d35f9d26b"
SGP4_PIN="b915de601a4af0a9c1c61c54efaafb168ba3defb"

sha256() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | cut -d' ' -f1
  else
    shasum -a 256 "$1" | cut -d' ' -f1
  fi
}

[ "$(sha256 "$TLE")" = "$EXPECTED_TLE_SHA256" ] || {
  echo "archived spacetrack-tles.tle sha256 mismatch" >&2
  exit 1
}

ZIG=${ZIG:?set ZIG to a Zig 0.17.1 binary}
OC=${OUNCE_CORE:?set OUNCE_CORE to an ounce-core binary built with --features native-jit}
OC_REPO=${OUNCE_CORE_REPO:?set OUNCE_CORE_REPO to an ounce-core checkout (61904a5 or 0b58f11)}
"$ZIG" version | grep -qx '0.17.1' || { echo "ZIG must be 0.17.1" >&2; exit 2; }
[ -x "$OC" ] || { echo "ounce-core not executable at $OC" >&2; exit 2; }
[ -f "$OC_REPO/docs/verify/bigtech/sgp4_drv.cpp" ] || { echo "missing sgp4_drv.cpp in $OC_REPO" >&2; exit 2; }

WORK=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/spacetrack-sgp4.XXXXXX")}
KEEP=${KEEP:-0}
trap 'if [ "$KEEP" = "0" ]; then rm -rf "$WORK"; fi' EXIT

git init -q "$WORK/sgp4"
git -C "$WORK/sgp4" fetch -q --depth 1 https://github.com/dnwrnr/sgp4 "$SGP4_PIN"
git -C "$WORK/sgp4" checkout -q FETCH_HEAD
[ "$(git -C "$WORK/sgp4" rev-parse HEAD)" = "$SGP4_PIN" ]

S="$WORK/sgp4/libsgp4"
SRC=$(ls "$S"/*.cpp | grep -v CsvTleLoader)
DRV="$OC_REPO/docs/verify/bigtech/sgp4_drv.cpp"

"$ZIG" c++ -target aarch64-linux-musl -static -no-pie -O2 -std=c++17 -I"$S" "$DRV" $SRC -o "$WORK/sgp4_O2"
"$ZIG" c++ -target aarch64-linux-musl -static -no-pie -O3 -mcpu=apple_m1 -std=c++17 -I"$S" "$DRV" $SRC -o "$WORK/sgp4_O3"

for bin in sgp4_O2 sgp4_O3; do
  for cpu in interpreter tier3 tier4; do
    out="$WORK/out.$bin.$cpu.txt"
    "$OC" run-elf "$WORK/$bin" --cpu="$cpu" --max-insns=400000000000 --stdin="$TLE" > "$out"
    got=$(sha256 "$out")
    [ "$got" = "$EXPECTED_OUT_SHA256" ] || {
      echo "$bin $cpu sha256 mismatch: $got != $EXPECTED_OUT_SHA256" >&2
      exit 1
    }
  done
done

GUEST="$WORK/out.sgp4_O2.interpreter.txt"
if [ "$(uname -m)" = "x86_64" ] && [ -f "$OC_REPO/scripts/verify/sgp4_ulp.py" ]; then
  "$ZIG" c++ -target x86_64-linux-musl -static -O2 -std=c++17 -I"$S" "$DRV" $SRC -o "$WORK/sgp4_x86musl"
  "$WORK/sgp4_x86musl" < "$TLE" > "$WORK/ref.x86musl.txt"
  python3 "$OC_REPO/scripts/verify/sgp4_ulp.py" "$WORK/ref.x86musl.txt" "$GUEST" > "$WORK/ulp_vs_x86musl.txt"
fi

python3 "$HERE/cross_vallado.py" "$TLE" "$GUEST" > "$WORK/cross_vallado.txt"
python3 "$HERE/residuals.py" "$TLE" "$WORK/residuals" > "$WORK/residuals_summary.txt"
echo "completed: 6 engine runs matched $EXPECTED_OUT_SHA256; cross_vallado.py and residuals.py wrote outputs to $WORK (cross-check outputs not compared with archived files)"
