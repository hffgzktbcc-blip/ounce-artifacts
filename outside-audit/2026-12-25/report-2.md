# ounce-core on real ARM hardware, 25 December 2026 (second round)

**What ran:** GitHub's Linux ARM runners, as the owner chose, against main **bdc3e252** (two Tier-4 commits newer than this morning's 0d6765de: exclusives and CAS are now compiled).

**Chips:** Arm Neoverse cores, part 0xd49 (Neoverse N2) and part 0xd84, both under Linux 7.0 on Azure.

**What I changed on GitHub, with the owner's yes:**
- I started 12 existing workflow runs by hand.
- I pushed one throwaway branch, `audit/arm-2026-12-25`. It got three commits: my tests, then two fixes to how they report.
- Nothing touched main. No issues or comments were made.
- **GitHub refused my delete of the branch through this connection, so it is still there for you to delete** (repo, Branches, `audit/arm-2026-12-25`).

Copies of the branch's files and its results are in `repro-2026-12-25-arm/` beside this report.

**Verdict.**
- Against the real chip, the three core engines (interpreter, Tier-3, Tier-4) got every random program right: **10,800 programs**, plus about 3.6 million single instructions from the existing fuzzers.
- The real chip confirms this morning's half-written-store bug. It now covers four store forms.
- The native engine (`--cpu=native`) is the weak spot. It gave wrong results on 18 random programs and refuses self-modifying code.

## Findings, most serious first

### HIGH-1 (confirmed on the chip). Four store forms write half their data before a fault; the chip writes nothing
- **Test:** a store that crosses into an unmapped page, then a SIGSEGV handler reads the first half (`special.py`, section 1).

| Store | Chip | Interpreter / Tier-3 / Tier-4 | Native engine |
|---|---|---|---|
| `STR Q0, [X22]` | nothing written | **first 8 bytes written** | nothing |
| `STP D0, D1, [X22]` | nothing | **first 8 written** | nothing |
| `STP X0, X1, [X22]` | nothing | **first 8 written** | nothing |
| `STP W0, W1, [X22, #4]` | nothing | **first 4 written** | nothing |
| `STUR Q`, `STR Q` post-index and register offset, `ST1`, `STP Q`, `STR X` across the page | nothing | nothing | nothing |

- This morning it looked like the emulator breaking its own rule. Now it is a wrong result against real silicon in a project whose whole point is matching real silicon.
- **Cause:** the interpreter's `SimdLoadStoreQ` and the pair stores write two halves with separate writes (`src/cpu/interpreter.rs` about line 2158). Tier-3 and Tier-4 copy the interpreter.
- **Fix:** check the whole range before the first write, for every multi-register store. Add a cross-page fault test for each store form.

### HIGH-2. A forking guest makes the host use 6.8 GB on an ARM host too
- The same 2 KB guest (`forkmem.S`) reached **6,821 MiB** on Tier-3 and **6,823 MiB** on Tier-4, on a 16 GB ARM runner. That matches the x86 result to the megabyte.
- No memory budget covers the whole process family (see this morning's report).

### MEDIUM-1. The native engine gets 18 of 10,800 random programs wrong
- **Scope:** interpreter, Tier-3 and Tier-4 matched the chip on all 10,800. `--cpu=native` differed on 18. I only counted programs whose result the chip itself repeated three times. 11 runs where a store-exclusive failed on the chip were set aside.
- **12 "adv" programs: wrong NZCV flags** (for example the chip gives N and C, native gives N only).
  - All 12 contain `RMIF`. Only 140 of 300 "adv" programs do, so chance alone is very unlikely (about 1 in 10,000).
  - My best guess: the native engine loses flags around `RMIF`, or around its own patched code next to it. I could not confirm this from here.
- **6 branchy programs with exclusive pairs: wrong memory or registers** (one register, `x8`, one pair of vector registers, four memory windows). I did not isolate the cause.
- **Reproduce:** seeds and profiles are in `random-programs-results.txt`. Run `GEN_FULL_LSE=1 python3 gen.py SEED out.S adv`, build with the `-march` in the workflow, then compare `./out` with `ounce-core run-elf out --cpu=native` on a Linux ARM64 host.
- I did not find this documented. The README's science rows don't use native mode, but the differential workflow offers `native` as an engine.

### LOW-1. The native engine stops self-modifying code that the chip and the other engines run
- `smc.S` patches its own code, with the cache maintenance Linux requires. The chip, interpreter, Tier-3 and Tier-4 all print `1226`.
- `--cpu=native` stops with status 71: "native rewritten code changed ... reload the guest image in a fresh native engine".
- Any JIT guest (Java, JavaScript, LuaJIT) would stop the same way. LIMITS.md doesn't say so.

### LOW-2. The `int` fuzz family fails on this runner because of tag instructions the chip doesn't advertise
- The `int` family is set to fail on any word the emulator hasn't implemented. On the N2 runner it failed: the chip ran **1,885 words in 67 classes that ounce-core treats as unimplemented**.
- All of them are tag arithmetic: `ADDG`, `SUBG`, `SUBP`, `SUBPS`. The chip's Linux feature list doesn't include `mte`, yet the chip runs them.
- ounce-core not running them matches what Linux advertises, so this isn't an emulator bug. But the zero baseline (`nightly-unimplemented-baseline.json`) only holds on Apple chips, so a dispatch of `int` on the Linux ARM runner always fails.
- On the 347,820 integer words both ran, there were 0 mismatches on Tier-3 and Tier-4.

### LOW-3. The SVE run with Arm's Sail model fails on the model's own feature set
- **ounce-core against the chip (SVE family, 20,000 words):** 7,299 compared, 0 mismatches, every predicate the same. 2,754 words in 781 classes are SVE2 and newer, which ounce-core doesn't implement (documented).
- **The Sail step then failed:** the model ran 651 words the chip calls undefined, 6 the other way round, and gave no result on 157. Both ran 10,047 words with identical results and 0 mismatches.
- The failure is in how the oracle's feature set is configured, not in ounce-core. As it stands, the `sail=true` option can't pass on this runner.

### LOW-4. Tier-4 compile cost is mostly an x86 problem
- The 2,000-instruction FP block took 0.27 s on Tier-4 on the ARM host, against 3.3 s on this morning's x86 host. On ARM hosts the compile-time finding is minor. On x86 it stands.

### Small wording point
- The `crates` input of the differential workflow says "the test suites of nine real Rust crates". The run tested **24 crates** (61 test binaries, 2,703 tests), as REAL_CRATES.md says.

## What held up

| Check | Scale | Result |
|---|---|---|
| Random programs: chip vs interpreter, Tier-3, Tier-4. Integer, FP (random FPCR rounding/FZ/DN), loads/stores, LSE atomics **including signed and unsigned max/min**, CAS, exclusives, branches, crypto, FlagM | 10,800 programs, each looped 1 to 200 times | **0 mismatches** on all three core engines |
| Nightly fuzz on the chip, default data-processing families | 402,649 words | 0 mismatches (Tier-3 and Tier-4), 0 unimplemented |
| Fuzz: loads and stores (memory compared) | 613,023 cases | 0 mismatches |
| Fuzz: LSE atomics and CAS/CASP | 456,776 cases | 0 mismatches |
| Fuzz: load/store-exclusives (now compiled by Tier-4) | 919,970 cases | 0 mismatches |
| Fuzz: conditional branches | 812,858 words | 0 mismatches |
| Fuzz: integer | 347,820 words | 0 mismatches (MTE words aside, see LOW-2) |
| TestFloat level 1 against the chip, with and without FZ | full run | passed; Tier-3 and Tier-4 0 mismatches in the lines shown |
| Differential `crates` on the N2 | 24 crates, 2,703 tests | run-elf matches the chip |
| Differential `heavy` (zstd, sqlite, linalg, sort) | full size on Tier-4 | identical to the chip |
| Full test suite on the ARM host, Tier-4 and native built in | 1,113 tests | 1,112 passed, 0 failed, 1 ignored |
| Fault inside a hot loop (registers and pc in the signal frame) | all engines | identical to the chip, native included |
| Sandbox escapes with `--root` on an ARM host | 21 paths + scratch symlinks | the host secret never leaked; writes give `EROFS` |
| Corrupted ELF files and system-call storms on an ARM host | 1,500 + 600 | no host panic, signal or hang |

## Still running, or not run
- When I wrote this, the **default differential run** (its Linux ARM64 ELF matrix) and the **conformance scoreboards** (gcc-torture, csmith, yarpgen, musl, qemu-tcg, micropython, compcert) were still going. The scoreboards can take up to 5 hours. Their results aren't in this report.
- The macOS job inside the default differential run was cancelled after 16 minutes. The Linux and Windows jobs passed.
- **Not checked:**
  - the aux vector, which differs from the chip by design because ounce-core advertises its own features;
  - BF16 values;
  - an Apple chip in this round;
  - multi-threaded races.
- **I couldn't download** the runs' artifact files from here, because the storage host is blocked. All numbers come from the job logs.
