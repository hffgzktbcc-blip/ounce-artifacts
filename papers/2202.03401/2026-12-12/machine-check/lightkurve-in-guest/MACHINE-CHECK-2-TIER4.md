# Machine Check 2 Tier-4: lightkurve detrend stage, ounce-core Tier-4 (JIT) vs native ARM64

Date: 2026-12-12 (UTC). Host: macOS arm64 (Apple Silicon).

## Provenance

- ounce-core: `/Users/nathanaelgovender/Projects/ounce-core/target/release/ounce-core`
  - `--version`: OUNCE-CORE v1.0.1, ARMv8.5-A AArch64 (PAC+BTI), native-jit (Tier-4) enabled
  - sha256: `148d3880d08a3090bb3f7a8e060ea67dbb4f72f87ffd1a428a029086f9a27ad8`
  - git HEAD: `3fb4908d3c963bccec738d5e5c9f84d8eb140441`
  - Used read-only; nothing in the repo was rebuilt or edited.
- Guest rootfs: `paper2-rootfs-20261209-2145.tar.gz` (Ubuntu 24.04 arm64, python3.12, numpy, scipy)
  - extracted `du -sh`: 629M
  - lightkurve + deps installed into venv via `pip install lightkurve` inside Docker arm64 build
  - venv site-packages copied to rootfs `/lib/python3/dist-packages` for emulator access
- Input FITS: Sector 19 SPOC 120s light curve for XO-3 (TIC 8400842)
  - file: `tess2019331140908-s0019-0000000008400842-0164-s_lc.fits` (cached from MAST, no download)
- `lk_guest.py` (stdlib + hashlib, numpy, lightkurve)
  - Reads FITS, removes NaNs, median-normalizes, flattens with `window_length=721, polyorder=2, break_tolerance=5`
  - Writes CSV to stdout (btjd,flux_norm), prints sha256 + summary stats
  - Forces `MPLBACKEND=Agg`, `MPLCONFIGDIR=/tmp/matplotlib`, no network
- Package versions (from Docker arm64 native build):
  - lightkurve 2.6.0, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, pandas 2.3.3, matplotlib 3.11.2

## Command

```
PYTHONPATH=/venv/lib/python3.12/site-packages nohup \
  /Users/nathanaelgovender/Projects/ounce-core/target/release/ounce-core \
  run-elf rootfs/usr/bin/python3.12 --root=rootfs --deterministic \
  --max-insns=500000000000 --inherit-env --cpu=tier4 -- \
  /work/lk_guest.py /work/data/tess2019331140908-s0019-0000000008400842-0164-s_lc.fits \
  > emu4.out 2> emu4.err &
```

## Result (completed)

- Engine: Tier-4 (JIT)
- Wall time: ~65 minutes (started ~14:37, finished ~15:42)
- Instructions executed: 46,291,584,263
- Syscalls: 130,533
- Exit code: 0

### Output comparison

| Item | native.out | emu4.out | Match |
|------|-----------|----------|-------|
| CSV sha256 | 0151b3b390409052af89961a2a40e076f70baeb8eac96021a47026674ee640cf | 0151b3b390409052af89961a2a40e076f70baeb8eac96021a47026674ee640cf | ✓ |
| flat_t range | 1816.089026 .. 1841.074957 | 1816.089026 .. 1841.074957 | ✓ |
| flat_y range | 0.989355 .. 1.004614 | 0.989355 .. 1.004614 | ✓ |
| flat_y median | 0.999970 | 0.999970 | ✓ |
| flat_y std | 0.001431 | 0.001431 | ✓ |
| flat_y mean | 0.999816 | 0.999816 | ✓ |

- `cmp native.out emu4.out`: **differs at line 6** — native writes CSV to file and prints "Wrote 16787 rows to /work/flattened_output.csv"; emulator (rootfs read-only) prints CSV to stdout. All computed values identical.
- Native sha256: `c349a8378fbdc92367b9577d94a663a659b295aad4b9d39f558bb0d72a458ceb`
- Emu4 sha256: `90e7fe6352171dbea2c16ff61b59d603087772523845cfdba5a7ee114e47185f`

## Verdict

**Completed — Tier-4 JIT finished within wall-time cap.** The lightkurve `flatten()` operation (savgol_filter on 16,787 points, window 721, polyorder 2) completed in ~65 min wall time at 46.3B instructions. All numerical outputs (CSV sha256, summary statistics) match the native ARM64 run byte-for-byte. The only output difference is the file-vs-stdout CSV routing due to read-only rootfs in the emulator.

## Limits

- Binary provenance only as good as hashes/version recorded above.
- ounce-core engines share one decoder: engine agreement is regression evidence only.
- This is one engine run vs one native-chip run of one script; not a general compatibility claim.
- The `flatten()` workload (savgol filter on 16.8k points with window 721, polyorder 2) is a stress test for the interpreter; Tier-4 JIT completed ~2× faster than Tier-3's partial progress (~22 min CPU / ~2h wall) but still ~400× slower than native ARM64 (~10s).
- Docker bind-mount of the rootfs failed on macOS, so the native run used an image built with `COPY rootfs /` (identical file contents and guest paths).