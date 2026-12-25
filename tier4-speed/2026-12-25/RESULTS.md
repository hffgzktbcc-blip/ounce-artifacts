# Tier-4 speed run, 25 December 2026

**Withdrawn as a speed claim.** The timings are real, but both programs make up their own input data: XSBench (`openmp-threading/GridInit.c`) and RSBench (`openmp-threading/init.c`) fill it from a random number generator. These figures do not show how much faster Tier-4 is on real work. Do not quote them.

This folder is kept as the record of what was run and published.

Timed code: ounce-core `bdc3e252ebb7e61e54f686d912f31c6b2e9abf50`.
Baseline: ounce-core `7517e8dec6b53e3ca56c9c37648982aa5d296d86`.

Rerun at the timed commit: `OUNCE_CORE=target/release/ounce-core ZIG=/path/to/zig bash scripts/verify/tier4-speed.sh`

Run: [`ounce-core` Actions run 51739244767](https://github.com/hffgzktbcc-blip/ounce-core/actions/runs/51739244767), `scripts/verify/tier4-speed.sh` on `ubuntu-24.04-arm` (Neoverse-N2), reduced problems, median of 3.

| Program | 7517e8de | bdc3e252 | Change |
|---|---|---|---|
| XSBench | 67.96 s | 33.29 s | 51.0% less time |
| RSBench | 44.51 s | 13.85 s | 68.9% less time |

Output was identical on every timed run.

Published in comments on [#1089](https://github.com/hffgzktbcc-blip/ounce-core/issues/1089#issuecomment-8059234936) and [#759](https://github.com/hffgzktbcc-blip/ounce-core/issues/759#issuecomment-8059235146), and corrected there the same day ([#1089](https://github.com/hffgzktbcc-blip/ounce-core/issues/1089#issuecomment-8061615331), [#759](https://github.com/hffgzktbcc-blip/ounce-core/issues/759#issuecomment-8061615520)).

`run.log` and `verdict.json` are as the run produced them; `xsbench/` and `rsbench/` hold the program outputs and engine logs. The baseline source tree that the run's download also contained is not copied here.
