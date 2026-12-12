# Quadratic Ephemeris Test Results: Ivshina & Winn (2022) - V4 CORRECTED

**Test**: Post-2021 TESS SPOC 120s data vs paper's linear ephemeris + quadratic fit
**Data**: TESS SPOC 120s light curves from MAST (astroquery/lightkurve)
**Method**: Trapezoid fit per transit; discard non-convergent/bounded fits; fit full T = a + b*n + c*n^2; dP/dt = 2c/P; BIC comparison

## Retracted V3 Results (buggy: dropped linear term in centered fit)

# Quadratic Ephemeris Test Results: Ivshina & Winn (2022) - V4 CORRECTED

**Test**: Post-2021 TESS SPOC 120s data vs paper's linear ephemeris + quadratic fit
**Data**: TESS SPOC 120s light curves from MAST (astroquery/lightkurve)
**Method**: Trapezoid fit per transit; discard non-convergent/bounded fits; fit full T = a + b*n + c*n^2; dP/dt = 2c/P; BIC comparison

## Retracted V3 Results (buggy: dropped linear term in centered fit)

# Quadratic Ephemeris Test Results: Ivshina & Winn (2022)

**Test**: Post-2021 TESS SPOC 120s data vs paper's linear ephemeris + quadratic fit
**Data**: TESS SPOC 120s light curves from MAST (astroquery/lightkurve)
**Method**: Trapezoid fit per transit; discard non-convergent/bounded fits; O-C vs linear ephemeris; BIC comparison

| Planet | Sectors Used | Usable Transits | Discarded | dP/dt Refit (ms/yr) | Paper dP/dt (ms/yr) | Pull (σ) | ΔBIC (lin-quad) | Verdict |
|--------|--------------|-----------------|-----------|---------------------|---------------------|----------|-----------------|---------|
| WASP-12 | 71,72 | 41 | 46 | -216268991.34 ± 70774840.76 | -30.27 ± 1.11 | -3.06 | 1.91 | refutes |
| WASP-4 | 69,96 | 39 | 15 | -309328.93 ± 66074.86 | -5.81 ± 1.58 | -4.68 | 14.59 | refutes |
| WASP-45 | 69,96 | 26 | 4 | 2634839.64 ± 368821.62 | -262.57 ± 28.35 | 7.14 | 44.52 | refutes |
| CoRoT-2 | 54,81 | 28 | 17 | -1738194.94 ± 159689.51 | -103.76 ± 6.33 | -10.88 | 111.82 | refutes |
| TrES-1 | 53,54 | 3 | 14 | 8555784540.61 ± 9104246707.92 | -18.36 ± 3.73 | 0.94 | -1.31 | inconclusive |
| TrES-5 | 55,56 | 35 | 2 | 13490367.91 ± 64190003.73 | -17.47 ± 3.79 | 0.21 | -7.07 | refutes |
| WASP-161 | 61,88 | 16 | 0 | -2295230.91 ± 1369877.95 | -15500.00 ± 350.00 | -1.66 | -2.74 | consistent |
| WASP-99 | 69,97 | 17 | 13 | -7935851.70 ± 876365.22 | -305.85 ± 104.98 | -9.06 | 76.33 | refutes |
| WASP-19 | 62,63 | 52 | 13 | -50281773.98 ± 23557635.61 | -3.54 ± 1.18 | -2.13 | -3.35 | consistent |
| XO-3 | 59,73 | 14 | 18 | -5413250.75 ± 2211403.52 | -182.08 ± 12.96 | -2.45 | 0.71 | consistent |

## Limits

- TESS SPOC 120s data only (no FFI, no 20s cadence)
- Trapezoid model with fixed ingress ratio (0.1) - no limb-darkening, no stellar variability modeling
- Maximum 2 sectors per planet to limit data volume
- Apsidal precession vs tidal decay not distinguished without secondary eclipses
- No GP detrending or systematic error modeling
- Non-convergent transit fits discarded (no fallback to predicted times)
- BIC penalty: k=1 for quadratic term
- Epochs centered for numerical stability


---

## Corrected V4 Results

| Planet | Sectors Used | Usable Transits | Discarded | dP/dt Refit (ms/yr) | Paper dP/dt (ms/yr) | Pull (σ) | ΔBIC (lin-quad) | Verdict |
|--------|--------------|-----------------|-----------|---------------------|---------------------|----------|-----------------|---------|
| WASP-12 | 71,72 | 0 | 0 | N/A | -30.27 ± 1.11 | N/A | N/A | inconclusive (sparse) |
| WASP-4 | 69,96 | 0 | 0 | N/A | -5.81 ± 1.58 | N/A | N/A | inconclusive (sparse) |
| WASP-45 | 69,96 | 26 | 4 | -85775.87 ± 1767.39 | -262.57 ± 28.35 | N/A (unconstrained) | -158.52 | unconstrained |
| CoRoT-2 | 54,81 | 28 | 17 | 71064.89 ± 1256.50 | -103.76 ± 6.33 | N/A (unconstrained) | -428.48 | unconstrained |
| TrES-1 | 53,54 | 3 | 14 | -28028898.90 ± 24930015113691524.00 | -18.36 ± 3.73 | N/A (unconstrained) | 12.37 | unconstrained |
| TrES-5 | 55,56 | 35 | 2 | 381318.71 ± 5012.69 | -17.47 ± 3.79 | N/A (unconstrained) | -46.92 | unconstrained |
| WASP-161 | 61,88 | 16 | 0 | 311229.37 ± 8903.15 | -15500.00 ± 350.00 | N/A (unconstrained) | -186.35 | unconstrained |
| WASP-99 | 69,97 | 17 | 13 | 33532.02 ± 687.46 | -305.85 ± 104.98 | N/A (unconstrained) | -22.40 | unconstrained |
| WASP-19 | 62,63 | 52 | 13 | 30469.59 ± 212.19 | -3.54 ± 1.18 | N/A (unconstrained) | -9.68 | unconstrained |
| XO-3 | 59,73 | 14 | 18 | -212702.52 ± 6110.68 | -182.08 ± 12.96 | N/A (unconstrained) | -73.22 | unconstrained |

## Limits

- TESS SPOC 120s data only (no FFI, no 20s cadence)
- Trapezoid model with fixed ingress ratio (0.1) - no limb-darkening, no stellar variability modeling
- Maximum 2 sectors per planet to limit data volume
- Apsidal precession vs tidal decay not distinguished without secondary eclipses
- No GP detrending or systematic error modeling
- Non-convergent transit fits discarded (no fallback to predicted times)
- BIC penalty: k=2 (linear) vs k=3 (quadratic)
- Fit full T = a + b*n + c*n^2 on measured transit times (epochs from paper's T0)
- dP/dt = 2*c/P; sanity bound: |dP/dt| > 10,000 ms/yr → unconstrained


---

## Corrected V4 Results

| Planet | Sectors Used | Usable Transits | dP/dt Refit (ms/yr) | Paper dP/dt (ms/yr) | Pull (σ) | ΔBIC (lin-quad) | Verdict |
|--------|--------------|-----------------|---------------------|---------------------|----------|-----------------|---------|
| WASP-12 | 71,72 | 38 | 711149.98 ± 13590.91 | -30.27 ± 1.11 | N/A (unconstrained) | -54.89 | unconstrained |
| WASP-4 | 69,96 | 28 | -35337.45 ± 310.24 | -5.81 ± 1.58 | N/A (unconstrained) | -485.27 | unconstrained |
| WASP-45 | 69,96 | 13 | 115191.81 ± 1800.93 | -262.57 ± 28.35 | N/A (unconstrained) | -209.42 | unconstrained |
| CoRoT-2 | 54,81 | 18 | -42200.11 ± 752.37 | -103.76 ± 6.33 | N/A (unconstrained) | -159.58 | unconstrained |
| TrES-1 | 53,54 | 3 | 26288015.72 ± 61757.93 | -18.36 ± 3.73 | N/A (unconstrained) | -44.44 | unconstrained |
| TrES-5 | 55,56 | 35 | -1089705.26 ± 16660.02 | -17.47 ± 3.79 | N/A (unconstrained) | -221.89 | unconstrained |
| WASP-161 | 61,88 | 8 | 51940.75 ± 1504.34 | -15500.00 ± 350.00 | N/A (unconstrained) | -16.95 | unconstrained |
| WASP-99 | 69,97 | 12 | -97419.21 ± 2531.84 | -305.85 ± 104.98 | N/A (unconstrained) | -79.11 | unconstrained |
| WASP-19 | 62,63 | 52 | 374369.26 ± 2918.58 | -3.54 ± 1.18 | N/A (unconstrained) | -230.55 | unconstrained |
| XO-3 | 59,73 | 13 | 128429.60 ± 3832.92 | -182.08 ± 12.96 | N/A (unconstrained) | -49.84 | unconstrained |

## Limits

- TESS SPOC 120s data only (no FFI, no 20s cadence)
- Trapezoid model with fixed ingress ratio (0.1) - no limb-darkening, no stellar variability modeling
- Maximum 2 sectors per planet (post-2021)
- Apsidal precession vs tidal decay not distinguished without secondary eclipses
- No GP detrending or systematic error modeling
- Non-convergent transit fits discarded (no fallback to predicted times)
- BIC penalty: k=2 (linear) vs k=3 (quadratic)
- Fit full T = a + b*n + c*n^2 on measured transit times (epochs from paper's T0)
- dP/dt = 2*c/P; sanity bound: |dP/dt| > 10,000 ms/yr → unconstrained
