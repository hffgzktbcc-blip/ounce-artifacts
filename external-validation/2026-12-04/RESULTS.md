# External Third-Party Validation Runs (2026-12-04)

- **`ounce-core` commit:** `a5dad958addc5d09c76061cf0e87c026e3f0dd9c` (`v0.13.1`, built with `--features native-jit` on `aarch64-macos`)
- **Compilers:** `zig cc 0.17.1` (`-target aarch64-linux-musl -O2`), `rustc` + `rust-lld` (`aarch64-unknown-linux-musl`, static CRT)
- **Important caveat:** These are third-party upstream test suites compiled and executed locally via `ounce-core run-elf` across Interpreter, Tier-3, and Tier-4. Under [ounce-core `LIMITS.md`](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/LIMITS.md), they establish bounded-verified conformance on the listed upstream tests, not third-party *independent reproduction* (which requires an outside person running them on their own machine).

---

## 1. Arm `ARM-software/optimized-routines` (`18338174d3812d660564e7660a3dc4537252262b`)

| Test | Interpreter | Tier-3 | Tier-4 | Notes |
|---|---|---|---|---|
| `string/test/strlen` (`__strlen_aarch64`, `__strlen_aarch64_mte`) | `rc=0` PASS | `rc=0` PASS | `rc=0` PASS | 23,667,650 instructions |
| `string/test/memcmp` | — | — | `rc=73` | Exhausted 5B instruction budget (Arm exhaustive `LEN=250000` matrix) |
| `string/test/memcpy`, `memmove`, `memset`, `memchr` | `rc=73` | `rc=73` | `rc=73` | Exhausted 200M–2B instruction budget |

Logs: [`arm-optimized-routines/summary.txt`](arm-optimized-routines/summary.txt), [`arm-optimized-routines/runs.log`](arm-optimized-routines/runs.log).

---

## 2. QEMU `tests/tcg/aarch64` (`f210851c088e477e9b79fa906b60c4f15a8bb011`)

| Test | Interpreter | Tier-3 | Tier-4 | Notes |
|---|---|---|---|---|
| `test-2150` | `rc=0` PASS | `rc=0` PASS | `rc=0` PASS | Passed on all 3 engines |
| `test-2248` | `rc=0` PASS | `rc=0` PASS | `rc=0` PASS | Passed on all 3 engines |
| `test-2375` | `rc=0` PASS | `rc=0` PASS | `rc=0` PASS | Passed on all 3 engines |
| `test-aes` (`-mcpu=generic+aes`) | `rc=0` PASS | `rc=0` PASS | `rc=0` PASS | Passed on all 3 engines |
| `lse2-fault` | `rc=70` | `rc=70` | `rc=70` | Real gap: unimplemented Linux syscall `194` (`shmget`) |
| `pcalign-a64` | `rc=71` | `rc=71` | `rc=71` | Real gap in the build tested (`a5dad958`): unaligned PC (`0x1011511`) fetched instead of raising PC-alignment `SIGBUS`. Fixed afterwards by ounce-core #822 (`a513488`, merged 4 Dec 2026); a later check with hand-written guests (BR/BLR to unaligned targets, with and without a SIGBUS handler) exited 135 or ran the handler on all three engines, and `qemu-aarch64` agreed. The QEMU `pcalign-a64` binary itself has not been re-run on the fixed build |
| `sysregs` | `rc=1` | `rc=1` | `rc=1` | Real gap: `sysregs` check failed (`rc=1`) |
| `dcpop`, `dcpodp`, `test-826` | skipped | skipped | skipped | Require `ccpp`/`ccdp`/`sve2` features not compiled/advertised |

Logs: [`qemu-tcg-aarch64/summary.txt`](qemu-tcg-aarch64/summary.txt), [`qemu-tcg-aarch64/runs.log`](qemu-tcg-aarch64/runs.log).

---

## 3. Unmodified `crates.io` Crates via `ounce-core run-elf` (`aarch64-unknown-linux-musl`)

| Crate | Host `cargo test` | Interpreter | Tier-3 | Tier-4 | Notes |
|---|---|---|---|---|---|
| `cpufeatures-0.3.1` (`aarch64` test) | `rc=0` (1 pass) | `rc=0` (2 pass) | `rc=0` (2 pass) | `rc=0` (2 pass) | Exercises `AT_HWCAP` / `MRS ID_AA64ISAR0_EL1` |
| `fnv-1.0.7` | `rc=0` (2 pass) | `rc=0` (1 pass) | `rc=0` (1 pass) | `rc=0` (1 pass) | `fnv` lib test |
| `scopeguard-1.2.0` (`scopeguard` lib) | `rc=0` (6 pass) | `rc=0` (8 pass) | `rc=0` (8 pass) | `rc=0` (8 pass) | `readme` integration bin exited `101` on all 3 tiers |
| `subtle-2.6.1` (`mod` test) | `rc=0` (7 pass) | `rc=0` (28 pass) | `rc=0` (28 pass) | `rc=0` (28 pass) | Constant-time crypto primitives |
| `zeroize-1.9.0` (`alloc` + `zeroize`) | `rc=0` (9 pass) | `rc=0` (2 + 16 pass) | `rc=0` (2 + 16 pass) | `rc=0` (2 + 16 pass) | Both `alloc` and `zeroize` test binaries pass |

Logs: [`crates-cross-runner/summary.txt`](crates-cross-runner/summary.txt), [`crates-cross-runner/runs.log`](crates-cross-runner/runs.log).
