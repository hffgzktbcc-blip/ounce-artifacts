# Instruction fuzzer vs real AArch64 hardware, 2 Dec 2026

ounce-core `Nightly instruction fuzz` workflow (`nightly-fuzz.yml`, manual runs with the new `runner` input, PR #781) at ounce-core commit `9b15167b7219e95940d4a5105d080563ebb1808d`. Seed 20261202, 1,000,000 generated words, dispatched by an AI agent (not an independent party).

| Host | Run | CPU as logged |
|---|---|---|
| GitHub `ubuntu-24.04-arm` (Linux aarch64) | 46846205040 | `CPU part 0xd49` (Arm part number for Neoverse N2) |
| GitHub `macos-latest` (Darwin arm64) | 46846209405 | `Apple M2 Pro (Virtual)` |

The fuzzer builds `fuzz_host.c` and runs each generated word on the host CPU, then replays the same word in the emulator and compares X registers, vector registers, NZCV and QC.

## Result (identical counts on both hosts)

- Words generated 1,000,000. The interpreter skipped 144,391 (unimplemented or other); 855,609 were compared across engines in 40,076 distinct encoding classes. Tier-3 vs interpreter: 0 mismatches; Tier-4 vs interpreter: 0 mismatches. Engine-vs-engine agreement is only a regression check: the engines share one decoder.
- On the host CPU, 402,501 words executed and 597,499 raised SIGILL (undefined on that host; not compared).
- Host vs emulator, for Tier-3 and for Tier-4 separately: 402,501 executed, **402,501 exact matches, 0 mismatches**, 0 emulator-unimplemented, 0 other errors.
- Per-host summaries are saved as `summary_linux-arm.txt` and `summary_macos.txt` (the grep of the run log that the workflow prints; the full logs were Actions artifacts with 30-day retention).

## What this does and does not show

- 0 mismatches in 402,501 executed words per host. The one-sided 95% upper bound on the mismatch rate under *this fuzzer's* word distribution is about 3/402,501 = 7.5e-6. Both hosts ran the same seed, so they are the same words, not 805,002 independent draws.
- The distribution is the fuzzer's own, not uniform over encodings: 60% of generated words were undefined on the host and carry no information. Per-class bounds are weaker (3 / words in that class).
- It covers only what `fuzz_host` generates (SIMD and scalar floating-point data processing, one instruction per word). Loads/stores, branches, system, atomics, crypto, SVE and FPCR trap bits are not covered. Integer scalar classes, FP edge vectors against hardware and concurrency remain open.
- Two hosts with two CPU families, both on GitHub-hosted images (virtual machines). Not an independent reproduction. The compared state is X, V, NZCV and QC; other FPSR flag bits are not part of the comparison, and the host-family differences that `docs/verify/README.md` records as known were not looked for separately here.
