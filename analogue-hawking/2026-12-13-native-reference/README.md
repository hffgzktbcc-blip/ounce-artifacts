# analogue-hawking 2026-12-13: native AArch64 reference and follow-up checks

Model check of a truncated-Wigner simulation. Not a black hole, not a demonstration of Hawking radiation.

## Native reference

The full science script (`../2026-12-13-ounce-core-science/hawking_twa_science.py`) was run without the emulator, directly on the M3's cores in a Linux ARM64 VM, inside a copy of the same Ubuntu 24.04 userland (same Python binary, same numpy and scipy). Its output, `native-sci.txt` (sha256 `0bdba85e9cb1fcf9b38f193d3d241c57bc220c4e87de925d6823e4f13fc3a32c`), is byte-identical to the `ounce-core` interpreter, Tier-3 and Tier-4 output without the `[run-elf]` line.

Limits: a VM, not bare metal; the comparison is of printed numbers (3 to 4 significant digits), not full arrays; one workload, one machine.

## What the follow-up checks found (all native)

1. **The "horizon ridge" min-G line measures the wrong place.** The box runs from -128 to 127.5 and is periodic. For seeds 201 to 205 the deepest pixel pairs x = -128 or -127 with x = 120 or 125, which are close neighbours across the box edge, not across the horizon at x = 0 (`native-diag.txt`). Its rho was 0.945 to 0.977 on seeds 201 to 210, outside the predicted 1.0 to 1.6 window on all ten. The 5x ratio against both controls held on 10 of 10 seeds (12.6x to 75.9x), so the effect is repeatable, but it is not evidence for the Hawking ridge. This replaces the earlier "lead, not evidence" reading of the -2.823e-03 value and of the 17x ratio test.
2. **The reference's own windowed statistic is weak.** Fresh seed 2027, 2000 samples, rule fixed before the run (horizon at least 3 sigma, both controls under 2 sigma): horizon R = -2.37e-06 (2.84 sigma), controls 0.88 and 0.52 sigma, ridge peak at rho 1.35. **FAIL**, narrowly. The 2 December run (seed 2026, x86-64) had -2.40e-06 (3.10 sigma) and controls 0.32 and 1.91 sigma. Same sign and size on both seeds; not established. The per-bin amplitude in the script's docstring was not rechecked (`native-window.txt`).
3. **Cutting the vacuum check from 1000 to 100 samples loosened it.** At 100 samples the tolerance is 4 standard errors, which is 20% to 154% of theory; in the top band zero particles would pass (`native-followup.txt`).
4. **At 1000 samples the verdict depends on the seed.** The reference's own command passes (0.75x tolerance, `native-selftest.txt`). With ten batches of 100 instead of four of 250, base seeds 11 to 15 give 1.11, 0.82, 1.29, 0.95, 0.96: two FAIL (`native-diag.txt`).
5. **The top band is not stationary.** n_k(50) minus n_k(0) for |k| in [2,4) is +0.0033 to +0.0043 (standard error 0.0004) on all five seeds, and unchanged with the time step halved. The check compares n_k(50) with theory only, never with n_k(0). Cause not established.
6. **comp=False is not a check.** The reference script prints the uncompensated phase as `[info]`; the science script turned it into a PASS line. It stays inside 0.05 rad with or without compensation, so it cannot tell them apart.

## Not settled

The Tier-4 instruction count differs from the interpreter's in a path-dependent way (+67, +98, +74, 0); not examined here. No real-hardware run outside the VM.
