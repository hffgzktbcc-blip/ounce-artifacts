# Receipt: instruction fuzzer vs real AArch64 hardware (2 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Matched on three hosts.** 402,501 words executed on each host CPU; host vs emulator, for Tier-3 and for Tier-4 separately: 402,501 exact matches, 0 mismatches, 0 emulator-unimplemented, 0 other errors. Tier-3 vs interpreter and Tier-4 vs interpreter: 0 mismatches (engine agreement is a regression check; the engines share one decoder). |
| **Science Check, counts** | **Recorded.** 1,000,000 generated words (seed 20261202); the interpreter skipped 144,391; 855,609 were compared across engines in 40,076 distinct encoding classes; 402,501 executed on the host and 597,499 raised SIGILL (undefined on that host, not compared). |
| **Science Check, rate** | **Weak bound.** The one-sided 95% upper bound on the mismatch rate under this fuzzer's word distribution is about 7.5e-6 (3/402,501). All hosts ran the same seed, so they are the same words, not 1,207,503 independent draws. |

The runs are the `Nightly instruction fuzz` workflow (nightly-fuzz.yml, manual runs with the new runner input, PR #781) at commit `9b15167b7219e95940d4a5105d080563ebb1808d`, dispatched by an AI agent, not an independent party. Three hosts: GitHub ubuntu-24.04-arm (CPU part 0xd49, Neoverse N2), GitHub macos-latest (Apple M2 Pro virtual) and the owner's M3 MacBook (checkout at `7a70d747423be02c345b4d539eafb7ac537f8ea1`). It covers only what fuzz_host generates: SIMD and scalar floating-point data processing, one instruction per word.

## Rerun it

- Date: 2026-12-02 (archive date; the folder records no timezone).
- Runner commits: `7a70d747423be02c345b4d539eafb7ac537f8ea1`, `abd1201acdedb44b515c8c80f07b9dbd2ea8d46f`, `9b15167b7219e95940d4a5105d080563ebb1808d`, `4085b46` (PROVENANCE.md).
- Environment: ubuntu-24.04-arm (rustc 1.100.1 per PROVENANCE.md; no archived log shows it), macos-latest Apple M2 Pro VM and the owner's Apple M3 MacBook; TestFloat-3e and SoftFloat-3e pinned by sha256 in TESTFLOAT_VS_HARDWARE.md.
- Not rerunnable: no single rerun command is recorded; the evidence mixes workflow runs and hand runs on different commits and hosts (PROVENANCE.md).

## Limits of this check

- The fuzzer's own word distribution, not uniform over encodings; 60% of generated words were undefined on the host and carry no information. Per-class bounds are weaker (3 per words in that class).
- Covers only what fuzz_host generates: no loads/stores, branches, system, atomics, crypto, SVE or FPCR trap bits; integer scalar classes, FP edge vectors against hardware and concurrency remain open.
- The compared state is X, V, NZCV and QC; other FPSR flag bits are not compared.
- The MacBook checkout is at `7a70d747`, not at the workflow commit; the diff between them (9 files: workflows, docs, AGENTS.md, STATUS.md, CHANGELOG, SGP4 and Hawking scripts) has no change under src/, crates/ or docs/verify/insn-fuzzer/.
- Three hosts, two of them GitHub-hosted VMs: not an independent reproduction.
