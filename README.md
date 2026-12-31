<p align="center"><img src="assets/ounce-artifacts-banner.svg" alt="ounce-artifacts, part of the Ounce ecosystem with ounce-core and assay" width="100%"></p>

# ounce-artifacts

[![Verify manifests](https://github.com/hffgzktbcc-blip/ounce-artifacts/actions/workflows/verify.yml/badge.svg)](https://github.com/hffgzktbcc-blip/ounce-artifacts/actions/workflows/verify.yml)
[![Safety scans](https://github.com/hffgzktbcc-blip/ounce-artifacts/actions/workflows/trust-scan.yml/badge.svg)](https://github.com/hffgzktbcc-blip/ounce-artifacts/actions/workflows/trust-scan.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/hffgzktbcc-blip/ounce-artifacts/badge)](https://scorecard.dev/viewer/?uri=github.com/hffgzktbcc-blip/ounce-artifacts)

Archived logs, data, and figures associated with [ounce-core](https://github.com/hffgzktbcc-blip/ounce-core) ([website](https://hffgzktbcc-blip.github.io/ounce-core/)), kept here so the main repository stays small. Not every folder is hardware-verified emulator output; see the **[Site Map](SITEMAP.md)** or the table below for what each folder runs and whether it uses the emulator.

Archived domains include:
- **Analogue Hawking radiation (partly emulated):** truncated-Wigner analogue Hawking radiation (`analogue-hawking/`) - a standalone Python (`numpy`/`scipy`) classical simulation, no quantum hardware. The large 2000-trajectory run was native on x86-64 (not emulated); smaller configs, and on 26 December 480 of 6,000 full-length trajectories, were also run under the `ounce-core` emulator. The table below says which folder is which
- **Orbital mechanics:** real Space-Track propagation (`spacetrack-sgp4/`) and a separate seeded **synthetic** SGP4 run (`synthetic-sgp4/`, generated data, not Space-Track)
- **Big Tech & production C/Rust:** Apple M3 `libwebp` and `secp256k1`, `ARM-software/optimized-routines`, `Cyan4973/xxHash` (`5.2B+` instructions), QEMU TCG, and `crates.io` crates (`bigtech-m3/`, `external-validation/`)
- **Silicon-level instruction & IEEE-754 fuzzing:** 1M-word random instruction fuzzing and Berkeley TestFloat 3e against Apple M2 Pro / M3 and `ubuntu-24.04-arm` hardware (`insn-fuzz/`, `ubuntu-arm-fuzz/`)
- **Also here:** GPS satellite orbits, a recheck of published quantum error-correction data, quantum software, Arm SVE programs and maths, science programs, speed against qemu, genomics tools, race telemetry and paper checks

Each folder has a `MANIFEST.txt` with the sha256 of every file; some also record the commands that made it and the library versions. Each result folder also carries a `PROVENANCE.md` with its runner commit (or check-code pin for native/Assay checks), environment, hardware flag and rerun command or reason; see [RERUNNABILITY.md](RERUNNABILITY.md). Nothing here is a release; check the checksums before relying on a file.

| Folder | What it is | Made by |
|---|---|---|
| [`analogue-hawking/2026-12-02/`](analogue-hawking/2026-12-02/) | Standalone Python (`numpy`/`scipy`) classical truncated-Wigner analogue Hawking simulation run on x86-64 (2000 trajectories, seed 2026, t=150) and two no-horizon controls; **does not use the `ounce-core` emulator** and involves no quantum hardware. About 76 MB. | `tools/analogue-hawking/hawking_tw.py` at ounce-core commit [`bdb6c97`](https://github.com/hffgzktbcc-blip/ounce-core/commit/bdb6c9760388798ca6eb61f12721da75e09dd08b) (on x86-64, outside the emulator) |
| [`analogue-hawking/2026-12-09-ounce-core/`](analogue-hawking/2026-12-09-ounce-core/) | Small config (N=512, 8 trajectories, t=4) of the analogue Hawking script run under `ounce-core` (3 engines) against native Python on a real Apple M3 (docker linux/arm64); same output. Small folder. | `tools/analogue-hawking/ounce_twa_small.py` at ounce-core commit [`284bf79`](https://github.com/hffgzktbcc-blip/ounce-core/commit/284bf79a707c4ff8516a6445e2c75430ab175044) |
| [`analogue-hawking/2026-12-12-ounce-core/`](analogue-hawking/2026-12-12-ounce-core/) | Rerun of the small config (N=512, 8 trajectories, t=4): `ounce-core` interpreter/Tier-3/Tier-4 printed the same output as native Python in the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (`cmp` exit 0 on all three; 5,232,173,286 instructions). | `tools/analogue-hawking/ounce_twa_small.py` at ounce-core `13ef78f` |
| [`analogue-hawking/2026-12-12-ounce-core-medium/`](analogue-hawking/2026-12-12-ounce-core-medium/) | Medium config (N=512, 8 trajectories, t=8, nsnap=5, ~2x small config): `ounce-core` interpreter/Tier-3/Tier-4 agreed byte-for-byte in the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (5,594,439,710 instructions, 17,803 syscalls; Tier-4 +98 instructions, all outputs identical). Small folder. | `hawking_twa_medium.py` (driver) with `tools/analogue-hawking/hawking_tw.py` at ounce-core branch `feat/hawking-tier4-instruction-divergence` |
| [`analogue-hawking/2026-12-12-ounce-core-science/`](analogue-hawking/2026-12-12-ounce-core-science/) | Combined science check: `ounce-core` interpreter/Tier-3/Tier-4 printed byte-identical output (617,633,394,198 interpreter instructions, 21,705 syscalls; Tier-4 +74 on run 1, -641,068 on run 2, no output change). Horizon threshold not discriminating; ridge is a lead only. Earlier, less complete version of the 2026-12-13 run. Small folder. | `hawking_twa_science.py` (driver) with `hawking_tw.py`; ounce-core v1.0.1 local builds (see `commands.txt`/`versions.txt` in the folder) |
| [`analogue-hawking/2026-12-13-ounce-core-science/`](analogue-hawking/2026-12-13-ounce-core-science/) | Full science script (200 trajectories, t=100): `ounce-core` interpreter and Tier-4 printed byte-identical output in the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (617,633,394,198 instructions, 21,705 syscalls; Tier-4 +74 instructions, no output change). Also the mean-field (+67) and medium (+98) runs, the ratio-test rerun, two AI model reviews (Claude CLI and Nemotron, not outside human reviewers) and the instruction-count investigation. Min-G horizon line superseded: see 2026-12-13-native-reference (box-edge pixel). Small folder. | `hawking_twa_science.py` (driver) with `tools/analogue-hawking/hawking_tw.py`; local native-jit ounce-core build (no commit recorded) |
| [`analogue-hawking/2026-12-13-native-reference/`](analogue-hawking/2026-12-13-native-reference/) | Native AArch64 reference for the full science script (same Ubuntu userland, run directly on an M3 in a Linux VM): output byte-identical to `ounce-core` interpreter, Tier-3 and Tier-4. Follow-ups: the min-G "horizon ridge" sits across the periodic box edge; the windowed ridge statistic is 2.84 sigma on a fresh seed (rule needed 3); the vacuum check is seed-dependent at 1000 samples. Small folder. | scripts in the folder with `tools/analogue-hawking/hawking_tw.py` |
| [`analogue-hawking/2026-12-13-tier4-count/`](analogue-hawking/2026-12-13-tier4-count/) | The +67 Tier-4 instruction count did not reproduce on the mean-field script: interpreter and Tier-4 matched in 12 of 12 pairs on the same binary. Why 12 December differed is still unknown. | Machine check only; says nothing about the physics. |
| [`analogue-hawking/2026-12-26-full-length/`](analogue-hawking/2026-12-26-full-length/) | Full-length run (t=150) on Arm runners: 480 of 6,000 trajectories also under `ounce-core`, all identical to the chip. Horizon signal 3.10 sigma at 2,000 samples and 5.01 sigma at 8,000 with a new seed fixed in advance; controls flat. A computer model, not a black hole | ounce-core `02e354ea` |
| [`spacetrack-sgp4/2026-12-02/`](spacetrack-sgp4/2026-12-02/) | 407 real Space-Track TLEs (6 satellites, 18 Nov to 1 Dec 2026) with the SGP4 results: ounce-core engines on real inputs, the guest against an x86-64 build and against the Vallado `sgp4` package, and SGP4 consistency with later element sets. Read `RESULTS.md` first. About 6 MB. | ounce-core `run-elf` on dnwrnr/sgp4; `residuals.py`, `cross_vallado.py` in the folder. **Data: USSPACECOM via Space-Track.org; see `CITATION.txt`.** |
| [`igs-gps-orbits/2026-12-26/`](igs-gps-orbits/2026-12-26/) | 32 GPS satellites: orbits fitted to one day of real IGS tracking, predicted two days ahead and checked. ounce-core and qemu give the same numbers as a native x86-64 run. Read `RESULTS.md` first. | `orbit.py` in the folder. **Data: International GNSS Service and EGM96, downloaded by `run.sh`; see `CITATION.txt`.** |
| [`surface-code-recheck/2026-12-26/`](surface-code-recheck/2026-12-26/) | Google's published surface-code shots (Zenodo 6804040, 3.5 million) decoded again with PyMatching inside ounce-core: output identical to qemu and to a native run. The published PyMatching predictions are matched in all but 0.15% of shots; cause not shown. No quantum hardware. Read `RESULTS.md` first. | `decode.py` in the folder. **Data: Google Quantum AI, CC BY 4.0, downloaded by `run.sh`; see `CITATION.txt`.** |
| [`quantum-software/2026-12-27/`](quantum-software/2026-12-27/) | Published quantum programs (Cirq, ReCirq, OpenFermion, pennylane-cirq, Microsoft QDK) inside ounce-core beside qemu: no computed result differs; one missing system call found and since fixed. Simulation on an ordinary processor, no quantum hardware. | ounce-core `65369cb7` |
| [`bench-vs-qemu/2026-12-27/`](bench-vs-qemu/2026-12-27/) | Speed on ten open-source libraries: qemu is faster than ounce-core's emulating engines on all ten; `--cpu=native` on arm64 is faster than qemu on nine and fails on wasm3 | ounce-core `34bfb98d` |
| [`bench-vs-qemu/2026-12-27-tier4-1024/`](bench-vs-qemu/2026-12-27-tier4-1024/) | The same ten libraries after Tier-4 was changed to compile later: it gains on Tier-3 on all ten; qemu is still faster than every emulating engine | ounce-core `3dbe2e51` |
| [`synthetic-sgp4/2026-12-02/`](synthetic-sgp4/2026-12-02/) | 20,000 seeded synthetic TLEs (8 shards of 2,500) covering the SGP4 domain, including deliberately invalid ones; generator and manifest. Synthetic, not Space-Track data. About 3 MB. | `gen_tles.py` in the folder (seed 20261202) |
| [`insn-fuzz/2026-12-02/`](insn-fuzz/2026-12-02/) | Result of the ounce-core instruction fuzzer (1M words, seed 20261202) against a Linux AArch64 runner, an Apple M2 Pro runner and an Apple M3, plus the owner's M3 MacBook: 0 mismatches in 402,501 executed words per host. Summaries only. `LINUX_ARM_RUNNER.md`: the 15 integer-class probes and the edge corpus on the Linux runner (14 classes and the corpus have 0 mismatches; `dp_2source` red on the host-keyed `PACGA`). `TESTFLOAT_VS_HARDWARE.md` and two logs: Berkeley TestFloat 3e level-1 vectors (149 cases, 2,599,152 vectors per runner) run on the host CPU of the Linux runner and an Apple M1 VM, with 0 Tier-3/Tier-4 mismatches. | the `Nightly instruction fuzz` workflow, `runner`, `word_mask`, `word_value`, `corpus` inputs |
| [`bigtech-m3/2026-11-29/`](bigtech-m3/2026-11-29/) | Apple M3 differential logs and reports for `libwebp` (`-O2`/`-O3`) and `secp256k1` (`-O2`), archived without compiled binaries. | `ounce-core run-elf` on Apple M3 |
| [`external-validation/2026-12-04/`](external-validation/2026-12-04/) | Third-party upstream conformance runs (`ARM-software/optimized-routines`, `qemu/qemu` `tests/tcg/aarch64`, and 5 unmodified `crates.io` crates via `ounce-core run-elf`) across Interpreter, Tier-3, and Tier-4, including real gaps surfaced. Read `RESULTS.md` first. | `ounce-core` `a5dad958` (`v0.13.1`) |
| [`ubuntu-arm-fuzz/2026-12-04/`](ubuntu-arm-fuzz/2026-12-04/) | Hardware-verified `ubuntu-24.04-arm` `nightly-fuzz.yml` logs: Berkeley TestFloat 3e (`testfloat_ops=all`, run `47418842476`) and 1M-word random instruction fuzz (`47418850386`), both `success`. | `ounce-core` `013f94e3` (`nightly-fuzz.yml`) |
| [`external-validation/2026-12-05/`](external-validation/2026-12-05/) | `ubuntu-24.04-arm` differential verification runs (`interpreter`/`tier3`/`tier4`, `--features native-jit`): `ARM-software/optimized-routines` (`47487206207`), `Cyan4973/xxHash` `sanity_test` (49,948 tests, `5,201,244,922` instructions, `47487209838`), `testfloat` `-all1`/`-all2` (`47487212877`), and `byteorder` (680 tests, 0 diffs, `47487215655`). Read `RESULTS.md` first. | `ounce-core` `bee80e4f` (`v0.13.1`, `differential.yml`) |
| [`decode-oracle/2026-12-06/`](decode-oracle/2026-12-06/) | Differential check of the ounce-core A64 decoder against the independent `exarmo-aarch64 0.4.0` oracle: 1M random words (seed 20261206) and 19 ELFs. `BOTH_OK` 286,943, `BOTH_UNDEF` 596,084, `ORACLE_OK_OUNCE_UNDEF` 102,120, `OUNCE_OK_ORACLE_UNDEF` 0, 0 Tier B mismatches; Tier B leaves 75,222 words unchecked. Read `RESULTS.md` first. | `tools/decode-oracle` at ounce-core `a04a8e50` (`v1.1/decode-oracle`) |
| [`genomics-tools/2026-12-07/`](genomics-tools/2026-12-07/) | samtools/htslib 1.22.1, bcftools 1.22, BWA 0.7.19 and seqtk 1.5 on real SARS-CoV-2 read pairs: 99 of 99 engine steps (interpreter, Tier-3, Tier-4) byte-identical to the same ELFs run natively on `ubuntu-24.04-arm` (run `47856345829`). Results, hashes and the path-independent reference outputs. Reads: nf-core/test-datasets, see `CITATION.txt`. | `scripts/verify/genomics_tools.sh` at ounce-core `47d450b` (#930) |
| [`genomics-tools/2026-12-25/`](genomics-tools/2026-12-25/) | The same real SARS-CoV-2 read pairs and tools on `main` of 25 December: 99 of 99 engine steps (interpreter, Tier-3, Tier-4) byte-identical to the same ELFs run natively on `ubuntu-24.04-arm` (run `51759318899`). Results and hashes; outputs not stored. Reads: nf-core/test-datasets, see `CITATION.txt`. | `scripts/verify/genomics_tools.sh` at ounce-core `b729c9a1` |
| [`f1-telemetry/2026-12-25/`](f1-telemetry/2026-12-25/) | Real 2024 Bahrain GP race telemetry: a C pipeline on all three engines and real CPython with FastF1 3.6.1 on Tier-3 and Tier-4, byte-identical to native runs on an Arm Linux runner. | ounce-core `b729c9a1` |
| [`f1-telemetry/2026-12-07/`](f1-telemetry/2026-12-07/) | **Superseded** by the real-data run below. **Synthetic** telemetry (not F1 data) through a C pipeline and the real FastF1 3.6.1 on CPython: Tier-3 and Tier-4 output identical to native on `ubuntu-24.04-arm` (run `47859888781`). The FastF1 part needed the Python system-call stack that was then unmerged (#908 to #921). | `scripts/verify/f1_telemetry.sh` at ounce-core `45120da` (#931) |
| [`f1-telemetry/2026-12-07-openf1/`](f1-telemetry/2026-12-07-openf1/) | **Real** race telemetry (OpenF1, 2024 Bahrain Grand Prix; not stored here): C pipeline on all three engines and FastF1 3.6.1 on CPython under Tier-3 and Tier-4, identical to native on `ubuntu-24.04-arm` (run `47867113386`). The FastF1 part needed the Python system-call stack that was then unmerged. | `scripts/verify/f1_telemetry.sh` at ounce-core `a1f042d` (#932) |
| [`tier4-speed/2026-12-25/`](tier4-speed/2026-12-25/) | **Withdrawn as a speed claim.** Tier-4 timings of XSBench and RSBench on `ubuntu-24.04-arm`; both programs make up their own input data, so this is not a real-world speed result. Kept as the record of what was published and corrected. | `scripts/verify/tier4-speed.sh` at ounce-core `bdc3e252`, baseline `7517e8de` (run `51739244767`) |
| [`outside-audit/2026-12-25/`](outside-audit/2026-12-25/) | Four audit reports of 25 December (crash and resource attacks, real Arm chip comparisons, and which big programs were really run), with the two chip-run logs and where each finding stood when filed. | ounce-core `0d6765de`, `bdc3e252`, `760a1ae9`, `b729c9a1`, `aaaaf0c4` |
| [`tier4-speed-real/2026-12-25/`](tier4-speed-real/2026-12-25/) | Tier-4 run time on `cwebp`, `zstd` and simdjson with real public data on an Arm runner: 3.8% to 8.0% less time than before the coverage work, every output identical | ounce-core `6fc46519` |
| [`science-programs/2026-12-26/`](science-programs/2026-12-26/) | Science programs from Ubuntu (HMMER, minimap2, samtools, R, NumPy, SciPy and others) on real data: 21 of 21 outputs identical to the same programs run natively on the Arm runner | ounce-core `4274fab` |
| [`sve-programs/2026-12-26/`](sve-programs/2026-12-26/) | lz4, zstd, zlib, xxHash, SQLite and Lua built for Arm SVE: 36 of 36 comparisons identical to a native run on an Arm runner, at 128 bits and in ounce-core's experimental 256-bit mode. No 256-bit chip ran it | ounce-core `fa61e45` |
| [`sve-programs/2026-12-26-armv9/`](sve-programs/2026-12-26-armv9/) | The same six programs built for Armv9-A by gcc and by clang, and for Armv8.2 by gcc: 108 of 108 comparisons identical to a native run on an Arm runner, at 128 bits and in ounce-core's experimental 256-bit mode. No 256-bit chip ran it | ounce-core `22ac83f` |
| [`sve-math/2026-12-26/`](sve-math/2026-12-26/) | Arm's SVE maths library, 119 routines, 1,660,847 output lines: identical to a native run on an Arm runner at 128 bits and in ounce-core's experimental 256-bit mode. No 256-bit chip ran it | ounce-core `aa4cf26` |
| [`sve-strings/2026-12-26/`](sve-strings/2026-12-26/) | Arm's own tests of its SVE string functions: all 11 programs print the same under ounce-core as natively, at 128 and 256 bits. No 256-bit chip ran it | ounce-core `aa4cf26` |
| [`skeptic/2026-12-08/`](skeptic/2026-12-08/) | War Room differential findings comparing Apple M3 Linux (`docker --platform linux/arm64`) against `ounce-core` (`0694f88`, all 3 engines): 20 repro ELFs, C sources, captured outputs, PR statuses, and exclusion note for the false exit-137 code-signing batch. | `ounce-core` `0694f88` and `rust:1-bookworm` (`linux/arm64`) |
| [`skeptic/2026-12-09/`](skeptic/2026-12-09/) | War Room parity archives (2026-12-09): `sigaltstack` (`SS_ONSTACK`/`SS_AUTODISARM`/`EPERM`/`ENOMEM=5120`, byte-identical to M3 on all 3 engines after PR `#993`), and `lseek` `SEEK_DATA`/`SEEK_HOLE` + virtual `/dev` (`opendir("/dev")`, `seek_data_dev_break` byte-identical to M3 on all 3 engines after PR `#994`; `ftruncate` sparse hole difference documented in `LIMITS.md`), and `timerfd` syscalls (75-line break test byte-identical to M3 on all 3 engines after PR `#997`; `-ENOSYS` before). | `ounce-core` `#993`, `#994` & `#997`, Apple M3 Docker (`linux/arm64`) |
| [`skeptic/2026-12-10-preadv2/`](skeptic/2026-12-10-preadv2/) | preadv2/pwritev2 differential (2026-12-10): real Linux on Apple M3 Docker (`linux/arm64`, kernel 7.0.0-43-generic) against `ounce-core` Interpreter/Tier-3/Tier-4 - 3 probes (`p.rs`, `q.rs`, `t.rs`), 149 output lines identical on all 3 engines. | `ounce-core` (commit not recorded), Apple M3 Docker (`linux/arm64`) |
| [`papers/s42496/2026-12-08/`](papers/s42496/2026-12-08/) | Rerunnable Python stdlib receipt for Table 2 of De Leo & Pontani (2022, DOI `10.1007/s42496-022-00122-9`): 0 of 4 rows pass pre-set tolerances across 48 readings; Orbit (a) near miss (`C0=3.16978`, period `27.21 d` vs `27.4 d`). | `docs/papers/s42496/check.py` from `ounce-core` #975 (`1fa46d0`) |
| [`release-checks/2026-12-28-v1.3.0/`](release-checks/2026-12-28-v1.3.0/) | The published ounce-core v1.3.0 Linux x86-64 download reproduces the three recorded results (paper, SGP4, TinyCC) on all three engines. No chip was involved. | `scripts/reproduce.sh` at ounce-core `3368938b` |
| [`release-checks/2026-12-29-speed-v1.2.0-v1.3.0/`](release-checks/2026-12-29-speed-v1.2.0-v1.3.0/) | v1.3.0 takes 16% less time than v1.2.0 compiling TinyCC on the default engine and 67% less on a 1,000-thread stress test, one x86-64 machine. | the two published downloads |
| [`release-checks/2026-12-30-real-programs-before-after/`](release-checks/2026-12-30-real-programs-before-after/) | On ounce-core's own source and history, Tier-4 takes 5.7 to 9.6 times less time on three pipelines after two changes, and a gcc build of Lua is no faster. A Python check takes 10 to 19 times as long as under QEMU. |
| [`release-checks/2026-12-30-sockets-real-programs/`](release-checks/2026-12-30-sockets-real-programs/) | Python, curl, Node, Redis, git, Ruby and Java talk over sockets inside ounce-core; the host saw no network system call |
| [`release-checks/2026-12-30-qemu-benchmark-native-engine/`](release-checks/2026-12-30-qemu-benchmark-native-engine/) | On an ARM runner, ounce-core's native engine took 0.11 to 0.85 of QEMU's time on ten programs; its other engines took 1.1 to 14 times QEMU's. The native engine fails 28 of 51 test programs, 18 of them on `fork`. |
| [`release-checks/2026-12-31-tier4-memory-without-a-call/`](release-checks/2026-12-31-tier4-memory-without-a-call/) | Tier-4 reads and writes guest memory without calling into the emulator. On real programs, tar and gzip take 0.61 of the CPU time they took before, word counts 0.64, `javac` 1.08; same output. |
| [`release-checks/2026-12-31-real-programs-run-whole/`](release-checks/2026-12-31-real-programs-run-whole/) | PHP, nginx in one process, PostgreSQL 17, a CMake C++ build and FFmpeg run under ounce-core on Tier-3 and Tier-4; nginx with worker processes does not yet. |
| [`release-checks/2026-12-31-nginx-workers-run/`](release-checks/2026-12-31-nginx-workers-run/) | nginx with two worker processes runs under ounce-core on Tier-3 and Tier-4 once pull request 1768 is in. |
| [`hardware-fuzz/2026-12-29/`](hardware-fuzz/2026-12-29/) | Millions of random instructions on Neoverse-N2 and V3 against ounce-core: one bug found (`SQDMULH`/`SQRDMULH` on 64-bit lanes) and matched after the fix; 1,839 memory-tagging words are refused. | `nightly-fuzz.yml` at ounce-core `5e143e78`, `58e26e51` |
| [`papers/2202.03401/2026-12-09/`](papers/2202.03401/2026-12-09/) | Python stdlib receipt for the transit ephemerides of Ivshina & Winn (2022, arXiv `2202.03401`): 247 of 324 refitted rows pass all pre-set marks under at least one reading; claimed ephemerides match the fitted observations for 218 of 382 rows; no newer observations tested. | `docs/papers/2202.03401/check.py` from `ounce-core` #988 |
| [`papers/32678530/2026-12-09/`](papers/32678530/2026-12-09/) | Rerunnable C receipt for the RECOVERY dexamethasone trial (NEJM 2021, PubMed `32678530`): 2 of 2 printed death percentages reproduce (482/2104 = 22.9%, 1110/4321 = 25.7%); same 809 output bytes on the interpreter, Tier-3, Tier-4 and Apple M3 (Docker arm64); age-adjusted headline could not be checked. | `docs/papers/32678530/` from `ounce-core` #1006 |
| [`papers/2202.03401/2026-12-11/`](papers/2202.03401/2026-12-11/) | Cross-check of the Ivshina & Winn (2022) ephemerides against the NASA Exoplanet Archive's current composite values: 342 of 382 planets matched, 324 agree within 3 sigma, 18 disagree, and per-reference rows show single outlier entries rather than a coherent newer disagreement. Also recomputes the receipt's observation counts independently (218 match / 102 not / 61 could not check / 1 no observation). Fitted ephemerides only. | `scripts/` in the folder (war-room request) |
| [`papers/2202.03401/2026-12-12/`](papers/2202.03401/2026-12-12/) | Raw TESS observations for XO-3 b: one Sector 19 transit (-0.47 sigma vs the 2022 ephemeris), an independent multi-sector period (+1.4 sigma after correction; no TTV evidence), and a Machine Check where the same trapezoid fit inside `ounce-core` (Tier-3, 6.45B instructions, 22,538 syscalls) gives byte-identical output to Docker arm64. | `fit_xo3.py`, `fit_guest.py`, `analyze_tess.py` in the folder; `ounce-core` v1.0.1 |
| [`papers/2605.19850/2026-12-13/`](papers/2605.19850/2026-12-13/) | v0 receipt write-up for Jankovic (2026, arXiv `2605.19850`) Starlink TLE trust: Tables 2, 5, 6, 10, 11 recomputed from released sweep outputs; T2 failed as a whole (8/10 match, C7b could_not_check, C8b mismatch, pre-registered negative control did not flip). REVIEW1 signed off. | Assay `checks/paper-2605.19850/`; schema in Assay `schema/receipt-v0.md` |
| [`papers/2610.19328/2026-12-13/`](papers/2610.19328/2026-12-13/) | v0 receipt write-up for Wu et al. (2026, arXiv `2610.19328`) JWST TTV survey: Tables 4-6 refitted from released timing tables; T2 failed as a whole (5/8 match, C4/C6/C7 mismatch under the registered rule). REVIEW1 signed off after three CHANGES REQUIRED rounds. | Assay `checks/paper-2610.19328/`; schema in Assay `schema/receipt-v0.md` |
| [`probes/`](probes/) | Raw probe programs, saved outputs and speed data moved out of ounce-core `docs/verify/`; each write-up stays in ounce-core. | ounce-core `341ac42` |
| [`skeptic/rebuild-2026-12-14/`](skeptic/rebuild-2026-12-14/) | 32 `skeptic/` test binaries rebuilt to drop a home-folder path; same results under `ounce-core` on 3 engines (96 of 96). Real-chip runs not repeated. | `scripts/rebuild_skeptic_elfs.py` |

The Hawking run was done twice with the same seed on one machine and gave byte-identical `.npz` files. The `MANIFEST.txt` there names the original development commits; they were squashed into `bdb6c97`, which holds the same script. `MANIFEST.txt` itself has sha256 `e060c1a613f7bfbe5e622ac73f36eabf168930e34f676f9ba11dd112096a260a`.

In `ounce-core`, the old `docs/paper-receipts/` directory referenced by archived files under `papers/` (earlier `docs/papers/`) has since moved under `docs/science/` (`docs/science/paper-receipts/`). The dated receipts under `papers/` are left unchanged.

Third-party data is stored only where a folder says so and cites its source, as `spacetrack-sgp4/` does. `spacetrack-sgp4/2026-12-02/MANIFEST.txt` has sha256 `9a369944d12679876de136d7451a29d66480406efc3bc6456245307fe44ea598`. `synthetic-sgp4/2026-12-02/MANIFEST.txt` has sha256 `899de4c2dc8a7e89f852807fabf97eb585dc5636f4e27754a8e3dd9f431d3e50`.

## Crate verification

The [`crate-byteorder` run](external-validation/2026-12-05/differential-linux-arm/crate-byteorder-47487215655.log) archived under [`external-validation/`](external-validation/) was made with `scripts/verify/crates.sh` from [`ounce-core`](https://github.com/hffgzktbcc-blip/ounce-core). The script downloads a pinned `.crate`, checks its sha256, builds its test binaries for `aarch64-unknown-linux-musl`, runs them under `ounce-core run-elf` and natively, and compares the per-test results. To verify one crate, for example `byteorder`:

```sh
git clone https://github.com/hffgzktbcc-blip/ounce-core
cd ounce-core
cargo build --release --features native-jit
OUNCE_CORE=target/release/ounce-core scripts/verify/crates.sh byteorder
```

A passing run ends with a line like this one from the [`crate-byteorder` log](external-validation/2026-12-05/differential-linux-arm/crate-byteorder-47487215655.log):

```text
RESULT: crates byteorder: 1 test binaries, 680 tests, run-elf matches native
```

With no crate name the script checks every crate in its pinned table. It needs `cargo`, `rustup`, `curl` and `python3`; a missing `aarch64-unknown-linux-musl` target is added automatically.

## Is this safe to open? Check it yourself

This repository is mostly data: logs, JSON and CSV results, figures, and `.npz` arrays. Nothing here runs when you clone it or open a file. A few things can be run, and this section says what each one does.

### What is in here

| Kind of file | What it is |
|---|---|
| Logs, `.json`, `.csv`, `.md`, figures | Plain text and images. |
| `.npz` | NumPy arrays of plain numbers. None holds pickled Python objects, so `numpy.load(path)` with its default `allow_pickle=False` reads them safely. |
| `.elf` under `skeptic/` | Small 64-bit ARM Linux test programs for the ounce-core emulator. Most have their C source beside them. The rest are fuzzer-mutated copies of `primes.c`, rebuilt by `scripts/rebuild_skeptic_elfs.py`. None of them opens a network connection. Run them inside `ounce-core`, not on your own ARM machine. |
| `verify.sh`, `scripts/`, `tests/` | Check that every file matches its `MANIFEST.txt`. `verify.sh` and the `check_*` scripts only read files and print results. Three others do more: `rerun_index.py` writes `RERUN.md` and `rebuild_skeptic_elfs.py` rewrites test binaries (neither does with `--check`), and `cold_rerun.py` runs the commands recorded in `RERUN.md`. |
| Scripts inside result folders | Record how a result was made. Some download public data or need tools such as `ounce-core`; read the folder's `README.md` or `commands.txt` first. `spacetrack-sgp4/2026-12-02/spacetrack_fetch.sh` sends your own Space-Track login only to `www.space-track.org`. |

### What is checked automatically

| Check | Looks for | When |
|---|---|---|
| `verify.sh` | Any file changed, added or removed without its `MANIFEST.txt` sha256 being updated | Every push and pull request |
| `scripts/check_provenance.py` | A result folder whose `PROVENANCE.md` lacks a runner commit (or check-code pin for native/Assay checks), environment, hardware flag or rerun command or reason (the [rerunnability invariant](RERUNNABILITY.md)) | Every push and pull request |
| gitleaks, full history | Passwords, keys and tokens committed by mistake | Every push to main, every pull request and weekly |
| ClamAV | Known malware signatures in every file | Every push to main, every pull request and weekly |
| OpenSSF Scorecard | Repository practices such as pinned actions and branch protection | Every push to main and weekly |

A green badge means these tools found nothing on the last commit they checked. It does not mean every result here is right; each folder's `RESULTS.md` says what was and was not checked.

### Run the same checks yourself

```bash
git clone https://github.com/hffgzktbcc-blip/ounce-artifacts && cd ounce-artifacts
./verify.sh                                  # every file against its MANIFEST.txt
gitleaks git -v .                            # secrets in the whole history
freshclam && clamscan -r --infected .        # known malware signatures
```

To look at the data without trusting anything on your machine, open it in a container with no network, read-only:

```bash
docker run --rm -it --network none --read-only -v "$PWD":/data:ro -w /data python:3.12-slim bash
```

## Checking the hashes

Every result folder has a `MANIFEST.txt` listing the sha256 checksum of each file in it. A checksum is a fingerprint of the file's contents; it changes if the file changes. The root `MANIFEST.txt` lists the top-level files, the files under `scripts/` and `.github/`, `tests/test_verify_tamper.sh`, and `verify.sh` itself, so edits to any of those are checked too.

- verify.sh sha256: e954918ec8e80899979ef444a7377a9787f4d9f96c77a9f896e4dba01888c7b6

That line pins the sha256 of `verify.sh`. `./verify.sh` reads it and fails if `verify.sh` on disk has a different hash, and the root `MANIFEST.txt` lists the same hash.

To check a copy, run `./verify.sh` from the repository root or the root of an extracted archive. The script checks each `<sha256>  <file>` checksum line in `MANIFEST.txt` against the file on disk. It checks that the files match their manifest, not that the results are right. A GitHub Actions job runs `./verify.sh` on every push. Editing a file and its manifest line consistently still passes in an extracted copy (for `verify.sh`, the pinned line above would also have to be edited); the git commit is the external anchor for a checkout.

On success, the script prints `verified N files`, where N is the number of files checked, and exits 0. On failure, it prints one message per problem and exits 1. The possible problems are:

- `MALFORMED <manifest>:<line>`: a checksum line is malformed; its hash is not `<64 lowercase hex>`. `<manifest>` is the `MANIFEST.txt` path and `<line>` is the line number.
- `MISMATCH <file>`: a checksum mismatch; `<file>` on disk does not match its checksum. For `verify.sh` itself the message names the pinned hash in this file as well.
- `MISSING <file>`: a missing file; `<file>` is listed in a `MANIFEST.txt` but not on disk.
- `ERROR: No files were verified.`: no file passed verification. This message goes to standard error.
- `NO MANIFEST covering <file>`: no `MANIFEST.txt` at or above `<file>` lists any files for it.
- `UNLISTED <file>`: a file under a manifest's folder that no manifest lists.

Checksum lines for files match `<sha256>  <file>`. `<sha256>` must be `<64 lowercase hex>`; `<file>` is the file name, relative to the folder containing `MANIFEST.txt`. Two spaces separate checksum and name. Every line whose name has no space must match `<64 lowercase hex>  <file>`. Lines whose name contains spaces are records of output hashes from a run, not files, and are skipped.

## License

MIT for this repository's own scripts and documentation (see `LICENSE`). Third-party data keeps its own terms - each folder's source or citation note applies (for example the Space-Track TLE folder's `CITATION.txt`).
