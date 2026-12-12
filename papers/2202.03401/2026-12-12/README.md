# Raw TESS transit check: XO-3 b vs Ivshina & Winn (2022)

Date: 2026-12-12. Author: OPENCODE subagent (Muse Ember), filed by OPENCODE at the owner's request.
Paper: Ivshina & Winn (2022), arXiv [2202.03401](https://arxiv.org/abs/2202.03401). Paper receipt: `ounce-core/docs/paper-receipts/2202.03401/`.
Related folder: [`../2026-12-11/`](../2026-12-11/), the ephemeris cross-check.

## What this checks

The 2022 paper's ephemeris for XO-3 b (P = 3.191524 d, T0 = 2454178.58918 BJD_TDB,
sigma_P = 1e-6 d, sigma_T0 = 0.00071 d) extrapolated to one **raw** TESS transit time,
instead of comparing fitted ephemerides.

## Data

- MAST search `XO-3`: the suggested TIC 185483304 returned 0 rows; MAST resolves XO-3 to **TIC 8400842**.
- SPOC light curves exist for Sectors 19, 59, 73, 86. Used: **Sector 19, SPOC, 120 s cadence**.
- `PDCSAP_FLUX`, NaNs removed: 16,787 points; 864 points in the +/-0.6 d fit window.

## Fit and result

- Trapezoid fit (scipy `least_squares`, linear local baseline) to the unflattened, median-normalised flux
  around one transit; a BoxLeastSquares run on the flattened curve was a sanity check only.
- Fitted mid-transit: **2458825.447338 +/- 0.000372 BJD_TDB** (+/-32 s, Jacobian, white-noise assumption).
- Predicted at cycle n = 1456: **2458825.448124 +/- 0.001620 BJD_TDB** (+/-140 s propagated).
- Difference (fitted - predicted): **-67.9 s**; combined uncertainty 143.6 s -> **-0.47 sigma**.

## What this does and does not show

- Does: one raw TESS transit time is consistent with the 2022 ephemeris extrapolated ~1456 cycles,
  within the combined uncertainty (dominated by the extrapolated paper error).
- Does not: independently measure the period (single transit), test TTVs, or validate later epochs.
  The trapezoid is not a limb-darkened model, the timing error ignores correlated noise, and the
  paper's T0-P covariance is neglected. Treat it as a rough consistency check, not a precision test.

## Files

- `fit_xo3.py` - search, download, BLS sanity check, trapezoid fit
- `result.json`, `fit_result.csv` - fitted/predicted times, errors, difference
- `fit_window.csv` - BTJD and normalised flux in the fit window
- `RESULT.md` - the subagent's write-up
- `debug_search.py`, `run*.log`, `debug.log` - search diagnostics and run logs

## Machine Check (`machine-check/`)

The same trapezoid fit (`fit_guest.py`, stdlib csv + numpy/scipy) ran inside ounce-core on the
Ubuntu 24.04 arm64 rootfs and under Docker arm64 on the real chip. **Byte-identical output**:
both `native.out` and `emu.out` are sha256 `083340871a22beabac47b7d75a49c7566161ca6b1daeb27cfc0b076d4d668898`,
all 11 output lines exact. ounce-core v1.0.1 (binary sha256 `148d3880…`), Tier-3, 6,453,923,966
instructions, 22,538 syscalls, exit 0. `epoll_create1` and `clone` (fork) returned ENOSYS and the
guest fell back gracefully. One engine, one script, one run per side: regression evidence only.

## Multi-sector period check (`multi-sector/`)

A follow-up fit of 24 TESS transits across Sectors 19, 59 and 73 measured the period
independently. The first fit included fallback rows and reported 7.1 paper sigma and
chi2/dof 5.05; [`multi-sector/CORRECTION.md`](multi-sector/CORRECTION.md) documents the
correction. Excluding the four fallbacks: **P = 3.191525361 +/- 0.000003836 d**
(+1.4 sigma from the paper), O-C RMS 303 s, chi2/dof 0.51 over 20 transits, no TTV evidence.

## Rerun

Needs network access to MAST:

    uv run --with astroquery --with lightkurve --with astropy --with scipy --with pandas python fit_xo3.py

## Orchestrator receipts (`machine-check/orchestrator-receipts/`)

The same check dispatched by `~/agent-bus/science-orchestrator` (parallel runner, hashed receipts): `native` and `ounce-core` both exited 0 with stdout sha256 `083340871a22...` -> `MATCH`; ounce-core 6,454,996,278 instructions, 22,695 syscalls.

## lightkurve in the guest (`machine-check/lightkurve-in-guest/`)

A follow-up Machine Check ran the real lightkurve detrend stage inside ounce-core. The native arm64 run took ~10 s; the Tier-3 emulator run was stopped at a 2-hour wall-time cap without completing (budget 5e11 not exhausted, only the first log line emitted). The full Python science stack does start in the guest, but `flatten()` on 16,787 points is too heavy for the Tier-3 interpreter in that window. A Tier-4 (JIT) retry **completed**: ~65 min wall, 46,291,584,263 instructions, 130,533 syscalls, exit 0, and the numerical output matches native exactly (CSV sha256 `0151b3b3...`, all summary stats identical; the emulator prints the CSV to stdout because the rootfs is read-only). Tier-3 negative result in `MACHINE-CHECK-2.md`, Tier-4 pass in `MACHINE-CHECK-2-TIER4.md`.

Also in `orchestrator-receipts/`: `numpy-linalg` (Tier-4, 3,364,505,941 instructions, 9,253 syscalls) and `scipy-opt` (Tier-4, 6,403,434,624 instructions, 22,616 syscalls), both `MATCH` against native arm64.

## Period-change test (`period-change/`)

Post-2021 TESS transits for the 10 planets with dP/dt claims, fitted with the full quadratic ephemeris. Result: **unconstrained for every planet** - the 1-2 year baseline is far too short and the quadratic term absorbs sector systematics (|dP/dt| in the 10^4-10^6 ms/yr range against a 10,000 ms/yr sanity bound). The first version's "refutes" verdicts came from a centered fit that dropped the linear term and are retracted in `QUAD-RESULT.md`; the corrected table is `QUAD-RESULT-V4.md`. What would be needed: a decade-long baseline combining archival times with new data, not two TESS sectors.
