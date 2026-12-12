# Machine Check 2: lightkurve detrend stage, ounce-core vs native ARM64

Date: 2026-12-12 (UTC). Host: macOS arm64 (Apple Silicon). Docker reference runs ARM64 natively.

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
- Docker images: `ubuntu:24.04` = `ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391`;
  native image `machine-check-2-native:latest` built with venv

## Commands

Native reference (real ARM chip, same rootfs contents, same guest paths):

```
docker build --platform linux/arm64 -t machine-check-2-native -f Dockerfile.native .
docker run --rm --platform linux/arm64 machine-check-2-native > native.out 2> native.err
```

Emulator (killed after ~2h wall time, budget not exhausted):

```
PYTHONPATH=/venv/lib/python3.12/site-packages nohup \
  /Users/nathanaelgovender/Projects/ounce-core/target/release/ounce-core \
  run-elf rootfs/usr/bin/python3.12 --root=rootfs --deterministic \
  --max-insns=500000000000 --inherit-env -- \
  /work/lk_guest.py /work/data/tess2019331140908-s0019-0000000008400842-0164-s_lc.fits \
  > emu.out 2> emu.err &
```

## Native result (exit 0, ~10s wall time)

native.out sha256: `c349a8378fbdc92367b9577d94a663a659b295aad4b9d39f558bb0d72a458ceb`

```
Reading /work/data/tess2019331140908-s0019-0000000008400842-0164-s_lc.fits
Loaded: <class 'lightkurve.lightcurve.TessLightCurve'>
PDCSAP points after NaN removal: 16787
Time span BTJD 1816.08903 .. 1841.07496
Flatten window_length=721, polyorder=2, break_tolerance=5
Wrote 16787 rows to /work/flattened_output.csv
CSV sha256: 0151b3b390409052af89961a2a40e076f70baeb8eac96021a47026674ee640cf
flat_t range: 1816.089026 .. 1841.074957
flat_y range: 0.989355 .. 1.004614
flat_y median: 0.999970
flat_y std: 0.001431
flat_y mean: 0.999816
```

## Emulator result (killed after ~2h wall time)

- Engine: Tier-3
- CPU time: ~22 min (instructions ~35-40B estimated, syscalls ongoing)
- Budget 5e11 not hit
- emu.err (partial):
  ```
  [run-elf] guest asked for epoll; it is not supported, epoll_create1 returned ENOSYS
  [run-elf] guest tried to start a process (clone flags 0x4111); fork is not supported, clone returned ENOSYS
  /venv/lib/python3.12/site-packages/joblib/_multiprocessing_helpers.py:44: UserWarning: [Errno 30] Read-only file system.  joblib will operate in serial mode
  /venv/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed...
  ```
- emu.out (partial, only first line emitted):
  ```
  Reading /work/data/tess2019331140908-s0019-0000000008400842-0164-s_lc.fits
  ```
- Process killed at ~2h wall time per hard stop rule. Flatten operation (savgol_filter via scipy.signal) did not complete.

## Verdict

**Incomplete — emulator did not finish within 2h wall time.** The lightkurve `flatten()` call (which invokes `scipy.signal.savgol_filter` on 16,787 points) is computationally heavy and the Tier-3 interpreter has not completed it after ~22 min CPU time / ~2h wall time. Native ARM completes in ~10s.

- `cmp native.out emu.out`: **mismatch** (emu.out truncated to 1 line)
- Native sha256: `c349a8378fbdc92367b9577d94a663a659b295aad4b9d39f558bb0d72a458ceb`
- Emu sha256 (partial): `4a6f8e3d...` (first line only)

## Limits

- Binary provenance only as good as hashes/version recorded above.
- ounce-core engines share one decoder: engine agreement is regression evidence only.
- This is one engine run vs one native-chip run of one script; not a general compatibility claim.
- The `flatten()` workload (savgol filter on 16.8k points with window 721, polyorder 2) is a stress test for the interpreter; Tier-4 JIT might complete faster but was not tested here.
- Docker bind-mount of the rootfs failed on macOS, so the native run used an image built with `COPY rootfs /` (identical file contents and guest paths).