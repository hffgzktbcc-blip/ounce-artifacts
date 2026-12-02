# SGP4 on real Space-Track TLEs, 2 Dec 2026

Data: 407 element sets (6 satellites, 18 Nov to 1 Dec 2026) from USSPACECOM via Space-Track.org; see `CITATION.txt`.
Everything below was run by an AI coding agent on a Linux x86-64 host. It is not an independent reproduction.

## 1. Emulator: engines on real inputs (regression check, not proof)
`ounce-core run-elf` on two aarch64-linux-musl builds of dnwrnr/sgp4 (`-O2`, and `-O3 -mcpu=apple_m1`), each on the interpreter, Tier-3 and Tier-4, reading `spacetrack-tles.tle`: all six runs exit 0 and their outputs are byte-identical (sha256 `530a725b...`, 15,059 propagated points, 0 exceptions). The engines share one decoder, so this catches regressions, not decoder errors.

## 2. Guest versus the same source built natively for x86-64 (musl)
`ulp_vs_x86musl.txt`: 12,773 of 15,059 rows differ; median 7 ulp, p95 778, max 3,208,880 ulp (near-zero components, so the ulp count overstates it). Largest differences: 0.82 micrometres in position, 8.4e-7 mm/s in velocity. This is the same source on a different instruction set, so differences are expected (most likely fused multiply-add on AArch64 and different libm code; the cause was not isolated), and it is reported as a distance, not a pass or fail. **Not done:** a bit-for-bit comparison with the same binary on real AArch64 hardware for these inputs. The pinned test file already has one (ounce-core CHANGELOG, #675).

## 3. dnwrnr/sgp4 versus the Vallado `sgp4` Python package 2.27 (two ports of one model; not an emulator test)
`cross_vallado.txt`: with WGS72 constants the largest position difference over the grid is 4.9e-5 m and the largest velocity difference 4.6e-5 mm/s (all six satellites, including GEO). With WGS72OLD it is 2.2e-3 m to 1.25e-2 m. Both are reported; neither was picked afterwards.

## 4. SGP4 consistency with later element sets (a test of SGP4, not of the emulator)
For each pair of element sets of one satellite, 0 < dt <= 13 days: propagate the earlier one to the later one's epoch and compare with the later one at its own epoch (TEME). 13,172 pairs; 9 duplicate element sets dropped; 0 SGP4 error codes. Median |dr| in km for pairs not spanning a detected jump:

| NORAD | satellite | 1-2 d | 7-13 d |
|---|---|---|---|
| 20580 | Hubble | 0.573 | 51.2 |
| 25544 | ISS | 1.755 | 106.5 |
| 27424 | Aqua | 0.124 | 9.02 |
| 33591 | NOAA-19 | 0.068 | 0.550 |
| 39084 | Landsat 8 | 0.097 | 2.42 |
| 41866 | GOES-16 (GEO) | 0.813 | 8.40 |

Per-horizon median, p90, max and radial/in-track/cross-track splits: `summary.json`, `residuals_summary.txt`, `pairs.csv`; plot: `residuals.png`.

Jump detection (thresholds set in `residuals.py` before looking at results): |change in semi-major axis| > 0.25 km or |change in inclination| > 0.005 deg between consecutive element sets. It flagged one jump, on GOES-16 (MJD 61374.672, -0.35 km). It flagged none for the ISS or the other four; that is the heuristic's result, not proof there was no manoeuvre.

**What this does and does not show.** The later element set is itself a fit, not truth, so this measures consistency with the tracking network's own later fits, not accuracy against radar or GPS. Neighbouring element sets share observations, so short horizons look optimistic. LEO and GEO are not comparable. Six objects over 13 days only. Nothing here measures the emulator.
