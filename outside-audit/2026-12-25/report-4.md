# Big programs run through ounce-core: what was really run, 25 Dec 2026

Read-only audit of every large real-world program the repos say ran under ounce-core. Repos read at ounce-core `aaaaf0c4` (main, #1647) and ounce-artifacts `bc1ecb2`. Nothing was pushed, opened or started on GitHub for this report. Job logs were read through the GitHub API, because artifact downloads are blocked from this machine.

## Bottom line

The everyday evidence is strong: 63 real C programs (Lua, SQLite, QuickJS, zstd, wasm3, Monocypher and others) are compared with a real Neoverse-N2 chip on every push to main, 181 rows, 0 failures on the newest finished run (51763870748, `1e24c0d7`). Genomics, F1 telemetry, the heavy workloads and 24 Rust crates also hold up.

What is buried is mostly on the edges, and four things are worse than buried:

1. This morning's conformance scoreboard found **137 mismatches against the chip** and still shows green, because the job runs with `--no-fail-on-gap`. 92 of them are in musl's libc-test and QEMU's own tests, and those results are written down nowhere.
2. **"Arm optimized-routines"** is listed as a checked workload. The script checks 3 string functions plus a checksum, and 4 of the 6 main routines ran out of budget in the only full outside run.
3. **"libpng"** is listed as a checked workload. There is no libpng harness; the PNG harness is lodepng, a different library. The libpng 168/168 number is from v0.11.0 and its script was never committed.
4. **secp256k1 "119/119"** is one -O2 build, Tier-4 only, at 1 iteration instead of 16, with 3 tests skipping their checks. Tier-3 and the interpreter never finished.

## Severity-ranked findings

| # | Severity | Program | What the repo says | What actually ran | Where it is |
|---|---|---|---|---|---|
| 1 | High | musl libc-test, QEMU `tests/tcg/aarch64` | DETAILS: "musl libc-test 276 pass, 198/199 math", reference not recorded, "scripts not committed" | The script has been committed since 7 Dec (#893). Run 51741883535 this morning (`bdc3e252`, Neoverse-N2, native reference): libc-test functional 59 or 60 of 77 pass per engine (8 or 9 exit mismatches, 2 signal mismatches, 1 output mismatch, 5 unsupported syscalls, 1 timeout); regression 57 of 71 (12 exit mismatches, 1 signal mismatch, 1 unsupported syscall); math 199/199. QEMU tcg: 16 of 33 pass per engine, 5 do not build, 5 hit unimplemented instructions, 5 print different output, 1 exits differently, 1 needs an unsupported syscall. The 7 Dec runs showed 99 mismatches; nothing in docs/ mentions either suite's newer results | ounce-core `scripts/verify/external_scoreboards.sh`, `docs/DETAILS.md:95`; Actions run 51741883535 |
| 2 | High | Conformance scoreboard as a whole | Manual workflow, runs green | `--no-fail-on-gap` makes the job pass with any number of mismatches. Today: RESULT 137 mismatches, conclusion success. The badge-style signal is green while the content is not | `.github/workflows/conformance-scoreboards.yml` args line |
| 3 | High | Arm optimized-routines | WHAT_WORKS_TODAY line 10 lists "Arm optimized-routines" among checked workloads | Default `arm-routines.sh` builds `__mtag_tag_region`, `__mtag_tag_zero_region`, strlen, memset and chksum; runs mtag and strlen on all three engines and memset and chksum on Tier-3 and Tier-4 only; then prints "verification passed across interpreter, tier3, and tier4". The full 17 suites run only with `ARM_ROUTINES_FULL=1`, on Tier-4. One CI run ever (5 Dec, default path). The 4 Dec outside run (v0.13.1, M3): only strlen passed on every engine; memcpy, memmove, memset and memchr hit the 5-billion-instruction budget (rc 73) on all engines, memcmp on Tier-4 | `scripts/verify/arm-routines.sh`; ounce-artifacts `external-validation/2026-12-04/RESULTS.md` |
| 4 | High | libpng | WHAT_WORKS_TODAY line 10: "real C libraries ... `libpng`" | No libpng harness in `differential.json` (70 entries); the PNG harness is `lodepng`. libpng 168/168 comes from the v0.11.0 notes at `a218bc4`, and DETAILS says its script was never committed | `docs/WHAT_WORKS_TODAY.md:10`, `docs/DETAILS.md` |
| 5 | High | secp256k1 | DETAILS: "secp256k1 119/119 (Tier-4 only)" | One build (`secp_O2`), Tier-4 only, `-iterations=1` (suite default 16). 3 tests print "Skipping ... (iteration count too low)" and are inside the 119. 3,329 s on Tier-4 against 7.9 s native (about 420 times slower). `secp_O3` was built and never run. On 23 Nov Tier-3 stopped at 112/119 and the interpreter at 107/119 (-O2), and both were killed at 41/119 at -O3. Not in the push matrix; last run 29 Nov | `docs/verify/secp256k1-bigtech/`, ounce-artifacts `bigtech-m3/2026-11-29/RECEIPT.md` |
| 6 | Medium | SGP4 (Space-Track) | DETAILS: "SGP4 962/1,222 (mostly a host-libm difference)" | 962 lines bit-identical, 260 differ (median 1 to 2 ulp, max 765,293 ulp near zero). The repo's own 16 Dec libm swap explains 51 of the 260 and says "other 209 rows are NOT reproduced by swapping the libm". So "mostly libm" is contradicted by its own later check | `docs/verify/bigtech-2026-11-23.md`, `docs/DETAILS.md` |
| 7 | Medium | Stale one-off suites | Listed as results | Not in the push matrix and not rerun since: secp256k1, libwebp, s2n-bignum, simdjson (29 Nov), arm-routines and TestFloat (5 Dec), tcc self-host (2 Dec). 391 commits have touched `src/` since 29 Nov | Actions history of `differential.yml` on-demand targets |
| 8 | Medium | Uncommitted v0.11.0 results | v0.11.0 release notes | PolyBench 60/60, QuickJS 5/5 at `-O3 -mcpu=apple_m1`, libpng 168/168, libdeflate 1,800, bzip2 140/140, brotli 205/205, PCRE2 51/51, Paranoia 4/4, FZ/DN 144/144 and FP16 595,472 have no committed script. DETAILS says so honestly; the release notes and WHAT_WORKS_TODAY do not | `docs/DETAILS.md`, `docs/releases/v0.11.0.md` |
| 9 | Medium | crates.io crates | REAL_CRATES: 24 crates' tests "pass ... with the same per-test results as a native run" | Tier-4 only, no doc-tests, first runs compared with x86-64 native. The 4 Dec cross-runner run had test counts that differ between host and guest (subtle 7 vs 28, zeroize 9 vs 2+16, scopeguard 6 vs 8, fnv 2 vs 1, cpufeatures 1 vs 2) and scopeguard's readme binary exited 101 on all three engines. Today's `crates` run passed | `docs/REAL_CRATES.md`; ounce-artifacts `external-validation/2026-12-04` |
| 10 | Medium | Reference quality of the harnesses | "compared with native" | 64 of 70 harnesses take their expected output from a separate host build of the same C source, not the exact ELF; only 6 run the exact ELF on the chip. On the ARM runner the `diverge` check does compare with the chip, so the push matrix is sound. The x86, macOS and Windows `linux-library` job compares with a host build or QEMU only | `docs/verify/differential.json` (`elf_reference`), `scripts/verify_linux_elf.py` |
| 11 | Medium | Engine coverage on push | "interpreter, Tier-3, Tier-4" | The push matrix runs Tier-3, Tier-4 and `diverge`. The interpreter and `--cpu=native` are not in it. Heavy harnesses get -O1 and -O2 only | `scripts/run_linux_arm64_matrix.py`, run 51763870748 |
| 12 | Low | BLAKE3, pmull | 29 Nov ARM record "50 of 51 passed" | pmull did not build. The `blake3` name resolved to the suite, so the BLAKE3 harness itself was not run that day. The x86 oracle line is "NOT run for this record; untested" | `docs/verify/differential-linux-arm-2026-11-29`, `docs/verify/blake3-bigtech/PINS.txt` |
| 13 | Low | simdjson, tcc | Results | simdjson's original inputs "were never committed and could not be recovered, so six inputs were chosen". tcc self-host: "The compiler ELF hash is not reproducible from this script as written" | `docs/verify/simdjson-bigtech/PINS.txt`, `docs/verify/tcc-selfhost/` |
| 14 | Low | Heavy workloads | "Every engine's stdout was byte-identical" | True, but only Tier-4 ran full size (256 MiB zstd, 500k SQLite rows, n=1024 linalg, 32 Mi keys). Interpreter and Tier-3 ran 1/16 size | `docs/verify/heavy/README.md` |
| 15 | Low | chem-rdkit, alphafold-fape, alphagenome-avi | Harness names | Original hand-written C. RDKit, AlphaFold and AlphaGenome are not run. The chemistry oracle checks only heavy-atom count, ring count and molecular weight; fingerprints and energies are checked only for being finite and self-consistent | `docs/verify/differential.json` |
| 16 | Low | Genomics (samtools, bcftools, BWA, seqtk) | 25 Dec: all steps PASS | 99 PASS rows on interpreter, Tier-3 and Tier-4, against native AArch64. Caveats are written: 29,829 bp genome and 100 read pairs, one thread, a `realloc(NULL,0)` shim linked into BWA, an original `bwa index` driver, no bz2, lzma, curl or curses, CRAM read without `-T`. It found a real bug (#929, `faccessat`) | ounce-core `docs/verify/genomics-tools/README.md`; ounce-artifacts `genomics-tools/2026-12-25` |
| 17 | Low | libwebp, M3 archive | 57/57 on six runs | Holds, but the archive has 4 of the 6 raw run directories, the binaries were left out, and it is not rerunnable as one command. The 23 Nov page says the interpreter was not run at -O3; the 29 Nov receipt says it was | ounce-artifacts `bigtech-m3/2026-11-29/RECEIPT.md` |

## What holds up

- **Push matrix:** 63 harnesses, 181 rows, 0 failures, against a Neoverse-N2 on every push to main (run 51763870748). This is the strongest evidence in the project and it is fresh.
- **Scoreboard suites that pass:** today, per engine, gcc torture 196/196 built tests, CompCert 72/72, MicroPython 576/576, Csmith 279/279 compared (21 seeds time out on the chip itself), YARPGen 222/222 compared. The 15 YARPGen programs that cannot load (static data over the 1 GiB loader limit) and 63 that do not link are written down honestly in DETAILS.
- **F1 telemetry (25 Dec):** real 2024 Bahrain race data; the C pipeline is byte-identical on all three engines, and real CPython with FastF1 3.6.1 is byte-identical on Tier-3 and Tier-4 (about 24 billion instructions each).
- **Genomics (25 Dec), heavy (29 Nov, run again today), crates (run again today), s2n-bignum 397/397 after the FEAT_AES fix, libmpdec 148/148.**

## Rerun here today

Built ounce-core at `aaaaf0c4` (x86-64 host, Tier-4 enabled) and replayed all 37 committed M3 repro programs from ounce-artifacts `skeptic/` on the interpreter, Tier-3 and Tier-4.

- The three engines agreed with each other on all 37.
- 24 have a recorded chip run. 18 match the chip exactly on every engine.
- 2 (`pr969_torture`, `proc_urandom`) differ only in the length of `readlink(/proc/self/exe)`, because the chip ran the file as `/x`. That is the setup, not the emulator.
- 4 still differ, and each is already written in the skeptic README: the MTE `GMI` word stops the run as unimplemented (rc 71) instead of raising SIGILL to the program (`insn_probe`: chip `ok=67 sigill=133`); an unhandled memory fault exits 71 instead of Linux's 139 (the v1 contract); the loader rejects a truncated segment that Linux maps (72 vs 139); and one truncated ELF gives 71 where Linux gives SIGBUS 135, still marked Open.

Not rerun here: the C harnesses and scoreboard suites need an AArch64 C toolchain. The project pins Zig 0.17.1 through pip, and installing it is a step for your yes. There is also no ARM chip here to compare with.

## What I'd fix first

1. Write the musl libc-test and QEMU tcg numbers into DETAILS, replace the stale "scripts not committed" row, and either list the failing tests or open issues for them.
2. Drop `--no-fail-on-gap` from the scoreboard workflow, or name the job so that green cannot be read as "no mismatches".
3. Take "Arm optimized-routines" and "libpng" out of WHAT_WORKS_TODAY, or change them to "strlen and memset from optimized-routines" and "lodepng". Make `arm-routines.sh` print the engines it really ran.
4. Rerun secp256k1 at the default 16 iterations on Tier-3 and Tier-4 on the ARM runner, and state it as "116 run, 3 skipped" until then.
5. Change the SGP4 line to "260 differ, 51 explained by libm, 209 unexplained".
6. Put the stale suites (secp256k1, libwebp, s2n-bignum, simdjson) on a weekly schedule.
