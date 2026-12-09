# ounce-artifacts Site Map

Navigation map for every evidence folder in [`hffgzktbcc-blip/ounce-artifacts`](https://github.com/hffgzktbcc-blip/ounce-artifacts), paired with [`hffgzktbcc-blip/ounce-core`](https://github.com/hffgzktbcc-blip/ounce-core).

Every dated folder contains a `MANIFEST.txt` with SHA-256 checksums; run `./verify.sh` from the repository root to verify all tracked files against their manifests.

## Classification Legend

- **Emulated + Hardware** — AArch64 ELF binaries executed inside `ounce-core` and compared against real ARM64 silicon (Apple M2 Pro / Apple M3 / `ubuntu-24.04-arm`).
- **Decoder Oracle** — Differential check of `ounce-core`'s A64 instruction decoder against an independent Rust decoder (`exarmo-aarch64`).
- **Paper Check** — Rerunnable Python standard-library reproducibility receipts against published papers and public data (run natively, not inside `ounce-core` unless noted).
- **Standalone Physics** — Classical numerical simulation run natively outside `ounce-core` (does not test the emulator).
- **Synthetic / Superseded** — Generated test inputs or older runs replaced by real-data archives.

---

## 1. Silicon, ISA & Decoder Verification

| Folder | Date | Category | Summary & Honest Verdict | Key Files | `ounce-core` Link |
|---|---|---|---|---|---|
| [`insn-fuzz/2026-12-02/`](insn-fuzz/2026-12-02/) | 2026-12-02 | Emulated + Hardware | 1M-word instruction fuzz (`fuzz_host`, 402,501 executed words) on Linux ARM64, Apple M2 Pro, and Apple M3: 0 mismatches (14/15 integer classes clean; `dp_2source` red on host-keyed `PACGA`). Berkeley TestFloat 3e level-1 (149 cases, 2,599,152 vectors): 0 Tier-3/Tier-4 mismatches. | [`LINUX_ARM_RUNNER.md`](insn-fuzz/2026-12-02/LINUX_ARM_RUNNER.md), [`TESTFLOAT_VS_HARDWARE.md`](insn-fuzz/2026-12-02/TESTFLOAT_VS_HARDWARE.md), [`MANIFEST.txt`](insn-fuzz/2026-12-02/MANIFEST.txt) | PR [`#781`](https://github.com/hffgzktbcc-blip/ounce-core/pull/781) (`7a70d74`) |
| [`ubuntu-arm-fuzz/2026-12-04/`](ubuntu-arm-fuzz/2026-12-04/) | 2026-12-04 | Emulated + Hardware | `ubuntu-24.04-arm` `nightly-fuzz.yml` logs: Berkeley TestFloat 3e (`testfloat_ops=all`, run `47418842476`) and 1M-word random instruction fuzz (run `47418850386`), both `success`. | [`README.md`](ubuntu-arm-fuzz/2026-12-04/README.md), [`MANIFEST.txt`](ubuntu-arm-fuzz/2026-12-04/MANIFEST.txt) | [`013f94e3`](https://github.com/hffgzktbcc-blip/ounce-core/commit/013f94e3) |
| [`decode-oracle/2026-12-06/`](decode-oracle/2026-12-06/) | 2026-12-06 | Decoder Oracle | 1M random A64 words (seed `20261206`) + 19 ELFs vs `exarmo-aarch64 0.4.0`: `BOTH_OK` 286,943, `BOTH_UNDEF` 596,084, `ORACLE_OK_OUNCE_UNDEF` 102,120, `OUNCE_OK_ORACLE_UNDEF` 0; Tier B 206,571 `PASS`, 5,150 `INTENTIONAL_HINT_NOP`, 75,222 `UNCHECKED`. | [`RESULTS.md`](decode-oracle/2026-12-06/RESULTS.md), [`MANIFEST.txt`](decode-oracle/2026-12-06/MANIFEST.txt) | [`a04a8e50`](https://github.com/hffgzktbcc-blip/ounce-core/commit/a04a8e50) |

---

## 2. War-Room Apple M3 Linux Parity Findings

| Folder | Date | Category | Summary & Honest Verdict | Key Files | `ounce-core` Link |
|---|---|---|---|---|---|
| [`skeptic/2026-12-08/`](skeptic/2026-12-08/) | 2026-12-08 | Emulated + Hardware | Differential War Room archive comparing Apple M3 Linux (`docker --platform linux/arm64`) vs `ounce-core` across Interpreter, Tier-3, and Tier-4: 20 repro ELFs, C sources, captured outputs, PR statuses (`#963`–`#987` fixed; `openat_efault_break` in PR `#989`, `timerfd_create` and `270` open; `153` known loader diff; false exit-137 batch excluded). | [`README.md`](skeptic/2026-12-08/README.md), [`MANIFEST.txt`](skeptic/2026-12-08/MANIFEST.txt) | PRs [`#963`](https://github.com/hffgzktbcc-blip/ounce-core/pull/963)–[`#987`](https://github.com/hffgzktbcc-blip/ounce-core/pull/987) |
| [`skeptic/2026-12-09/`](skeptic/2026-12-09/) | 2026-12-09 | Emulated + Hardware | Differential War Room archives on Apple M3 Linux (`docker --platform linux/arm64`) vs `ounce-core` across Interpreter, Tier-3, and Tier-4: `sigaltstack` parity (`#993`, 6 runs byte-identical after fix) and `lseek` `SEEK_DATA`/`SEEK_HOLE` + `/dev` (`#994`, break-test byte-identical, repro notes non-sparse `ftruncate`) and `rt_sigaction(SIG_IGN)` dropping pending blocked signals (`#995`, break-test byte-identical to M3 after fix), and `timerfd` syscalls (`#997`, 75-line break test byte-identical to M3 on all 3 engines after the change, `-ENOSYS` before). | [`README.md`](skeptic/2026-12-09/README.md), [`MANIFEST.txt`](skeptic/2026-12-09/MANIFEST.txt), [`lseek_seek_data_dev/MANIFEST.txt`](skeptic/2026-12-09/lseek_seek_data_dev/MANIFEST.txt), [`sig_ign_pending/MANIFEST.txt`](skeptic/2026-12-09/sig_ign_pending/MANIFEST.txt), [`timerfd/MANIFEST.txt`](skeptic/2026-12-09/timerfd/MANIFEST.txt) | PR [`#993`](https://github.com/hffgzktbcc-blip/ounce-core/pull/993), PR [`#994`](https://github.com/hffgzktbcc-blip/ounce-core/pull/994), PR [`#995`](https://github.com/hffgzktbcc-blip/ounce-core/pull/995), PR [`#997`](https://github.com/hffgzktbcc-blip/ounce-core/pull/997) |

---

## 3. Third-Party C, Rust & Real-World Workloads

| Folder | Date | Category | Summary & Honest Verdict | Key Files | `ounce-core` Link |
|---|---|---|---|---|---|
| [`bigtech-m3/2026-11-29/`](bigtech-m3/2026-11-29/) | 2026-11-29 | Emulated + Hardware | Apple M3 differential logs for `libwebp` (`-O2`/`-O3`) and `secp256k1` (`-O2`) comparing native M3 against `ounce-core` Interpreter and Tier-4 (compiled binaries excluded). | [`MANIFEST.txt`](bigtech-m3/2026-11-29/MANIFEST.txt) | — |
| [`external-validation/2026-12-04/`](external-validation/2026-12-04/) | 2026-12-04 | Emulated + Hardware | `ARM-software/optimized-routines`, `qemu/qemu` `tests/tcg/aarch64`, and 5 unmodified `crates.io` crates via `ounce-core run-elf` on `aarch64-macos` (Interpreter/Tier-3/Tier-4); includes real gaps surfaced (`pcalign-a64`, `sysregs`). | [`RESULTS.md`](external-validation/2026-12-04/RESULTS.md), [`MANIFEST.txt`](external-validation/2026-12-04/MANIFEST.txt) | [`a5dad958`](https://github.com/hffgzktbcc-blip/ounce-core/commit/a5dad958) (`v0.13.1`) |
| [`external-validation/2026-12-05/`](external-validation/2026-12-05/) | 2026-12-05 | Emulated + Hardware | `ubuntu-24.04-arm` `differential.yml` runs across Interpreter, Tier-3, and Tier-4 (`--features native-jit`): `ARM-software/optimized-routines` (`47487206207`), `xxHash` `sanity_test` (49,948 tests, 5.2B+ insns, `47487209838`), `testfloat` (`47487212877`), and `byteorder` (680 tests, 0 diffs, `47487215655`). | [`RESULTS.md`](external-validation/2026-12-05/RESULTS.md), [`MANIFEST.txt`](external-validation/2026-12-05/MANIFEST.txt) | [`bee80e4f`](https://github.com/hffgzktbcc-blip/ounce-core/commit/bee80e4f) (`v0.13.1`) |
| [`spacetrack-sgp4/2026-12-02/`](spacetrack-sgp4/2026-12-02/) | 2026-12-02 | Emulated + Hardware | 407 real Space-Track TLEs (6 satellites, 15,059 positions) via `dnwrnr/sgp4` (`-O2`/`-O3`, 3 engines): byte-identical to native `ubuntu-24.04-arm` (`46833157538`); vs x86-64 musl, 12,773/15,059 rows differ (median 7 ulp). | [`RESULTS.md`](spacetrack-sgp4/2026-12-02/RESULTS.md), [`CITATION.txt`](spacetrack-sgp4/2026-12-02/CITATION.txt), [`MANIFEST.txt`](spacetrack-sgp4/2026-12-02/MANIFEST.txt) | [`3cf7df7`](https://github.com/hffgzktbcc-blip/ounce-core/commit/3cf7df7) |
| [`synthetic-sgp4/2026-12-02/`](synthetic-sgp4/2026-12-02/) | 2026-12-02 | Synthetic / Superseded | 20,000 seeded synthetic TLEs (8 shards, seed `20261202`): 8/8 shards byte-identical to native `ubuntu-24.04-arm` across all 3 engines. Synthetic data, not Space-Track. | [`RESULTS.md`](synthetic-sgp4/2026-12-02/RESULTS.md), [`README.md`](synthetic-sgp4/2026-12-02/README.md), [`MANIFEST.txt`](synthetic-sgp4/2026-12-02/MANIFEST.txt) | [`3cf7df7e`](https://github.com/hffgzktbcc-blip/ounce-core/commit/3cf7df7e) |
| [`genomics-tools/2026-12-07/`](genomics-tools/2026-12-07/) | 2026-12-07 | Emulated + Hardware | `samtools`/`htslib` 1.22.1, `bcftools` 1.22, `BWA` 0.7.19, and `seqtk` 1.5 on real SARS-CoV-2 read pairs (`nf-core/test-datasets`): 99/99 engine steps (33 workloads × 3 engines) byte-identical to `ubuntu-24.04-arm` (`47856345829`). | [`CITATION.txt`](genomics-tools/2026-12-07/CITATION.txt), [`MANIFEST.txt`](genomics-tools/2026-12-07/MANIFEST.txt) | PR [`#930`](https://github.com/hffgzktbcc-blip/ounce-core/pull/930) (`47d450b`) |
| [`f1-telemetry/2026-12-07-openf1/`](f1-telemetry/2026-12-07-openf1/) | 2026-12-07 | Emulated + Hardware | Real OpenF1 2024 Bahrain GP telemetry (telemetry not stored): C pipeline on all 3 engines + FastF1 3.6.1 on CPython under Tier-3/Tier-4 identical to `ubuntu-24.04-arm` (`47867113386`). FastF1 requires unmerged Python syscall stack (`#908`–`#921`). | [`CITATION.txt`](f1-telemetry/2026-12-07-openf1/CITATION.txt), [`MANIFEST.txt`](f1-telemetry/2026-12-07-openf1/MANIFEST.txt) | PR [`#932`](https://github.com/hffgzktbcc-blip/ounce-core/pull/932) (`a1f042d`) |
| [`f1-telemetry/2026-12-07/`](f1-telemetry/2026-12-07/) | 2026-12-07 | Synthetic / Superseded | Superseded by `2026-12-07-openf1/`. Synthetic F1 telemetry through C pipeline + FastF1 3.6.1 (`47859888781`); FastF1 requires unmerged `#908`–`#921`. | [`CITATION.txt`](f1-telemetry/2026-12-07/CITATION.txt), [`MANIFEST.txt`](f1-telemetry/2026-12-07/MANIFEST.txt) | PR [`#931`](https://github.com/hffgzktbcc-blip/ounce-core/pull/931) (`45120da`) |

---

## 4. Scientific Paper Reproducibility Receipts

| Folder | Date | Category | Summary & Honest Verdict | Key Files | `ounce-core` Link |
|---|---|---|---|---|---|
| [`papers/s42496/2026-12-08/`](papers/s42496/2026-12-08/) | 2026-12-08 | Paper Check | De Leo & Pontani (2022, DOI `10.1007/s42496-022-00122-9`) Table 2: `0/4` rows pass pre-set tolerances across 48 readings (Orbit `(a)` near miss; `(b)`–`(d)` fail to close). Native Python stdlib. | [`README.md`](papers/s42496/2026-12-08/README.md), [`CLAIMS.md`](papers/s42496/2026-12-08/CLAIMS.md), [`RECEIPT.md`](papers/s42496/2026-12-08/RECEIPT.md), [`MANIFEST.txt`](papers/s42496/2026-12-08/MANIFEST.txt) | PR [`#975`](https://github.com/hffgzktbcc-blip/ounce-core/pull/975) (`1fa46d0`) |
| [`papers/2202.03401/2026-12-09/`](papers/2202.03401/2026-12-09/) | 2026-12-09 | Paper Check | Ivshina & Winn (2022, arXiv `2202.03401`) transit ephemerides: `247/324` refitted rows pass all 7 marks; `218/382` claimed `P`/`T0` match fitted observations (`102` fail, `61` unchecked, `1` no obs); `9/10` period changes reproduce (WASP-12 error bar fails). Native Python stdlib. | [`README.md`](papers/2202.03401/2026-12-09/README.md), [`CLAIMS.md`](papers/2202.03401/2026-12-09/CLAIMS.md), [`RECEIPT.md`](papers/2202.03401/2026-12-09/RECEIPT.md), [`MANIFEST.txt`](papers/2202.03401/2026-12-09/MANIFEST.txt) | PR [`#988`](https://github.com/hffgzktbcc-blip/ounce-core/pull/988) (`78bdb5b`) |

---

## 5. Standalone Numerical Physics (Not Emulated)

| Folder | Date | Category | Summary & Honest Verdict | Key Files | `ounce-core` Link |
|---|---|---|---|---|---|
| [`analogue-hawking/2026-12-02/`](analogue-hawking/2026-12-02/) | 2026-12-02 | Standalone Physics | Truncated-Wigner 1D BEC analogue Hawking simulation (`hawking_tw.py`, 2,000 trajectories, seed `2026`, `t=150` + two no-horizon controls) run on x86-64 Python (`numpy`/`scipy`); all 4 self-tests pass, byte-identical `.npz` on repeat run. **Does not use `ounce-core`.** | [`selftest.log`](analogue-hawking/2026-12-02/selftest.log), [`summary.json`](analogue-hawking/2026-12-02/summary.json), [`hawking_tw.png`](analogue-hawking/2026-12-02/hawking_tw.png), [`MANIFEST.txt`](analogue-hawking/2026-12-02/MANIFEST.txt) | [`bdb6c97`](https://github.com/hffgzktbcc-blip/ounce-core/commit/bdb6c9760388798ca6eb61f12721da75e09dd08b) |
| [`analogue-hawking/2026-12-09-ounce-core/`](analogue-hawking/2026-12-09-ounce-core/) | 2026-12-09 | Emulated + Hardware | Small config (N=512, 8 trajectories, t=4): `hawking_tw.py` driver run under `ounce-core` (interpreter/tier3/tier4, one shared decoder) printed the same output as native Python in the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (docker linux/arm64); `cmp` exit 0 on all three. | [`README.md`](analogue-hawking/2026-12-09-ounce-core/README.md), [`m3.txt`](analogue-hawking/2026-12-09-ounce-core/m3.txt), [`commands.txt`](analogue-hawking/2026-12-09-ounce-core/commands.txt), [`versions.txt`](analogue-hawking/2026-12-09-ounce-core/versions.txt), [`MANIFEST.txt`](analogue-hawking/2026-12-09-ounce-core/MANIFEST.txt) | [`284bf79`](https://github.com/hffgzktbcc-blip/ounce-core/commit/284bf79a707c4ff8516a6445e2c75430ab175044) |
