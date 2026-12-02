# Floating-point edge corpus against an Apple M3, 2 Dec 2026

The ounce-core `docs/verify/fp-edge/run.sh` harness, run by hand by an AI agent (not a workflow run, not an independent party) on the owner's MacBook. `fuzz_host --corpus edge` runs a fixed corpus one instruction at a time on the host CPU; `ounce-core fuzz-replay` replays each case on the interpreter, Tier-3 and Tier-4 and compares X0-X30 (not x18), V0-V31, NZCV and the FPSR exception flags.

| | |
|---|---|
| Reference | native AArch64 hardware, Apple M3, Darwin 25.6.0 |
| ounce-core | checkout `7a70d747423be02c345b4d539eafb7ac537f8ea1` (same `src/` as `main` then); `dirty` is true because of two untracked paths (`.claude/settings.json` and the `.serena/` directory); no tracked file changed |
| Corpus | 277 instruction words x 9 FPCR values (default, FZ, DN, FZ+DN, RMode RP/RM/RZ, FZ16, FZ+DN+FZ16+RZ) x operand combinations from 18 core values: 389,556 cases, all executed on the host (0 SIGILL) |
| `fuzz_host.c` sha256 | `fd62dfe2e0397d6c4d79b035c19bce48d3f2f15a1bf65dba6224730def55ff44` |
| Host trace sha256 (`trace.gz`, 9 MB, not stored here) | `f82e577ae3f6ba9c58ef738a6fc66c75dffba4248104c502211416243c1960ee` |
| ounce-core binary sha256 | `ecdc7a131cfa689416c6d334f6873a8a5eb7e9a1bf3d7add4520d47b2be92dd6` (release build with `native-jit`, rustc 1.98.0) |

## Result

On each of the interpreter, Tier-3 and Tier-4: 389,556 of 389,556 cases match the host (43,284 per FPCR setting), 0 mismatches, 0 unsupported words (`words_always_unsupported` is empty for all three engines), 0 cases where values match but FPSR exception flags differ. Tier-3 and Tier-4 have 0 differing cases against the interpreter. The harness gate passed.

## What this does and does not show

- It is a bounded, fixed corpus: operand patterns are the 18 core values (NaNs including signalling, denormals, signed zeros, infinities, max/min), plus integers for SCVTF/UCVTF. It says nothing about arbitrary operands, and 0 mismatches in a fixed enumeration is not a random-sampling bound.
- One host, one Apple generation (M3). The same harness has not been run on a Linux AArch64 runner: no workflow runs it (the `fp-edge.yml` job was removed in #548) and this session cannot execute AArch64 natively.
- The Berkeley TestFloat comparison against hardware is not done; this is the existing corpus, not TestFloat vectors.
- Engine-versus-interpreter agreement is a regression check (shared decoder); the claim about hardware rests on the host column.
- The 9 MB trace and the three 13 MB result tables are not stored; the trace hash and the commands (`docs/verify/fp-edge/run.sh OUTDIR`, with `OUNCE_BIN` pointing at the binary) reproduce them on an AArch64 host.
