# Receipt: libwebp and secp256k1 on an Apple M3 (29 Nov 2026)

| Box | Result |
| --- | --- |
| **Machine Check, libwebp** | **Matched.** 6 runs (O2 and O3 x interpreter, Tier-3, Tier-4) against a native M3 oracle: every run exited 0, printed 57 lines and was byte-identical to `webp.ref`. Instruction counts agreed across engines (O2 14,429,300,726; O3 14,417,547,857; 1183 syscalls). Wall: Tier-4 135.972/134.765 s, interpreter 550.012/550.160 s, Tier-3 342.676/344.132 s. |
| **Machine Check, secp256k1** | **Matched, default coverage only.** secp_O2 on Tier-4: rc=0, 245 stdout lines, 119/119 PASSED, 0 FAILED, 3 skips, names match native with times stripped; 174,645,164,424 instructions, 56,167 syscalls, wall 3329 s. The native oracle's execution time was 7.908 s. One build on one engine, logs only, not a PR. |

The two READMEs inside the folder record the details, and summary.log is each run's diary. The emulator and the oracle both ran on the same ARM64 Mac, and the engines of one emulator share a decoder, so engine agreement is regression evidence; the native oracle is the reference. libwebp compared 56 cases (7 sizes x 8 modes) plus a summary line. secp256k1 ran only `secp_O2` on Tier-4 with `-log=1 -iterations=1 -seed=0123456789abcdef0123456789abcdef`; the 3 skipped lines are "iteration count too low".

## Rerun it

- Date: 2026-11-29, times in SAST (the folder's READMEs say Africa/Johannesburg).
- Runner commits: `6124d860814f794be0d35e4f0d510f4ef91ab8f8` (libwebp) and `801536a75a714c3c2e3cc779d9e8d7b76daf6f2e` (secp256k1), recorded in PROVENANCE.md.
- Environment: Apple M3 MacBook, macOS 26.6.2 / 25G83, 8 cores, 16 GiB; rustc 1.98.0, Apple clang 21.0.0, Zig 0.17.1.
- Upstream pins: libwebp `5eddebf239648449cbf97dc73ede61e4eddf58ae` (v1.6.0-424); secp256k1 `7a4bb01c9ca138decbb029aff4324cf063856217` (v0.8.0-129).
- Not rerunnable as one command: libwebp and secp256k1 ran separately, with different commits, scripts and native oracles; the per-target steps are in the two READMEs.

## Limits of this check

- Two workloads, one Mac, one run per engine.
- The MANIFEST header says the binaries were omitted when the evidence was archived from Google Drive.
- The archive holds 4 of the 6 raw run directories; O2-tier3 and O3-tier4 appear only in run.log and summary.log, with no raw run directory.
- The secp256k1 run is default coverage only (one build, one engine).
- Not independently reviewed.
