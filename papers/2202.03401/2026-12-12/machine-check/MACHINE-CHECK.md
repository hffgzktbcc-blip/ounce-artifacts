# Machine Check: trapezoid least-squares fit, ounce-core vs native ARM64

Date: 2026-12-12 (UTC). Host: macOS arm64 (Apple Silicon). Docker reference runs ARM64 natively.

## Provenance

- ounce-core: `/Users/nathanaelgovender/Projects/ounce-core/target/release/ounce-core`
  - `--version`: OUNCE-CORE v1.0.1, ARMv8.5-A AArch64 (PAC+BTI), native-jit (Tier-4) enabled
  - sha256: `148d3880d08a3090bb3f7a8e060ea67dbb4f72f87ffd1a428a029086f9a27ad8`
  - git HEAD: `3fb4908d3c963bccec738d5e5c9f84d8eb140441`
  - Used read-only; nothing in the repo was rebuilt or edited.
- Guest rootfs: `paper2-rootfs-20261209-2145.tar.gz` (Ubuntu 24.04 arm64, python3.12, numpy, scipy)
  - extracted `du -sh`: 629M
- Input `fit_window.csv`: 864 data rows, header `btjd,pdcsap_flux_norm`
  - sha256: `cfdf87241e904d4f5f021e98f95b48eff3cd5dbc56e63d039854703ea32db10d`
- `fit_guest.py` (stdlib csv + hashlib, numpy, scipy.optimize.least_squares only)
  - sha256: `00371af7609ec59a18acc06f3faa83b97fa35aa24309d4bbf355af93d2b82c29`
  - Same trapezoid model, bounds and tolerances as `fit_xo3.py` (xtol=ftol=1e-12); fixed initial
    guess `p0=[pred_btjd,0.008,0.14,0.02,1.0,0.0]` with `pred_btjd = 2454178.58918 + 1456*3.191524 - 2457000.0`
    (paper ephemeris, cycle n=1456, the only cycle in the window). No randomness.
- Docker images: `ubuntu:24.04` = `ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391`;
  derived `machine-check:latest` image id `sha256:90e4a61bb42737ababb4b730f96f2042864d6ec4600ecae5eb25a302a47134b3`.

## Commands

Native reference (real ARM chip, same rootfs contents, same guest paths):

```
# macOS Docker Desktop could not bind-mount this rootfs (only partial content appeared),
# so the rootfs was copied into an image instead: same files, same absolute paths.
# Dockerfile: FROM ubuntu:24.04 / COPY rootfs / / WORKDIR /work /
#   CMD ["/usr/bin/python3.12","-I","/work/fit_guest.py","/work/fit_window.csv"]
docker build --platform linux/arm64 -t machine-check .
docker run --rm --platform linux/arm64 machine-check > native.out 2> native.err
```

Emulator:

```
ounce-core run-elf rootfs/usr/bin/python3.12 --root=rootfs --deterministic \
  --max-insns=200000000000 -- -I /work/fit_guest.py /work/fit_window.csv > emu.out 2> emu.err
```

## Native result (exit 0, empty stderr)

native.out sha256: `083340871a22beabac47b7d75a49c7566161ca6b1daeb27cfc0b076d4d668898`

```
input_rows=864
input_sha256=cfdf87241e904d4f5f021e98f95b48eff3cd5dbc56e63d039854703ea32db10d
t0_btjd=1.82544733760899612e+03
t0_err=3.72054451943933475e-04
depth=7.83626580202060989e-03
t14=1.22151747586784445e-01
tau=2.03375945651399978e-02
base=9.99997897841261918e-01
slope=-4.39289188993357952e-04
rms=7.65407873413941390e-04
chi2=5.06173719759021000e-04
```

## Emulator result

Exit 0. emu.err (complete):

```
[run-elf] guest asked for epoll; it is not supported, epoll_create1 returned ENOSYS
[run-elf] guest tried to start a process (clone flags 0x4111); fork is not supported, clone returned ENOSYS
[run-elf] engine=Tier-3 instructions=6453923966 syscalls=22538
```

- Engine: Tier-3; instructions: 6,453,923,966; syscalls: 22,538 (limit 200,000,000,000 not hit).
- Two unsupported features were reported by the emulator and handled by the guest:
  `epoll_create1` -> ENOSYS and `clone` (flags 0x4111, fork) -> ENOSYS. Neither changed the output.
- emu.out sha256: `083340871a22beabac47b7d75a49c7566161ca6b1daeb27cfc0b076d4d668898`

## Verdict

`cmp native.out emu.out`: **byte-identical** (both sha256 `083340871a22beabac47b7d75a49c7566161ca6b1daeb27cfc0b076d4d668898`).
All 11 output lines match exactly, including full-precision fitted parameters, rms, chi2,
row count and input hash. Wall time for the whole check: ~15 minutes (budget 90).

## Limits

- Binary provenance is only as good as the hashes/version recorded above.
- ounce-core engines share one decoder: engine agreement is regression evidence only.
- This is one engine run vs one native-chip run of one script; not a general compatibility claim.
- Docker bind-mount of the rootfs failed on macOS, so the native run used an image built with
  `COPY rootfs /` (identical file contents and guest paths; staged via /tmp for Docker access).
