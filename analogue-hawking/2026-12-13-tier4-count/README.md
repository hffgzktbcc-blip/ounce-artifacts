# Tier-4 instruction count: the +67 did not reproduce (13 December 2026)

**Machine Check only.** This says nothing about the physics.

On 12 December the mean-field script (`hawking_twa_mf.py`) recorded 4,983,316,725 instructions on the
interpreter and Tier-3, and 4,983,316,792 on Tier-4 (+67). On 13 December, with the same binary
(built 12 December, sha256 `efb2d491e432780ea0ea0d93a4827aaa6482af343cc590fe3caa33582c459e36`, v1.0.1,
native-jit, aarch64 macOS):

| Check | Result |
|---|---|
| Interpreter vs Tier-4, 12 matched pairs across 9 guest set-ups | 0 difference in every pair |
| Full inherited shell environment, `--report-json` on Tier-4 only (the 12 December method) | both 4,982,245,986 |
| Printed output, every run | identical |
| One extra or longer environment variable, both engines | moves the count by 199,045 to 397,479 |
| One dummy file in the guest `/work` folder, both engines | moves the count by 224,346 |

**Still unknown:** why 12 December saw +67, and +98 (medium script) and +74 (full science script).
The environments of those runs were not recorded. The medium and science scripts were not rerun here,
nor was any other host or a newer build. So this is "could not reproduce", not "fixed" and not
"harmless". Because environment changes move the count by far more than 67, they do not explain it either.

`run.sh`, `sweep.sh`, `dirs.sh` and `exact.sh` are the commands used (they expect the guest rootfs at
`/tmp/hawking-rootfs`); `dirs.sh` needs clones `r0`, `r1`, `r2` of it, with none, one (`work/zz1.txt`)
and two (`work/zz1.txt`, `work/zz2.txt`) empty files added. `results.txt` is the printed output.
