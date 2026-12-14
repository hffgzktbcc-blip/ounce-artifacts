# Receipt: analogue-Hawking ridge in a truncated-Wigner BEC simulation

`receipt_id`: `analogue-hawking-2026-12-13`
Written to the v0.1 schema (`~/agent-bus/science-orchestrator/schema/receipt-v0.md`).
It is a map for investigation, not a verdict; nothing in it is final.

## Identity

| Field | Value |
| --- | --- |
| `paper` | none - this is a run receipt for the simulator `ounce-core/tools/analogue-hawking/hawking_tw.py` (truncated-Wigner lattice GPE with an analogue horizon). The reference values are from the simulator's own reference run (docstring, lines 33-41; run 2026-12-02, 2000 samples), not a published paper. |
| `license` | code MIT (ounce-core, (c) 2026 hffgzktbcc-blip) |
| `created` | 2026-12-13 (Africa/Johannesburg; exact time not captured) |
| `inputs` | `hawking_tw.py` `8284ce8308bb99823853557376f04c6047ca6e0fb330fb3c5404c03c66398895` (identical in the repo and the guest rootfs copy); `hawking_twa_science.py` `d8b1f7526ddc9ae6ba4f134a3334ddabf543e5e1385fa3d51fd386b1557ac696`; `hawking_twa_science_controlled.py` `7130e486b698631287a9550ccc96d668b8698e6f6353a2b8e00386fa5c1fe994`; `hawking_ratio_test.py` `833c407c983130ef8f2c0d95e5383453ae44cfb05066633e4e90903bf4fc1c63`; guest rootfs Ubuntu 24.04 arm64 (python 3.12.3-0ubuntu2.1, numpy 1.26.4+ds-6ubuntu1, scipy 1.11.4-6build1) |
| `code` | outputs: `hawking-sci-interpreter.txt` `6c87813acafff5ce5f742bd7bf7eb8543fae3cf1f7241bf4d6029249692d44a1`; `hawking-sci-tier3.txt` `fa3c326cda72f8a7d3c57668f6e097619ee0581027f9d8791b1a87eef664f4e0`; `hawking-sci-tier4.txt` `f4c318e27ba1777d4a838caa6772c6f5701f12527fcccd66abd7a0a8711a35b2`; controlled rerun `hawking-science-controlled-2026-12-13.txt` `90a5dca7b8b8df7f67fd22214f30386fb68d8449cf6cd3b63a0e95cf2902f6a1`; ratio test `hawking-ratio-test-2026-12-13.txt` (fresh seed 105) |
| `environment` | Apple M3, macOS 26.6.2 (Darwin arm64); `ounce-core` v1.0.1 native-jit build `/tmp/fuzzbuild-njit/release/ounce-core`; guest Ubuntu 24.04 arm64 rootfs at `/tmp/hawking-rootfs`; host rerun venv for the controlled and ratio tests: Python 3.14.7, numpy 2.5.5, scipy 1.18.1 (it reproduces the guest's printed numbers exactly - see Limits) |
| `hardware_reference` | none - no real AArch64 hardware ran this workload. The ounce-act ARM64 VM is not hardware. The `ubuntu-24.04-arm` GitHub runner is available but no workflow uses it yet, so T1 can only be `could_not_check`. |
| `rerun_command` | emulated: `/tmp/fuzzbuild-njit/release/ounce-core run-elf /tmp/hawking-rootfs/usr/bin/python3.12 --cpu=tier4 --root=/tmp/hawking-rootfs --deterministic --inherit-env --max-insns=1000000000000 -- /work/hawking_twa_science.py` (interpreter and Tier-3 used the same form with `--cpu=interpreter` / `--cpu=tier3`; those launch lines were not captured). Host reruns: `cd /tmp && PYTHONPATH=/tmp/hawking-rootfs/work ~/agent-bus/science-orchestrator/.venv-t5/bin/python hawking_twa_science_controlled.py` (same for `hawking_ratio_test.py`). Native: none. |

Missing pins (stated, not hidden): the rootfs image digest and an environment lockfile are not recorded; the exact launch lines for the interpreter and Tier-3 full runs were not captured; wall time was not recorded.

Published artifact: `ounce-artifacts` `analogue-hawking/2026-12-13-ounce-core-science/` (PR #132, merge `573569d`) - both reviews, the scripts, the saved ratio-test rerun and the instruction-count report.

## The claim under test

- `hypothesis`: at an analogue horizon, the density-correlation ridge between the subsonic and supersonic sides appears at rho ~1.0-1.6 with amplitude ~-3.6e-5, and is absent when there is no horizon.
- `null`: the ridge metric is the same with and without a horizon - it is a noise extreme.

| id | statement | where_in_paper | pre_registered_tolerance | paper_value | observed_value | estimand | uncertainty | multiple_testing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1a | ridge amplitude | reference run docstring (hawking_tw.py:33-35) | none - no tolerance was fixed before this run for the amplitude | ~-3.6e-5 (10-20 sigma per rho bin, bootstrap, 2000 samples) | min G = -2.823e-03 (seed 5, 200 samples) | single most negative G pixel of the sub x sup block (about 64x64 pairs) vs the reference's binned mean profile | none - one seed, no error bar | - |
| C1b | ridge location | same | none | rho ~1.0-1.6, sharp drop near 1.60 | rho = 0.977 | rho of the minimum pixel | none | - |
| C2 | the -3e-5 threshold separates horizon from no-horizon | controlled script docstring (rule written before its run) | controls >= -3e-5 | controls above the threshold | horizon -2.823e-03; control_step -2.499e-04 at rho 0.992; control_uniform -1.762e-04 at rho 0.603 - both controls cross, by 8.3x and 5.9x | same metric | none | 3 cases |
| C3 | the horizon ridge is >= 5x deeper than both controls | ratio-test script docstring; the 5x margin was chosen after seeing the seed-5 values (recorded in the script's honesty note) | 5x | none - a rule, not a paper value | seed 105 (fresh): 17.4x / 16.6x; seed 5: 11.3x / 16.0x | ratio of abs(min G) | none - one seed per test | 2 comparisons |
| C4 | ounce-core engines print identical output | - | byte-identical printed output; equal syscalls | - | identical: output-without-[run-elf] sha256 `0bdba85e...` on Interpreter, Tier-3 and Tier-4; 21,705 syscalls each; exit 0 | hash | - | - |
| C5 | Tier-4 reports the interpreter's instruction count | - | exact equality | - | full science +74 (617,633,394,272 vs 617,633,394,198); mean-field +67; medium +98; fresh-environment rerun 0 | instruction count | - | 4 scripts |

`method_recorded`: the reference run (2026-12-02, 2000 trajectories) simulated the step condensate with truncated-Wigner noise and estimated the density-correlation profile G(rho) in rho bins, reporting a negative ridge between the subsonic and supersonic sides at rho 1.0-1.6 with a bootstrap error per bin.
`method_deviations`: (1) 200 trajectories instead of 2000; (2) the ridge metric is the single most negative pixel of the whole sub x sup G block - an extreme-value statistic - instead of a binned mean; (3) no bootstrap error or seed family; (4) the controls are not matched to the horizon case (control_step cR=0.8 vs horizon cR=0.25: different step size and sound speed); (5) the controlled and ratio-test reruns ran on the host venv (numpy 2.5.5) rather than in the guest (numpy 1.26.4), and reproduced the recorded guest digits exactly.

## Evidence tiers

| Claim | T1 execution replay | T2 numerical reproduction | T3 robustness | T4 independent data | T5 prospective prediction |
| --- | --- | --- | --- | --- | --- |
| C1a | not_attempted | undetermined | not_attempted | not_attempted | not_attempted |
| C1b | not_attempted | mismatch | not_attempted | not_attempted | not_attempted |
| C2 | not_attempted | not_attempted | mismatch | not_attempted | not_attempted |
| C3 | not_attempted | not_attempted | undetermined | not_attempted | not_attempted |
| C4 | could_not_check | not_attempted | not_attempted | not_attempted | not_attempted |
| C5 | could_not_check | not_attempted | not_attempted | not_attempted | not_attempted |

Tier overall: T1 `could_not_check` - no real AArch64 hardware ran this workload, and engine agreement is regression evidence only (all engines share one decoder). T2 `reached` - the check ran; the self-consistency lines PASS (uniform vacuum stationary worst 0.54x tolerance; condensate phases comp=True/False; dispersion roots residual 2.2e-15 in the separate dispersion check), the ridge location is a mismatch and the amplitude undetermined because the estimand differs. T3 `failed` - both no-horizon controls cross the threshold; one seed; no error bars. T4 `could_not_check` - no independent data exists for this model; a native macOS run differs in the last digits because of library versions, which is not an independent reference. T5 `not_attempted` - the 5x margin was chosen after seeing the seed-5 magnitudes, so it is not a pre-registered prediction that met a pre-registered tolerance.

## Verdicts

- C1a: `undetermined` - the extreme-value estimator at 200 samples is not the reference's binned mean at 2000, so the amplitude cannot be compared; the observed value is about 78x the documented ridge.
- C1b: `discrepancy_found` - rho 0.977 is outside the predicted 1.0-1.6 window (lead L1).
- C2: `discrepancy_found` - both no-horizon controls cross -3e-5, so the threshold test does not discriminate (lead L1).
- C3: `undetermined` - 17.4x / 16.6x at one fresh seed under a margin chosen post hoc (lead L2).
- C4: `numbers_reproduced` - identical output on all three engines; regression evidence only.
- C5: `discrepancy_found` - the Tier-4 delta is path-dependent, not a fixed offset (lead L3).

## Leads

- id: L1
  claim: C1b, C2
  tier: T2
  what: the ridge estimator is a noise-dominated extreme value; the controls land where pure noise extremes predict
  numbers: horizon -2.823e-03 @ 0.977; controls -2.499e-04 @ 0.992 and -1.762e-04 @ 0.603; the review's noise estimate for the minimum of ~4000 pixels at 200 samples is about -2e-4
  where: `hawking_twa_science_controlled.py::ridge_metric`
  next: window statistic R = mean G(in the dispersion-predicted rho window) - mean G(outside), wrap pairs excluded, matched controls, >= 5 seed families, rule hashed before the run; failure reported as failure
  state: open
- id: L2
  claim: C3
  tier: T3
  what: the 5x ratio test is one seed with no error bar and a margin chosen after seeing seed-5 magnitudes
  numbers: 17.4x / 16.6x at seed 105
  where: `hawking_ratio_test.py`
  next: multi-seed ratio distribution with error bars under a rule fixed before the seeds are chosen
  state: open
- id: L3
  claim: C5
  tier: T1
  what: Tier-4 instruction counts differ from the interpreter in a path-dependent way, and mid-run budget stops overshoot the cap
  numbers: +74 full science, +67 mean-field, +98 medium, 0 on a fresh-environment rerun; 2,000,000,002 instructions at a 2e9 budget
  where: `crates/ounce-recompiler/src/backend.rs:467-479` (budget checked at link time); report `tier4-insn-count-2026-12-13.md`
  next: ounce-core ticket - pin the guest environment, reproduce one divergent path deterministically, instrument the Tier-4 retirement counter, add a regression test asserting interpreter = Tier-4 counts on the pinned fixture
  state: open
- id: L4
  claim: T1
  tier: T1
  what: no hardware reference for this workload
  numbers: the ounce-act ARM64 VM is not hardware; a native macOS run differs in floating-point digests (different library versions), which is expected and not an emulator bug
  where: `/tmp/hawking-medium-native.txt` vs `hawking-medium-out-*.txt`
  next: run the science script on the `ubuntu-24.04-arm` GitHub runner with the same guest library versions and diff the output
  state: open

## Negative control (mandatory)

`negative_control`: {perturbation: "horizon removed - control_step (cR=0.8, same step, subsonic both sides) and control_uniform (cR=1.0, no step)", expected_flip: "the ridge stays above -3e-5 so the threshold test flips MATCH -> MISMATCH when the horizon is removed", observed: "both controls cross the threshold: -2.499e-04 at rho 0.992 and -1.762e-04 at rho 0.603", passed: false}

By the schema's rule, a check whose control does not flip is not a check: the -3e-5 threshold check is not a check. The controls are also not matched for step size or sound speed, so part of the depth ratio is a different configuration, not a horizon effect. Slope-sensitive controls (wrong column, injected slope) were post hoc and are not a pass basis.

## Limits

- `not_checked`: real AArch64 hardware; a 2000-sample run; multi-seed error bars; matched controls; independent data; the reference run 2026-12-02 was not rerun. The full Tier-3 run is not in the published artifact (it did not finish when the artifact was written; it completed later with exactly the interpreter's count and output, recorded in the machine block below).
- `assumptions`: the reference values in the docstring come from the 2000-sample run; the host reruns (numpy 2.5.5) reproduce the guest's printed numbers exactly (controlled output hash `90a5dca7...`), so library drift did not change these digits.
- `review`: outside reviewers - Claude CLI (Claude Code 2.1.345, `claude -p`, read-only, 2026-12-13, `reviews/hawking-science-claude-cli-2026-12-13.md`) and Nemotron 3 Ultra (subagent, 2026-12-13, `reviews/hawking-science-nemotron-2026-12-13.md`). Both conclude the ridge is a lead, not evidence.
  - **Correction (2026-12-14):** these are AI model reviews, not outside human reviewers: Claude CLI is an AI coding agent and Nemotron 3 Ultra is an AI subagent. The two cited paths do not exist; the published files are [`review-claude-cli.md`](review-claude-cli.md) and [`review-nemotron.md`](review-nemotron.md) in this folder. No numbers or verdicts in this receipt change.

## Machine block (T1)

- `native_command`: none
- `emulated_command`: see Identity `rerun_command`
- `engine`: Interpreter / Tier-3 / Tier-4
- `cpu`: interpreter / tier3 / tier4
- `max_insns`: 1,000,000,000,000
- `instructions`: 617,633,394,198 (Interpreter); 617,633,394,198 (Tier-3); 617,633,394,272 (Tier-4, +74)
- `syscalls`: 21,705 (all three)
- `wall_seconds`: not recorded
- `exit_native`: n/a; `exit_emulated`: 0 (all three)
- `stdout_sha256_native`: none; `stdout_sha256_emulated`: `0bdba85e9cb1fcf9b38f193d3d241c57bc220c4e87de925d6823e4f13fc3a32c` (identical on all three engines, output without the `[run-elf]` line)
- `stderr_sha256`: not separable - streams were captured merged; full-file hashes: interpreter `6c87813a...`, Tier-3 `fa3c326c...`, Tier-4 `f4c318e2...`
- `match`: `could_not_check` (no native side). Engine agreement: `true` for printed output; Tier-4 instruction counts differ.
- `undefined_or_unpredictable`: none observed - no guest-visible difference in any run.
