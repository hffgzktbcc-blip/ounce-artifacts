# ounce-artifacts

Hardware-verified evidence, logs, data, and figures from [ounce-core](https://github.com/hffgzktbcc-blip/ounce-core) ([website](https://hffgzktbcc-blip.github.io/ounce-core/)), kept here so the main repository stays small.

Archived domains include:
- **Quantum & scientific physics:** truncated-Wigner analogue Hawking radiation (`analogue-hawking/`)
- **Orbital mechanics:** real Space-Track and seeded synthetic SGP4 propagation (`spacetrack-sgp4/`, `synthetic-sgp4/`)
- **Big Tech & production C/Rust:** Apple M3 `libwebp` and `secp256k1`, `ARM-software/optimized-routines`, `Cyan4973/xxHash` (`5.2B+` instructions), QEMU TCG, and `crates.io` crates (`bigtech-m3/`, `external-validation/`)
- **Silicon-level instruction & IEEE-754 fuzzing:** 1M-word random instruction fuzzing and Berkeley TestFloat 3e against Apple M2 Pro / M3 and `ubuntu-24.04-arm` hardware (`insn-fuzz/`, `ubuntu-arm-fuzz/`)

Each folder has a `MANIFEST.txt` with the sha256 of every file, the commands that made it and the library versions. Nothing here is a release; check the checksums before relying on a file.

| Folder | What it is | Made by |
|---|---|---|
| [`analogue-hawking/2026-12-02/`](analogue-hawking/2026-12-02/) | Raw data, figure and self-test log of a truncated-Wigner analogue Hawking radiation run (2000 trajectories, seed 2026, t=150) and two no-horizon controls. About 76 MB. | `tools/analogue-hawking/hawking_tw.py` at ounce-core commit [`bdb6c97`](https://github.com/hffgzktbcc-blip/ounce-core/commit/bdb6c9760388798ca6eb61f12721da75e09dd08b) |
| [`spacetrack-sgp4/2026-12-02/`](spacetrack-sgp4/2026-12-02/) | 407 real Space-Track TLEs (6 satellites, 18 Nov to 1 Dec 2026) with the SGP4 results: ounce-core engines on real inputs, the guest against an x86-64 build and against the Vallado `sgp4` package, and SGP4 consistency with later element sets. Read `RESULTS.md` first. About 6 MB. | ounce-core `run-elf` on dnwrnr/sgp4; `residuals.py`, `cross_vallado.py` in the folder. **Data: USSPACECOM via Space-Track.org; see `CITATION.txt`.** |
| [`synthetic-sgp4/2026-12-02/`](synthetic-sgp4/2026-12-02/) | 20,000 seeded synthetic TLEs (8 shards of 2,500) covering the SGP4 domain, including deliberately invalid ones; generator and manifest. Synthetic, not Space-Track data. About 3 MB. | `gen_tles.py` in the folder (seed 20261202) |
| [`insn-fuzz/2026-12-02/`](insn-fuzz/2026-12-02/) | Result of the ounce-core instruction fuzzer (1M words, seed 20261202) against a Linux AArch64 runner, an Apple M2 Pro runner and an Apple M3, plus the owner's M3 MacBook: 0 mismatches in 402,501 executed words per host. Summaries only. `LINUX_ARM_RUNNER.md`: the 15 integer-class probes and the edge corpus on the Linux runner (14 classes and the corpus 0 mismatches; `dp_2source` red on the host-keyed `PACGA`). `TESTFLOAT_VS_HARDWARE.md` and two logs: Berkeley TestFloat 3e level-1 vectors (149 cases, 2,599,152 vectors per runner) run on the host CPU of the Linux runner and an Apple M1 VM, with 0 Tier-3/Tier-4 mismatches. | the `Nightly instruction fuzz` workflow, `runner`, `word_mask`, `word_value`, `corpus` inputs |
| [`bigtech-m3/2026-11-29/`](bigtech-m3/2026-11-29/) | Apple M3 differential logs and reports for `libwebp` (`-O2`/`-O3`) and `secp256k1` (`-O2`), archived without compiled binaries. | `ounce-core run-elf` on Apple M3 |
| [`external-validation/2026-12-04/`](external-validation/2026-12-04/) | Third-party upstream conformance runs (`ARM-software/optimized-routines`, `qemu/qemu` `tests/tcg/aarch64`, and 5 unmodified `crates.io` crates via `ounce-core run-elf`) across Interpreter, Tier-3, and Tier-4, including real gaps surfaced. Read `RESULTS.md` first. | `ounce-core` `a5dad958` (`v0.13.1`) |
| [`ubuntu-arm-fuzz/2026-12-04/`](ubuntu-arm-fuzz/2026-12-04/) | Hardware-verified `ubuntu-24.04-arm` `nightly-fuzz.yml` logs: Berkeley TestFloat 3e (`testfloat_ops=all`, run `47418842476`) and 1M-word random instruction fuzz (`47418850386`), both `success`. | `ounce-core` `013f94e3` (`nightly-fuzz.yml`) |
| [`external-validation/2026-12-05/`](external-validation/2026-12-05/) | `ubuntu-24.04-arm` differential verification runs (`interpreter`/`tier3`/`tier4`, `--features native-jit`): `ARM-software/optimized-routines` (`47487206207`), `Cyan4973/xxHash` `sanity_test` (49,948 tests, `5,201,244,922` instructions, `47487209838`), `testfloat` `-all1`/`-all2` (`47487212877`), and `byteorder` (680 tests, 0 diffs, `47487215655`). Read `RESULTS.md` first. | `ounce-core` `bee80e4f` (`v0.13.1`, `differential.yml`) |
| [`decode-oracle/2026-12-06/`](decode-oracle/2026-12-06/) | Differential check of the ounce-core A64 decoder against the independent `exarmo-aarch64 0.4.0` oracle: 1M random words (seed 20261206) and 19 ELFs. `BOTH_OK` 286,943, `BOTH_UNDEF` 596,084, `ORACLE_OK_OUNCE_UNDEF` 102,120, `OUNCE_OK_ORACLE_UNDEF` 0, 0 Tier B mismatches; Tier B leaves 75,222 words unchecked. Read `RESULTS.md` first. | `tools/decode-oracle` at ounce-core `a04a8e50` (`v1.1/decode-oracle`) |

The Hawking run was done twice with the same seed on one machine and gave byte-identical `.npz` files. The `MANIFEST.txt` there names the original development commits; they were squashed into `bdb6c97`, which holds the same script. `MANIFEST.txt` itself has sha256 `f087d9b18a308a9f4167a47de396e97768041b13addc311f3a061d9873a8b1b9`.

Third-party data is stored only where a folder says so and cites its source, as `spacetrack-sgp4/` does. `spacetrack-sgp4/2026-12-02/MANIFEST.txt` has sha256 `a0a96311de39c9253783e087c3764113fbb3c6768bdccd05367f4b811007b4b3`. `synthetic-sgp4/2026-12-02/MANIFEST.txt` has sha256 `ce194023a95f760db8ecc4ce38819c8038b0cd209dbf9d4e53b9e1a28778944a`.

## Checking the hashes

Every result folder has a `MANIFEST.txt` with the sha256 of each file in it. `./verify.sh` (run from the repository root) checks each `<sha256>  <file>` line against the file on disk and exits 1 on a mismatch or a missing file; a GitHub Actions job runs it on every push. Lines whose name contains spaces are records of output hashes from a run, not files, and are skipped. It checks that the files match their manifest, not that the results are right.
