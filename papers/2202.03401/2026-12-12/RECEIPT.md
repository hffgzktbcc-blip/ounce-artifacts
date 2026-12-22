# Receipt: XO-3 b raw TESS transit vs Ivshina & Winn (2022) (12 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Matched.** The same trapezoid fit (`fit_guest.py`, stdlib csv + numpy/scipy) ran inside ounce-core on the Ubuntu 24.04 arm64 rootfs and under Docker arm64 on the real chip: byte-identical output, `native.out` and `emu.out` both sha256 `083340871a22beabac47b7d75a49c7566161ca6b1daeb27cfc0b076d4d668898`, all 11 output lines exact. ounce-core v1.0.1 (binary sha256 `148d3880...`), Tier-3, 6,453,923,966 instructions, 22,538 syscalls, exit 0. epoll_create1 and clone (fork) returned ENOSYS and the guest fell back gracefully. One engine, one script, one run per side: regression evidence only. |
| **Science Check, single transit** | **Consistent, weak.** Fitted mid-transit 2458825.447338 +/- 0.000372 BJD_TDB (+/-32 s, Jacobian, white-noise assumption); predicted at cycle n = 1456: 2458825.448124 +/- 0.001620 (+/-140 s propagated); difference -67.9 s; combined uncertainty 143.6 s, so -0.47 sigma. |
| **Science Check, period** | **Independent fit agrees.** A multi-sector fit of 24 TESS transits (Sectors 19, 59, 73), excluding four fallback rows after the correction in `multi-sector/CORRECTION.md`: P = 3.191525361 +/- 0.000003836 d (+1.4 sigma from the paper), O-C RMS 303 s, chi2/dof 0.51 over 20 transits, no TTV evidence. The first fit, with the fallbacks, reported 7.1 paper sigma and chi2/dof 5.05. |

Data: MAST search XO-3 resolves to TIC 8400842 (the suggested TIC 185483304 returned 0 rows); Sector 19 SPOC 120 s PDCSAP, 16,787 points after removing NaNs, 864 in the +/-0.6 d fit window. What it does not show: an independent period measurement from a single transit, TTVs, or correctness at later epochs; the trapezoid is not a limb-darkened model, the timing error ignores correlated noise, and the paper's T0-P covariance is neglected.

## Rerun it

- Date: 2026-12-12 (archive date; the folder records no timezone).
- Runner commit: `3fb4908d3c963bccec738d5e5c9f84d8eb140441` (git HEAD in machine-check/MACHINE-CHECK.md: the checkout the sha256-pinned binary came from; the binary itself is pinned by sha256, not by commit. PROVENANCE.md does not record one).
- Environment: Apple M3 with Docker arm64; Ubuntu 24.04 arm64 guest rootfs; host uv environment with astroquery, lightkurve, astropy, scipy and pandas.
- Not rerunnable as one command: the fit needs network access to MAST (PROVENANCE.md); the machine check's binary is pinned by sha256 in machine-check/MACHINE-CHECK.md.

## Limits of this check

- One transit for the timing comparison; correlated noise is ignored and the paper's T0-P covariance is neglected.
- The machine check is one script on one engine.
- The multi-sector fit depends on the fallback exclusion documented in the correction.
- Not independently reviewed.
