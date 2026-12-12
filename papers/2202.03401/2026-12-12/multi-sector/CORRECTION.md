# Correction to the multi-sector period fit

The original `RESULT.md` fit (kept below as filed) included 4 rows where the trapezoid fit
had failed and the script fell back to `T0_fit = T0_pred` with a sentinel `T0_err = 0.001`
(rows n = 1453, 1457, 1461 in Sector 19 and n = 1918 in Sector 73; see `analyze_tess.py`,
`T0_err = 0.001  # fallback`). Those rows are not measurements and carry the paper's own
prediction into the fit, so the period fit was partly circular.

Recomputed by OPENCODE from `transit_times.csv`, weighted least squares on the 20 real
transits only:

| Quantity | Original (with fallbacks) | Corrected |
| --- | --- | --- |
| P | 3.191531 +/- 0.000004 d | **3.191525361 +/- 0.000003836 d** |
| Difference from paper (3.191524 +/- 0.000001) | +7.1 paper sigma | **+1.4 paper sigma** |
| O-C RMS | 575.6 s | **303.3 s** |
| Max abs O-C | 1339.1 s | **879.0 s** |
| chi2/dof | 5.05 | **0.51** over 20 transits |

Conclusion: after removing the fallbacks the independent TESS period agrees with the 2022
claim within the paper's own error, the residuals are consistent with the per-transit errors,
and there is no TTV evidence. The earlier "possible TTVs at ~2.2 sigma" and the 7 sigma period
tension were artifacts of the fallback rows. Limits stay: trapezoid fits, Jacobian errors,
detrending systematics not modelled, and a single telescope (TESS).
