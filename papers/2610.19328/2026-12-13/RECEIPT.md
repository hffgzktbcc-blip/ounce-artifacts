# Receipt: JWST TTV survey of 37 exoplanets (ExoEcho III)

`receipt_id`: `2610.19328-2026-12-13`
Written to the v0.1 schema ([Assay `schema/receipt-v0.md`](https://github.com/hffgzktbcc-blip/assay/blob/main/schema/receipt-v0.md)).
It is a map for investigation, not a verdict; nothing in it is final.

## Identity

| Field | Value |
| --- | --- |
| `paper` | Y. Wu et al., "ExoEcho: Exoplanet Ephemerides Change Observations. III. A JWST Survey for Transit Timing Variations of 37 Exoplanets", 2026, arXiv [2610.19328](https://arxiv.org/abs/2610.19328), ApJS |
| `license` | paper CC BY 4.0; code and data deposit MIT (GitHub `bluecloud135/TTV_JWST_paper` v0.1 and Zenodo [10.5281/zenodo.20586450](https://doi.org/10.5281/zenodo.20586450), license verified via the Zenodo API on 2026-12-13); JWST light curves MAST 10.17909/rbtk-qd03 (not downloaded, license not checked) |
| `created` | 2026-12-13T11:00+02:00 (Africa/Johannesburg), revised after outside review rounds |
| `agent` | SubQ Savant 1.4 Free, OpenCode harness |
| `inputs` | `repo/` (`source_url` https://github.com/bluecloud135/TTV_JWST_paper, `retrieved` 2026-12-12) at commit `e628cc3978b3c237932b3e0a7b890768a285554e` (2026-10-13), only `TTV/` used - this pins all timing CSVs under `repo/TTV/timings/`, `timings0/`, `timings1/`, `timings2/`, `timings3/`; `paper-tables/table4.csv` `41e63f195f461bb71072fa198b8075f255c1a0cd812b9bed4072c17c21315e0f`; `paper-tables/table5.csv` `45adb5bec07b147ae72dca80ef66ede441e9f1074b78262c1eba891899138077`; `paper-tables/table6.csv` `90e5f5a2d94fc6eab55fc4b87afe400b0258b6017156498d00a17f5d4feffbbd` - Tables 4-6 extracted from the arXiv HTML (`source_url` https://arxiv.org/abs/2610.19328, `retrieved` 2026-12-12) and pinned |
| `code` | `check.py` `256dc8de08b9965521319bddef7b2a44b0f6a61bfdb800cf00ea2efd8b8a55d0`; output `check-output.txt` `2f06f202d0686f2cdff72eb513aa3bb4975725722e7fe8e325ecb88017aca870` |
| `environment` | Apple M3, macOS 26.6.2, Python 3.14.7, numpy 2.5.5, scipy 1.18.1; `.venv-t5` freeze sha256 `2de2297f04b9f8b4eb82a51be4d8bbb2c619597e505fccebeec0dc076864a373` (67 packages) |
| `hardware_reference` | Apple M3 (real chip; no emulation involved) |
| `rerun_command` | native: `python3 check.py` in the paper-check folder (Assay `checks/paper-2610.19328/`), Python environment as pinned in `environment` above; emulated: none (T1 not attempted - this is a paper check, there is no binary) |

Missing pins (stated, not hidden): the Zenodo archive `bluecloud135/TTV_JWST_paper-v0.1.zip` (2741770783 bytes, md5 `38c755af040b4b98d41746edb4422871`) was not downloaded; the repo clone is used instead. The JWST light curves were not downloaded or re-reduced.

Machine block (T1): not applicable - T1 `not_attempted`, no native/emulated pair exists for this check.

## The claim under test

- `hypothesis`: the ephemerides, period-change and sinusoidal TTV parameters published in Tables 4-6 come out of the released per-planet timing tables under the paper's stated linear / quadratic / sine models.
- `null`: the published parameters cannot be recovered from the released timing tables with those models within the pre-registered tolerances.

| id | statement | where_in_paper | pre_registered_tolerance | paper_value | observed_value | estimand | uncertainty | multiple_testing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 84 JWST transit times of 37 planets | Sec. II, Table 3 | exact | 84 / 37 | 84 / 37, counted in `repo/TTV/timings/` (84 also in `timings0/` and `timings1/`, 32 in `timings2/`, 33 in `timings3/`) | count | none | none |
| C2 | linear ephemerides | Table 4 | N exact; t0 and P within max(3 combined sigma, half last printed digit) | 34 rows | 34/34 PASS | t0, P | combined | 34 row-level |
| C3 | HATS-6 b long-term trend | Table 5 | value within max(0.5 paper sigma, 0.01 ms/yr) AND Pdot/sigma > 3 AND dBIC > 10 | +230.5 +- 46.8 ms/yr, 4.93 sigma, dBIC 20.83 | +230.93 +- 47.02 ms/yr, 4.91 sigma, dBIC 20.98 | Pdot | fit | 1 |
| C4 | HAT-P-18 b sine amplitude (All) | Table 6 | amplitude within max(0.5 paper sigma, 0.1 s) AND A/sigma > 3 | 92.9 +- 13.7 s, 6.77 sigma | 100.81 +- 11.32 s, 8.91 sigma; diff 7.91 s > tol 6.85 s | A | fit | 1 |
| C5 | HAT-P-18 b quadratic is dataset-dependent | Table 5, Sec. IV.4.2 | both values within C3 tolerance, and they differ | All 81.4 +- 19.5; No ground 168.5 +- 30.9 ms/yr | 81.77 +- 19.53; 168.34 +- 30.76 ms/yr; differ by 86.6 ms/yr (~2.4 sigma on naive uncorrelated errors) | Pdot | fit | 2 |
| C6 | WASP-19 b sine signal is not robust | Table 6, Sec. IV.4.3 (section confirmed in the arXiv HTML contents) | amplitude within max(0.5 sigma, 0.1 s); "not robust" checked via amplitude vs median timing error | 12.9 +- 3.4 s, 3.77 sigma | 15.90 +- 2.70 s, 5.88 sigma; diff 3.00 s > tol 1.70 s; A/median ground error = 0.37 | A | fit | 1 |
| C7 | HD 189733 b sine amplitude (No ground) | Table 6 | amplitude within max(0.5 sigma, 0.1 s) | 2.3 +- 0.4 s, 6.01 sigma | 3.43 +- 0.60 s, 5.74 sigma; diff 1.13 s > tol 0.20 s | A | fit | 1 |
| C8 | WASP-121 b: prior positive Pdot not confirmed | Sec. IV.4.6 | qualitative no-detection + quoted numbers | prior claim 15.1 +- 0.8 ms/yr; no detection; BIC 31.86 vs 34.64 | Pdot +1.79 +- 1.45 ms/yr (1.24 sigma); BIC 31.86 vs 34.64 | Pdot | fit | 1 |

`method_recorded`: the paper fits cumulative linear / quadratic / sine models (Eqs. 2, 4, 6, implemented in `TTV/modelsAdvanced.py`) with dynesty nested sampling and quotes posterior medians.
`method_deviations`: (1) we refit with weighted least squares (`scipy.optimize.least_squares`) instead of dynesty, so our numbers are optima, not posterior medians; (2) the paper's Gaussian prior on (t0, P) is replaced by wider hard boxes - the prior was evaluated post hoc, not included in the fit objective; the largest penalty at any of our optima is 0.051 in chi2 (C5a), so including it would not have moved any optimum materially; (3) dataset mapping All=`timings1/`, No ground=`timings2/`, Only own=`timings3/` - Table 4 N matches `timings1/` for 34/34 planets and the timing rows agree with the released `posterior_data.csv` (see Limits for the precision); the initial assumption All=`timings/` gives N exact only 17/34 and is recorded in the output as `C2_INITIAL`; (4) C6's pass/fail in the code also required A/sigma > 3 and did not include the qualitative term - neither can change the FAIL, which the amplitude test already causes.

## Evidence tiers

| Claim | T1 execution replay | T2 numerical reproduction | T3 robustness | T4 independent data | T5 prospective prediction |
| --- | --- | --- | --- | --- | --- |
| C1 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C2 | not_attempted | match (34/34) | not_attempted | not_attempted | not_attempted |
| C3 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C4 | not_attempted | mismatch | could_not_check | not_attempted | not_attempted |
| C5 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C6 | not_attempted | mismatch | could_not_check | not_attempted | not_attempted |
| C7 | not_attempted | mismatch | could_not_check | not_attempted | not_attempted |
| C8 | not_attempted | match | not_attempted | not_attempted | not_attempted |

Tier overall: T2 `failed` as a whole - five of eight claims match (C1, C2, C3, C5, C8) and three mismatch (C4, C6, C7) under the registered rule, with the per-claim detail above. T1, T3, T4, T5 `not_attempted`: no emulated binary, no systematic robustness sweep, no independent data, no prospective prediction.

Supporting checks (not claims): dataset identity - 34/34 planets, 1039 timing rows, T_mid agree to the released CSV's 5-decimal printing precision (|dT_mid| <= 5e-6 d ~ 0.43 s), Uncertainty and Epoch equal exactly; BIC at the paper's own parameters - max |diff| 0.76 over 8 rows (no threshold was pre-registered for this support check; the output's PASS label at an ad-hoc < 1.0 is not carried into this receipt).

## Verdicts

- C1 `numbers_reproduced` - sample counts match exactly.
- C2 `numbers_reproduced` - all 34 ephemerides within the registered tolerance.
- C3 `numbers_reproduced` - Pdot, significance and dBIC all within the registered rule.
- C4 `discrepancy_found` (L1) - amplitude 7.91 s above the paper's median, tolerance 6.85 s.
- C5 `numbers_reproduced` - both configurations reproduce within the C3 rule; the "they differ" half is descriptive only: 86.6 ms/yr apart, ~2.4 sigma on naive uncorrelated errors, and the two fits share timings, so even that is approximate; no difference test was pre-registered (L6).
- C6 `discrepancy_found` (L2) - amplitude 3.00 s above the paper's median, tolerance 1.70 s. One of the paper's three stated reasons for "not robust" is reproduced (amplitude 0.37x the 43 s median ground error; paper: ~30%); the periodogram and dataset-dependence reasons were not tested.
- C7 `discrepancy_found` (L3) - amplitude 1.13 s above the paper's median, tolerance 0.20 s.
- C8 `numbers_reproduced` - no significant Pdot, BIC matches the quoted 31.86 / 34.64.

## Leads

- id: L1
  claim: C4
  tier: T2
  what: HAT-P-18 b sine amplitude; our LSQ optimum 100.81 +- 11.32 s vs the paper's median 92.9 +- 13.7 s
  numbers: our A is at percentile 73 of the paper's released chain (16/50/84 = 85.09/92.91/106.63 s); best chi2 in the chain 9.49 at A=100.56 s, ours 9.49 - the same likelihood minimum
  where: `paper-tables/table6.csv` HAT-P-18 b All; `repo/TTV` posteriors
  next: fit the same released timing tables with a posterior sampler (dynesty with the paper's priors, or MCMC) and compare median to median under a newly pre-registered tolerance; the released chain stays a diagnostic, not a test
  state: open
- id: L2
  claim: C6
  tier: T2
  what: WASP-19 b sine amplitude; ours 15.90 +- 2.70 s vs median 12.9 +- 3.4 s
  numbers: our A at percentile 81 of the chain (11.02/12.86/16.27 s); chain min chi2 106.47 vs ours 106.43
  where: `paper-tables/table6.csv` WASP-19 b All
  next: same sampler-based median-vs-median comparison as L1; also check whether the paper's "not robust" verdict is independent of the amplitude value (it is, per the median-error ratio)
  state: open
- id: L3
  claim: C7
  tier: T2
  what: HD 189733 b sine amplitude; ours 3.43 +- 0.60 s vs median 2.3 +- 0.4 s
  numbers: our A at percentile 91 of the chain (1.89/2.26/2.63 s); chain min chi2 28.21 at A=2.95 s vs ours 26.65
  where: `paper-tables/table6.csv` HD 189733 b No ground
  next: same sampler-based comparison; the chain's best chi2 is 1.6 above ours, which the released chain does not explain - sampling discreteness is one candidate, untested
  state: open
- id: L4
  claim: none (extra Table 6 row, not a registered claim)
  tier: T2
  what: our global LSQ finds a second mode at Pttv = 1.98 epochs, chi2 561.00 vs 577.59 at the paper's mode
  numbers: paper-seeded local refinement gives A=74.54 +- 8.48 s at Pttv 43.02 (within tolerance of the paper's 70.6 +- 10.4); the global optimum is 21.26 s away, outside tolerance
  where: `paper-tables/table6.csv` HAT-P-26 b All
  next: check aliasing with the observing window; a mode-aware comparison needs its own pre-registration
  state: open
- id: L5
  claim: dataset identity
  tier: T2
  what: the initial mapping All=`timings/` is wrong; All=`timings1/`
  numbers: N exact 17/34 with `timings/` vs 34/34 with `timings1/`; 1039 timing rows agree with the released `posterior_data.csv` to its printing precision
  where: `repo/TTV/timings*/`
  next: none - resolved by the released data
  state: closed
- id: L6
  claim: C5
  tier: T2
  what: the pre-registered "and they differ" half was never formally tested; the code passes C5 when both values reproduce
  numbers: 86.6 ms/yr apart, ~2.4 sigma on naive uncorrelated errors; the fits share timings, so the true covariance is not accounted for
  where: `check.py` C5 check; `paper-tables/table5.csv`
  next: pre-register a difference test that accounts for the shared timings (e.g. a joint fit with a dataset indicator), then run it
  state: open

## Negative control

- `perturbation`: HAT-P-18 b, one JWST timing (row 15, uncertainty 1.97e-05 d) shifted by +0.01 d in memory, refit.
- `expected_flip`: the C2 row that passed flips to fail.
- `observed`: t0 diff +3.30e-07 d (tol 3.32e-04) before, -8.20e-03 d (tol 3.32e-04) after; P diff +2.45e-05 d (tol 4.85e-07).
- `passed`: true.

## Limits

- `not_checked`: T1 (no emulated binary), T3 (no systematic method sweep; only a paper-seeded local refinement was tried on the sine rows), T4 (no independent data), T5 (no prospective prediction); the JWST light curves were not re-reduced.
- `assumptions`: the dataset mapping All=`timings1/` etc. (validated for All; No ground and Only own are used for C5b, C6, C7, C8 and rest on the README's successive filtering stages, N matching and C8's BIC reproducing exactly); the paper quotes posterior medians while we report optima.
- The pre-registration assumed the tolerances would absorb the estimator difference; they do not - the offsets are +0.58, +0.88 and +2.82 of the paper's quoted 1 sigma (tolerances exceeded by 1.2x, 1.8x and 5.6x), all the same sign. For C4 and C6 the released chain reaches the same likelihood minimum as our optimum (9.49 vs 9.49; 106.47 vs 106.43), so estimator placement explains the mismatch. For C7 the chain's best chi2 is 1.56 above ours, so the cause is not established (L3). The registered rule failed for all three and they are reported as FAIL, not relaxed.
- HAT-P-26 b All has a second likelihood mode that the paper's posterior does not contain; that row is an extra check, not a claim.
- `review`: outside review 1 (general subagent on DeepSeek V4.1 Flash) - three rounds, CHANGES REQUIRED three times, signed off 2026-12-13; `2610.19328-REVIEW1.md`, `2610.19328-REVIEW1-signoff.md`, `2610.19328-REVIEW1-signoff2.md`, `2610.19328-REVIEW1-signoff3.md` in this folder. Item 18 declined: the locator is confirmed in the arXiv HTML TOC.
- The paper's sine candidate criterion (Sec. IV.3) is DeltaBIC > 10 AND A/sigma > 3; the registered C4/C6/C7 rules carry the amplitude tolerance (and A/sigma > 3 only for C4) and no DeltaBIC term - a pre-registration gap, recorded here so it is visible.
