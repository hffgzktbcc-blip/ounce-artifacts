# analogue-hawking 2026-12-13, ounce-core full science script (Tier-4 vs interpreter)

**Machine Check:** the full analogue-Hawking science script (`hawking_twa_science.py`, 200 trajectories) ran to completion under `ounce-core` on the interpreter and on Tier-4 (native JIT, `/tmp/fuzzbuild-njit/release/ounce-core` v1.0.1) in the same Ubuntu 24.04 arm64 rootfs on a real Apple M3, live 2026-12-12/13. Every printed line is byte-identical between the two engines (`diff` of the outputs without the `[run-elf]` line: empty). Instruction counts differ slightly: interpreter 617,633,394,198, Tier-4 617,633,394,272 (**+74**, +0.0000012%), syscalls 21,705 on both. The full Tier-3 run did not finish and is not included. The engines share one decoder, so this agreement is regression evidence only; no native AArch64 reference was run for this workload (the ARM64 VM is not hardware).

**Science Check:** this is a numerical model check of a truncated-Wigner lattice GPE for an analogue horizon, not a real black hole and not a demonstration of Hawking radiation. All self-consistency lines PASS: uniform Bogoliubov vacuum stationarity (worst deviation 0.54x tolerance), condensate phase for comp=True and comp=False, dispersion roots (residual 2.2e-15), mean-field stationarity (1e-10), and the horizon ridge (min G = -2.823e-03 at rho = 0.977). The ridge line is **not evidence on its own**: the -3e-5 threshold is crossed by both no-horizon controls (min G -2.499e-04 and -1.762e-04), and the ratio test (fresh seed 105, a 5x rule fixed before that run but chosen after seeing seed-5 values) observed 17.4x / 16.6x - one seed, no error bar, extreme-value statistic. Two independent reviews (Claude CLI and Nemotron, included here) agree: the ridge is a **lead**, not established. The sample size is 200 trajectories against the reference run's 2000, so some tolerances are loose.

## Files

`out_interpreter.txt` and `out_tier4.txt` (full science run, stdout per engine), `out_mf_interpreter.txt` / `out_mf_tier4.txt` (mean-field script, Tier-4 +67), `out_medium_interpreter.txt` / `out_medium_tier4.txt` (medium config, Tier-4 +98), the three driver scripts (`hawking_twa_science.py`, `hawking_twa_science_controlled.py`, `hawking_ratio_test.py`), `hawking-ratio-test-2026-12-13.txt` (rerun of the ratio test with its output saved), `hawking-science-controlled-2026-12-13.txt` (rerun of the controlled script with its output saved - it reproduces the recorded seed-5 values exactly: horizon -2.823e-03, controls -2.499e-04 and -1.762e-04, combined verdict FAIL), `receipt-analogue-hawking-2026-12-13.md` (the receipt: claims, tiers, leads L1-L4, machine block), the two reviews (`review-claude-cli.md`, `review-nemotron.md`), `tier4-insn-count-2026-12-13.md` (the instruction-count investigation), `commands.txt`, `versions.txt`, `MANIFEST.txt`.

`hawking_tw.py` is not copied here: it is unchanged and lives in ounce-core `tools/analogue-hawking/`.

## Result

- Full science run: interpreter = Tier-4 printed output, line for line; 21,705 syscalls each; instruction delta +74.
- Instruction-count deltas observed across scripts: +67 (mean-field), +98 (medium), +74 (full science), 0 (a fresh-environment rerun). The delta is path-dependent, not a fixed offset; its cause is not established, and it changes no printed number.
- Horizon ridge vs controls at seed 105: -3.392e-03 vs -1.949e-04 and -2.040e-04 (17.4x / 16.6x).
- Ridge threshold is not discriminating: both controls cross -3e-5.
