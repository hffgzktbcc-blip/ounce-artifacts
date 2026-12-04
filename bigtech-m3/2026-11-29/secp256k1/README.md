# secp256k1 bigtech default run — Apple M3, 29 Nov 2026

Default coverage only: `secp_O2` on Tier-4. Not a PR; logs only.

## Host and toolchain

- Darwin arm64, macOS 26.6.2 (25G83), 8 cores, 16 GiB
- rustc 1.98.0 (88d9e12ae 2026-08-18)
- Zig 0.17.1 (tarball sha256 `75f1bc7a1e9852f17ec9a0c1895f767c4ec56d46bc8a834920eece1d0359dd8d`)
- Apple clang 21.0.0 (clang-2100.4.1.1)
- ounce-core `801536a75a714c3c2e3cc779d9e8d7b76daf6f2e` (origin/main at start of run; #632), built `--release --locked --features native-jit` (38.90s)
- Script: Repro commit `da7e6f90` `scripts/verify/secp256k1.sh` (defaults: secp_O2, tier4)
- secp256k1 pin `7a4bb01c9ca138decbb029aff4324cf063856217` (v0.8.0-129)
- Args: `-log=1 -iterations=1 -seed=0123456789abcdef0123456789abcdef`

## Binaries (sizes via stat, not ls)

- secp_native 48,358,792 bytes
- secp_O2 51,426,928 bytes

## Results

All times Africa/Johannesburg (SAST, UTC+2).

- Script started 13:31:49 SAST, exited 0 at 14:28:11 SAST
- Native oracle: rc=0, 245 stdout lines, 119/119 PASSED, 0 FAILED, 3 "Skipping" lines (iteration count too low), `Total execution time: 7.908 seconds`
- secp_O2 Tier-4: rc=0, wall 3329s, 245 stdout lines, 119/119 PASSED, 0 FAILED, 3 "Skipping" lines, names match native (times stripped), `Total execution time: 3328.937 seconds`
- run-elf: `engine=Tier-4 instructions=174645164424 syscalls=56167`
- Heaviest guest case: `run_silentpayments_test_vectors` PASSED in 1472.663s (native 3.125s)
- Verdict from the script: all 1 runs (1 builds x 1 engines): 119 tests PASSED, 0 FAILED

Native printed the required 119 PASSED lines, 0 FAILED, the pinned seed and iterations, and a "Total execution time:" line.

## Repro

Work in a temp dir or worktree of the canonical clone; do not use a personal project checkout. Need at least 2 GiB free. One heavy job at a time.

1. Check out ounce-core at `801536a75a714c3c2e3cc779d9e8d7b76daf6f2e` (or later `main` if you only need the script once it is committed).
2. Build: `cargo build --release --locked --features native-jit`
3. Use Repro's `scripts/verify/secp256k1.sh` from commit `da7e6f90c12e2422ee12f0d248c8dda6b0a78afd` (defaults: `secp_O2` / `tier4` only; ~65 minutes).
4. The script clones secp256k1 at the pin above, builds `secp_native` and `secp_O2` with Zig 0.17.1, runs the native oracle, then `ounce-core run-elf secp_O2 --cpu=tier4 --max-insns=400000000000 -- -log=1 -iterations=1 -seed=0123456789abcdef0123456789abcdef`.
5. Compare stdout to this archive's `out.native` / `out.secp_O2.tier4` with times stripped. Expect 119 PASSED, 0 FAILED, matching test names, and an instructions line on stderr.

Do not commit or upload raw `ls -la` build logs; they can include a local account name. Sizes here were recorded with `stat`.
