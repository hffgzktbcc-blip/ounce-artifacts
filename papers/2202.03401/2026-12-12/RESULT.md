# XO-3 b — single-sector TESS check vs Ivshina & Winn (2022)

Paper ephemeris used: P = 3.191524 d, T0 = 2454178.58918 BJD_TDB,
sigma_P = 1e-6 d, sigma_T0 = 0.00071 d.

## Data

- MAST search `XO-3`: the suggested TIC 185483304 returned 0 rows;
  MAST resolves XO-3 to TIC 8400842. SPOC light curves exist for
  Sectors 19, 59, 73, 86.
- Used: **Sector 19, SPOC, 120 s cadence** (first SPOC product).
- PDCSAP_FLUX, NaNs removed: **16,787 points**.
  BTJD span 1816.089–1841.075. Fit window (±0.6 d around the chosen
  transit): 864 points.

## Fit

- Flattened light curve (lightkurve `flatten`) + Astropy BoxLeastSquares
  as a sanity check only: P ≈ 3.1924 d, duration 0.12 d
  (grid/single-sector precision, not used for timing).
- Trapezoid fit (scipy `least_squares`, linear local baseline) to the
  unflattened, median-normalised PDCSAP flux around one transit:

  - Fitted mid-transit: **2458825.447338 ± 0.000372 BJD_TDB**
    (BTJD 1825.447338; ±32 s from the Jacobian covariance, white-noise
    assumption — treat as rough).
  - Depth 0.00784, total duration T14 = 0.1222 d, ingress τ = 0.0203 d,
    residual RMS 0.00077 in the fit window.

## Comparison for cycle n = 1456

- Predicted: T0 + 1456·P = **2458825.448124 BJD_TDB**
  ± 0.001620 d (±140 s, from sqrt(sigma_T0² + (n·sigma_P)²);
  paper T0–P covariance neglected).
- Difference (fitted − predicted): **−0.000786 d = −67.9 s**
- Combined uncertainty: 0.001662 d = 143.6 s → **−0.47σ**

## What this does and does not show

Does show: one raw TESS Sector 19 transit time is consistent with the
2022 ephemeris extrapolated ~1456 cycles, well within the combined
uncertainty (dominated by the extrapolated paper error).

Does not show: an independent period measurement (single transit;
the BLS period is coarse), any TTV test, or correctness at later
epochs. A trapezoid is not a limb-darkened transit model and the
timing error ignores correlated noise, so the −0.47σ figure is a
rough consistency check, not a precision ephemeris test.

## Files

- `fit_xo3.py` — search, download, BLS sanity check, trapezoid fit
- `result.json`, `fit_result.csv` — fitted/predicted times, errors, diff
- `fit_window.csv` — BTJD + normalised PDCSAP flux in the fit window
- `debug_search.py`, `run*.log` — search diagnostics / run logs
