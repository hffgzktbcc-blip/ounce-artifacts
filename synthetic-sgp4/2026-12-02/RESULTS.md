# Results: ounce-core SGP4 suite on 20,000 synthetic element sets

Run 2 Dec 2026 with the ounce-core `Differential verification` workflow (`differential.yml`, `target=sgp4`) at ounce-core commit `3cf7df7ee38cc4f28519ad2cbe6722b0f653830a`. Inputs: the 8 shards in this directory, fetched from this repository pinned to commit `867c2d3015e6017169d9f9fc9a917b73515b429a` with the sha256 of each shard checked before use. SGP4 source: dnwrnr/sgp4 at `b915de601a4af0a9c1c61c54efaafb168ba3defb`.

## What was compared

For each shard, two guest ELFs (the same driver built twice: musl, static, aarch64, `-O2` and `-O3`) were run
1. natively on a GitHub-hosted `ubuntu-24.04-arm` runner (a GitHub-hosted AArch64 Linux runner; Azure-hosted, so probably a virtual machine), and
2. under ounce-core on three engines (Interpreter, Tier-3, Tier-4 JIT).

Pass criterion, fixed before the runs: all 6 emulated outputs (2 builds x 3 engines) are byte-identical to each other and to the native output of the same ELF. Each driver prints, per element set and per time 0, 120, ..., 4320 min, six IEEE-754 doubles (position km, velocity km/s) as hex, or the exception text.

## Result

All 8 shards passed on the ARM runner: 8 of 8 runs concluded `success`; every shard shows six `native-elf-identical=yes`, both native runs exit 0, and all emulated runs exit 0.

| shard | output lines | output sha256 | run |
|---|---|---|---|
| 0 | 88901 | `4b9ad6a127e3afef1203f33ff2435d6a8a5a454aee29964e66632556c07c84a6` | 46839501277 |
| 1 | 88901 | `3abc616b4d0c77da6cd0b7bf4ce6fbdb7e48e2bd53faade439b1989d1d47d086` | 46839505987 |
| 2 | 88793 | `f821d4470a25fe68372a7c801a227e15af860fe93c906c2118dc1b2e6cddcce0` | 46839510349 |
| 3 | 88901 | `97f0a02c6a1d32c0a2f7704fadf4e0dd83531fafb7e5d06cbce2914fde44cdc1` | 46839514793 |
| 4 | 88973 | `5383f4be68f7e0c7ea53fef56ee708d9b0ec892d54b39c8f8544ac3c8ad3e9aa` | 46839519028 |
| 5 | 88865 | `18a7ec9ec4653012c241e7491b594769ed5eeaa48964c5ca3272a1682b93d4a3` | 46839523177 |
| 6 | 88901 | `73359cf4c853361c42c788439a5dfe13e0798f2d2660a0fe2f3d31ea4aed2b1a` | 46839527254 |
| 7 | 88973 | `a66e0ca0ca8f521d0c6f1f7ab4a7bb90e361282d1cdefef164a1ce2d96458679` | 46839531189 |

(Run ids are in the ounce-core repository, Actions tab. The sha256 is of the whole output file, as printed by the suite.)

Totals: 711,208 output lines. Counting with an x86-64 native build of the same driver (so the counts describe the inputs; the x86 output is not byte-identical to the ARM output): 670,789 rows are numeric states, 40,411 are the exception lines tallied in `native_x86_exception_tally.txt`, and 8 are per-shard summary lines. On every shard the emulator's whole output file, numeric and exception lines alike, was byte-identical to native AArch64. The split comes from the x86 build; it was not counted on the ARM output, but the per-shard line counts match.

## macOS runner (host independence only)

Shards 0 and 1 also ran on a GitHub-hosted `macos-latest` (Apple Silicon) runner: in each, all 6 runs exit 0 and are byte-identical to each other, and the output sha256 equals the ARM value for the same shard above (runs 46839534179 and 46843063415). That run has no native AArch64 comparison (it runs the emulator only), so it shows the emulator gives the same bytes on a macOS host as on a Linux ARM host; it is not a hardware comparison.

The first macOS attempt for shard 1 (run 46839537720) never started: GitHub reported "The job was not acquired by Runner of type hosted even after multiple attempts" (a job annotation; no job log exists). That is a runner-capacity failure, not a test result; the job was re-dispatched with identical inputs as run 46843063415, which passed.

## What this does and does not show

- It is a differential result against one reference: the same binary executed natively on a GitHub-hosted Linux AArch64 runner. It does not establish that the emulator is correct in general, and it does not test SGP4 against reality.
- With 0 differences in 20,000 pseudo-randomly drawn element sets, the one-sided 95% upper bound on the per-element-set difference rate is about 3/20,000 = 1.5e-4 (rule of three). The bound applies only to this generator's distribution (strata weights and ranges in `gen_tles.py`), not to real catalogue objects and not to other programs.
- The runs were triggered by an AI agent, not by an independent party. Anyone can repeat them: the workflow inputs are the raw URL of a shard and its sha256.
- Only the driver's printed output (the whole file) was compared. The two builds share one compiler (zig 0.17.1) and one SGP4 source, so a bug common to both would not show here.
- The x86-64 native build gives a different output hash from the ARM one (as already seen on the real-TLE run); that is a difference between two native machines, and was not characterised on this input set.
- Several runtimes are not covered: the runner CPU model is whatever GitHub supplied, the OS is Linux, and the guest binary is musl-linked.

Reproduce: `python3 gen_tles.py OUT` rebuilds the shards byte for byte; `MANIFEST.txt` has every file's sha256.
