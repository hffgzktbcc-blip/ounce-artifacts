# Receipt: analogue Hawking, native AArch64 reference and follow-ups (13 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Partly recorded, partly could not check.** README.md records that `native-sci.txt` (sha256 `0bdba85e9cb1fcf9b38f193d3d241c57bc220c4e87de925d6823e4f13fc3a32c`) is byte-identical to the ounce-core interpreter, Tier-3 and Tier-4 output without the `[run-elf]` line. The run itself could not be checked: it needs an unarchived Lima VM and guest rootfs, and PROVENANCE.md records no runner commit. |
| **Science Check, horizon ridge** | **Not evidence.** On seeds 201-205 the deepest min-G pixel pairs are x=-128/-127 with x=120/125 across the periodic box edge, not the horizon at x=0; rho 0.945-0.977 on seeds 201-210 is outside the predicted 1.0-1.6 window on all ten. The 5x ratio against both controls held on 10/10 seeds (12.6x-75.9x), so the effect repeats, but it is not evidence for a Hawking ridge. |
| **Science Check, windowed statistic** | **Failed, narrowly.** Fresh seed 2027, 2000 samples, rule fixed before the run (horizon at least 3 sigma, both controls under 2 sigma): horizon R=-2.37e-06 (2.84 sigma), controls 0.88 and 0.52 sigma, ridge peak rho 1.35. The 2 Dec run (seed 2026, x86-64) had -2.40e-06 (3.10 sigma), controls 0.32 and 1.91; same sign and size on both seeds, but not established. |
| **Science Check, vacuum band** | **Weak at low sample count.** At 100 samples the tolerance is 4 standard errors, 20%-154% of theory, so in the top band zero particles would pass. At 1000 samples the verdict depends on the seed: the reference command passes at 0.75x tolerance, but ten batches of 100 instead of four of 250 give 1.11, 0.82, 1.29, 0.95 and 0.96 for base seeds 11-15 (two FAIL). |
| **Science Check, stationarity** | **Open.** The top band is not stationary: n_k(50)-n_k(0) for k in the [2,4) band is +0.0033 to +0.0043 (standard error 0.0004) on all five seeds, unchanged with the time step halved; the check compares n_k(50) with theory only, never n_k(0), and the cause is not established. |
| **Science Check, comp=False** | **Not a check.** The reference prints the uncompensated phase as [info]; the science script turned it into a PASS line. It stays within 0.05 rad either way, so it cannot tell them apart. |

README.md describes this as a model check of a truncated-Wigner simulation, not a black hole and not a demonstration of Hawking radiation. It compares printed numbers (3-4 significant digits), not full arrays: one workload on one machine, in a VM, not on bare metal.

## Rerun it

- Date: 2026-12-13 (archive date; the folder records no timezone).
- ounce-core commit: not recorded in this folder.
- Environment: Ubuntu 24.04 arm64 userland chroot in a Lima VM on an Apple M3; Python 3.12.3, numpy 1.26.4, scipy 1.11.4 (versions.txt).
- Not rerunnable: the commands in commands.txt need the unarchived Lima VM and guest rootfs, and no single command gives all five outputs (PROVENANCE.md).

## Limits of this check

- A VM, not bare metal.
- Printed numbers only (3-4 significant digits), not full arrays.
- One workload, one machine.
- The Tier-4 instruction count differs path-dependently (+67, +98, +74, 0), and no real-hardware run outside the VM is recorded.
