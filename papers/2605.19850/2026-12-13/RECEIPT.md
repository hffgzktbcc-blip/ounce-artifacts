# Receipt: How long can you trust a Starlink TLE?

`receipt_id`: `2605.19850-2026-12-13`
Written to the v0.1 schema ([Assay `schema/receipt-v0.md`](https://github.com/hffgzktbcc-blip/assay/blob/main/schema/receipt-v0.md)).
It is a map for investigation, not a verdict; nothing in it is final.

## Identity

| Field | Value |
| --- | --- |
| `paper` | D. Jankovic, "How long can you trust a Starlink TLE? An empirical comparison of SGP4 and high-fidelity propagation against operator-updated truth across a megaconstellation", 2026, arXiv [2605.19850](https://arxiv.org/abs/2605.19850), astro-ph.EP |
| `license` | paper CC BY 4.0; code MIT (GitHub `astro-tools/paper-tle-divergence-atlas`); data deposit MIT (Zenodo [10.5281/zenodo.20370326](https://doi.org/10.5281/zenodo.20370326), concept 10.5281/zenodo.20277028) |
| `created` | 2026-12-13T12:30+02:00 (Africa/Johannesburg) |
| `inputs` | `bundle.zip` 13,287,717 bytes `4f0f613d3ce3516864d5ea5c56c678628ec9bd1d4a1aff03143a2f045d6c82c4` md5 `76bd0e23901eecaade928fd6feac4705` (verified), source_url https://zenodo.org/api/records/20370326/files/bundle.zip/content, retrieved 2026-12-13. Inside it: `all_runs.parquet` `efc09cbb278274768356955462e1c1291871cdc839e6f2f8dfe6b9d4793c2563`; `all_runs_cda_low.parquet` `8911d7a911e1a6e32788a87d59e206ddcddc1330a1296f7ea1e62ce5fcca26d3`; `all_runs_cda_high.parquet` `a62b3deff9e646363baaeda3513b895fbdb7322ca7835755c9d8b7e4de4480f4`; `all_runs_maneuver_augment.parquet` `11b0163cedcb8276ed7f05b706a6a394d610356bcf5dd1eb3757e89de930b3f6`; `tles_cache_50m.parquet` `20e60c1aae8edbac9a91e2fe9e799243964af01bdf32ebeb89d736f717821483`; `tles_cache_200m.parquet` `a0fb66d6f2beb0f46ba715bdd96a16635257b9e824dbbea735c2270f1d2a2318`; `_truth_floor.parquet` `8fe87f87378d982178435e4450bfd8cf1dc17058b56c8cf5c349ce5b84b30350` (read by the script's pin block, not used in any fit); `cda_sensitivity_summary.json` `8df870164a4b22a5a8adabf29692b67cd452765bab2dab0c253fbba6843c683a`; `maneuver_threshold_summary.json` `740f82c43d5b3681a41a80c41c40f9a4a35407c6c7eb5c952a342cebad9299c1`; `h3_regression.json` `7b8c3e198645f791e82df54419790bdc0644457f34c4449a4378ceb684da8332`; `propagator_wins.json` `5459b31b93dfdd9076d614ef3cb2bc81e2bcaffef2c356d673267c6e53c8ac32`. `repo/` GitHub clone, source_url https://github.com/astro-tools/paper-tle-divergence-atlas, retrieved 2026-12-13, commit `9f19e84e0183d34985cdd61e137d878d9444f780`. `paper.html` `6fe635bdcd6ac1269c4c5c2e6e909ba875c52c46e8bb8f8fb7f24ab56d63c7be` and `paper.txt` `9ebd5e3eb7f29b79974543161bbf8c075e1695925ce0e93efa7b8f1d7fac1450` from https://arxiv.org/abs/2605.19850, retrieved 2026-12-13. `paper-tables/table2_corpus.csv` `2ca0b535464ea1e42bae715312f5bc3b1a56ea6c3b0f83fc740a3218f06bb8e4`; `table5_powerlaw.csv` `4f8d0e96aba74ffa42063adb4963e1160c0242ee373561859b28692e749bde9b`; `table_propagator_wins.csv` `aef795d055dadb0b1abbf1b69ce22ea020e1c0b26767cbb4120c52ac6a202915`; `table_cda_sensitivity.csv` `8d22cdcc58a876d6c0bdaae33419a3d64144429f69bf70ee137967beeeb1f92c`; `table_maneuver_threshold.csv` `14380984c62f16878ede5c9c8e758dc700a29be97690d5c98f1cd027e3596e90`; `CLAIMS.md` `a73d1ddbf4421179f04aeb0c4cef132ead6a64df4c1920d762bf331ee67a4a12` |
| `code` | `check.py` `4a9df0bb11028bfd4b0bdf2e4aa36a7a149aef3107ce2379cb0516edf2ba76cb`; `extract_tables.py` `27e3c613a67b3142f95499af6653ccf7937bed58374849494ff50c4a7a4662e1`; output `check-output.txt` `04652c74677c3a11f7a732553102210a5a56af3a6b8e648b064b959adb6c84a3` |
| `environment` | Apple M3, macOS 26.6.2, Python 3.14.7, numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1, statsmodels 0.15.0; `.venv-2605` freeze stored at `env-freeze-2605.txt`, sha256 `93e7b4f32c647705b38c2441572e12d764bf88808406a94e5007383c639aba03` (14 packages) |
| `hardware_reference` | Apple M3 (real chip; no emulation involved) |
| `rerun_command` | native: `python3 check.py` in the paper-check folder (Assay `checks/paper-2605.19850/`), Python environment as pinned in `environment` above; emulated: none (T1 not attempted - this is a paper check, there is no binary) |

Missing pins (stated, not hidden): the operator TLE source (Space-Track `gp_history`) is not re-fetched - the paper's committed cache and the released sweep outputs are used; the GMAT sweep itself is not rerun.

Machine block (T1): not applicable - T1 `not_attempted`, no native/emulated pair exists for this check.

## The claim under test

- `hypothesis`: the numbers published in Tables 2, 5, 6, 10 and 11 come out of the released sweep-output parquet files under the estimators the paper describes.
- `null`: the published numbers cannot be recovered from the released data with the described estimators within the pre-registered tolerances.

| id | statement | where_in_paper | pre_registered_tolerance | paper_value | observed_value | estimand | uncertainty | multiple_testing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | corpus: 24,641 pairs over 501 satellites, per (shell, generation) | Table 2, Sec. III | every count exact (the counts are pairs; unique satellites 501 overall) | 540: 52/7427/0; 550: 37/2586/6908; 560: 65/4629/2937 | all 16 counts exact; 501 satellites; rows are one per pair | count | none | 16 counts |
| C2 | power-law exponent k per (shell, pooled gen, propagator) | Table 5 | our k inside the printed 95% CI (widened by half the point's last digit) AND our satellite-level bootstrap CI contains the paper's k | 10 values | 10/10 in-CI and back (endpoints printed) | k | bootstrap | 10 cells |
| C3 | coefficient A per cell | Table 5 | same two-sided CI rule | 10 values | 10/10 in-CI and back (endpoints printed) | A | bootstrap | 10 cells |
| C4 | R² per cell | Table 5 | abs difference <= 0.01 | 10 values | max abs difference 0.003 | R² | none | 10 cells |
| C5 | LRT categories for k=1 and k=2 nulls | Table 5 | printed "<1e-3" must be < 1e-3; printed number within 0.05 | 20 values | 20/20, incl. 0.760 vs ours 0.7595 | p-value | none | 20 tests |
| C6 | hi-fid wins fraction (3D L2 and along-track) per (shell, dt) and pooled | Table 6 | n_pairs exact; percentage within 0.1 pp | 16 rows | 16/16 | fraction | none (the paper's printed CIs were not reused) | 32 fractions |
| C7a | maneuver-threshold baseline: per-cell hi-fid medians and pooled median | Table 11 | median within 0.005 km; pooled within 0.001 km | 12 rows + pooled | 12/12; pooled 9.877034 exact | median | none | 13 |
| C7b | 50 m / 200 m relative shifts | Table 11 | could_not_check: the 50 m / 200 m run parquets are not in the bundle. The quoted -19.48% / +12.99% are the RELEASE summary, not paper values. | release summary only | not recomputable | shift | - | - |
| C8a | CdA sensitivity: per-cell medians and 0.8x/1.2x shifts; pooled baseline, pooled shifts, max abs shift | Table 10; `cda_sensitivity_summary.json` | median within 0.005 km; per-cell shift within 0.1 pp; pooled baseline within 1e-9; pooled shift within 0.05 pp; max abs shift within 0.1 pp | 8 rows + 4 pooled | 8/8; pooled baseline 15.735298 exact; pooled -7.3633%/+2.1526%; max abs 12.3687% | median, shift | none | 12 |
| C8b | the paper's PROSE pooled CdA values (added after review 1, not pre-registered) | paper prose (Sec. IV, App. C) | no tolerance: recorded as a discrepancy | baseline 19.5 km, pooled -8.9%/+11.0%, per-cell peak +-17.1% | not reproduced by either definition tried (median of cell medians; pair-level median - the latter gives 10.23 km, -1.8%/+1.8%) | pooled shift | - | - |

`method_recorded`: for each pair of Starlink TLEs at staleness Δt, the paper propagates with SGP4 (from the earlier TLE) and GMAT at high fidelity, compares both against the next TLE as proxy truth, then fits per-(shell, pooled generation, propagator) power laws by OLS on log10 error vs log10(Δt/1 h), with satellite-level bootstrap CIs and LRTs against slopes 1 and 2 (Sec. 3.8.1).
`method_deviations`: (1) the GMAT sweep (~10 h, 8 cores, requires GMAT R2026a) is not rerun - the analysis is reproduced from the released sweep outputs; (2) our check reimplements the estimator from Sec. 3.8.1, informed by reading the repo's `_style.py` for details the paper leaves implicit (LRT with profiled intercept, A at 1 h, 30-pair pooling threshold) - an independent reimplementation, not a blind one; (3) our bootstrap RNG order differs from the repo's, so CI endpoints are not expected to match exactly - the pre-registered rule is two-sided (point in paper CI, paper point in our CI); (4) the pooled CdA statistic is the median of the per-cell medians, which is the definition implemented in the authors' `sweep/cda_sensitivity_table.py::compute_summary` - the paper text does not state it, and a pair-level median gives a different quantity.

## Evidence tiers

| Claim | T1 execution replay | T2 numerical reproduction | T3 robustness | T4 independent data | T5 prospective prediction |
| --- | --- | --- | --- | --- | --- |
| C1 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C2 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C3 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C4 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C5 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C6 | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C7a | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C7b | not_attempted | could_not_check | not_attempted | not_attempted | not_attempted |
| C8a | not_attempted | match | not_attempted | not_attempted | not_attempted |
| C8b | not_attempted | mismatch | not_attempted | not_attempted | not_attempted |

Tier overall: T2 `failed` as a whole - eight of ten claims match (C1-C6, C7a, C8a), one is `could_not_check` (C7b, inputs not released) and one `mismatch` (C8b, paper prose vs release). The per-claim statuses carry the detail; they are not merged into a single score. Two caveats sit on this line: there is no validated pre-registered negative control (L1), and the C8 pooled row is checked against the release summary, not the paper's prose (C8b). T1, T3, T4, T5 `not_attempted`: no emulated binary, no systematic method sweep, no independent data, no prospective prediction.

## Verdicts

- C1 `numbers_reproduced` - every published count matches exactly, including 501 satellites.
- C2 `numbers_reproduced` - all 10 exponents lie in the paper's printed CI and the paper's value in ours.
- C3 `numbers_reproduced` - same for the coefficient A.
- C4 `numbers_reproduced` - R² within 0.003 on all 10 cells.
- C5 `numbers_reproduced` - all LRT categories match; the single printed p-value 0.760 vs ours 0.7595.
- C6 `numbers_reproduced` - 16/16 rows, counts exact, fractions to 0.1 pp.
- C7a `numbers_reproduced` - 12 cell medians and the pooled median.
- C7b `could_not_check` - the 50 m/200 m sweep outputs are not in the released bundle; only their summary values can be quoted (L3).
- C8a `numbers_reproduced` - per-cell values and the release summary's pooled numbers, using the authors' own pooling definition (L2).
- C8b `discrepancy_found` (L4) - the paper's prose pooled CdA values (19.5 km, -8.9%/+11.0%, +-17.1%) are not reproduced by the release or by any reading tried.
- Negative control: the pre-registered control did not flip - there is no validated pre-registered negative control for this check (L1). Post-hoc controls (wrong column, injected slope) do flip.

## Leads

- id: L1
  claim: negative control
  tier: T2
  what: the pre-registered control (one satellite's hi-fid errors x10) did not flip the cell's k (0.995 -> 1.008, still in [0.95, 1.04])
  numbers: the perturbed satellite has 69 of 2623 pairs; a constant factor on a subset mostly moves the intercept, not the slope. Post-hoc controls flip: wrong column k 0.752, injected slope k 1.995
  where: `check.py` negative-control block
  next: pre-register slope-sensitive controls (wrong column, injected slope) instead of subset scaling, and run them as a new receipt
  state: open
- id: L2
  claim: C8a
  tier: T2
  what: the paper text does not state how the pooled CdA shift is pooled; the authors' code (`sweep/cda_sensitivity_table.py::compute_summary`) uses the median of per-cell medians, which reproduces the published baseline exactly
  numbers: pooled baseline 15.735298 = median of the 8 cell medians; pair-level median 10.230; the authors' code computes the former
  where: `repo/sweep/cda_sensitivity_table.py`; `cda_sensitivity_summary.json`
  next: the paper could state the pooling definition
  state: open
- id: L3
  claim: C7b
  tier: T2
  what: the 50 m and 200 m maneuver-threshold run parquets are not in the released bundle (only the TLE caches), so those shift columns cannot be recomputed from the release
  numbers: release summary shifts -19.48% / +12.99% (not paper values)
  where: `bundle.zip` file list; `maneuver_threshold_summary.json`
  next: ask the authors to release `all_runs_50m.parquet` and `all_runs_200m.parquet`
  state: open
- id: L4
  claim: C8b
  tier: T2
  what: the paper's prose pooled CdA numbers differ from its own released summary and from Table 10
  numbers: prose 19.5 km, -8.9%/+11.0%, per-cell peak +-17.1%; release 15.735 km, -7.36%/+2.15%, max cell 12.37%. The prose's "every cell moves in the expected direction" is false for its own Table 10 (550/1d 1.2x = -2.4%, 560/6h 0.8x = +0.2%), and the release sets `sign_low_negative_consistent: false`, `sign_high_positive_consistent: false`
  where: paper prose (Sec. IV, App. C); `cda_sensitivity_summary.json`; `tab_cda_sensitivity.tex`
  next: the authors should reconcile the prose with the released table - likely an older data version
  state: open
- id: L5
  claim: C7a/C7b
  tier: T2
  what: the paper's Appendix D prose contradicts its Table 11 on the maneuver-threshold sensitivity
  numbers: prose "worst 50 m cell -5.7% at 550x6h", 11/12 cells inside the baseline CI, 540x7d baseline "165.6 km, CI [166.0, 180.4]", 200 m worst +3.4%; Table 11 has 550x6h -7.1% (-5.7% belongs to 540x3d), 10/12 inside (540x7d and 550x3d outside), 540x7d median 110.80 [103.54, 115.42], 200 m max +4.4% (560x1d) with 560x6h +3.5%
  where: paper App. D prose; `paper-tables/table_maneuver_threshold.csv`; `maneuver_threshold_summary.json`
  next: the authors should reconcile the prose with Table 11 (the C7a match is to the table only)
  state: open

## Negative control

- `perturbation`: control 1 (pre-registered): one satellite's hi-fid errors in cell 550/v1.x multiplied by 10. Controls 2-3 (post hoc, added after control 1 did not flip): (2) the wrong column, SGP4 errors fitted in the hi-fid cell; (3) a slope injection, every error multiplied by (Δt/6 h).
- `expected_flip`: the fitted k leaves the paper's printed CI [0.95, 1.04].
- `observed`: control 1 k 0.995 -> 1.008, no flip. Control 2 k 0.752, flips. Control 3 k 1.995 (expected ~1.995), flips.
- `passed`: false - the pre-registered control did not flip. Controls 2-3 pass but are post hoc and are not a pass basis (L1).

## Limits

- `not_checked`: T1, T3, T4, T5; the GMAT sweep; the bootstrap CIs exactly (our RNG order differs); the 50 m/200 m maneuver shifts (data not released).
- `pre_registration`: revision 2 (2026-12-13, after review 1) added C8b and the pooled-baseline 1e-9 comparison, relabelled C7b's source, split C8, and corrected C1 wording; no pass criterion was loosened and the baseline check passes under the v1 definition. C8b was added after review 1 - it is not pre-registered in the v1 sense and is recorded as a discrepancy.
- `assumptions`: the pooled CdA statistic is the median of cell medians (authors' code, L2); generation pooling uses the paper's 30-pair threshold; the printed CIs are widened by half the POINT value's last digit (k is always 2 dp; for A this is stricter than using the CI bound's precision at boundaries such as `0.19 [0.17, 0.2]`).
- The check reproduces the *analysis* from the released sweep outputs. It does not test whether the sweep itself is correct, nor whether SGP4/GMAT are correct - only that the published table numbers follow from the released data under the described estimators.
- `review`: REVIEW1 (outside reviewer), 2026-12-13; `2605.19850-REVIEW1.md` and `2605.19850-REVIEW1-signoff2.md` in this folder
