# Native engine against QEMU, and where the native engine fails

30 December 2026, ounce-core `1ec5622f0b5a0f675d2817a9a1882f56f306f8af`.

## Benchmark (GitHub Actions run 52696844564, ubuntu-24.04-arm, Neoverse-N2)

Median of 3 runs, milliseconds, including startup and ELF load. Every stdout matched the native run.
QEMU is `qemu-aarch64` 8.2.2. The native engine is `--cpu=native`, which needs a build with `--features nce`
and an AArch64 host; it is not the default.

| Program | Real hardware | QEMU | ounce-core native engine | ounce-core Tier-3 (default) | ounce-core Tier-4 |
|---|---|---|---|---|---|
| xxhash | 2.2 | 10.8 | 8.5 | 12.2 | 49.2 |
| lz4 | 2.6 | 9.9 | 8.4 | 67.5 | 123.2 |
| sqlite | 6.8 | 117.8 | 27.3 | 843.2 | 2672 |
| lua | 7.0 | 80.9 | 15.7 | 1048.6 | 1427.8 |
| zlib | 46.5 | 191.7 | 95.1 | 5397.6 | 2640 |
| cjson | 7.1 | 50.6 | 15.2 | 703.4 | 1588.3 |
| quickjs | 226.8 | 2467.2 | 270.8 | 48096.6 | 17093.7 |
| wasm3 | 23.9 | 326.8 | 110 | 5212.5 | 2344.3 |
| monocypher | 87.9 | 307.9 | 118.5 | 10258.4 | 4412.7 |
| blake3 | 3.1 | 19.3 | 9.3 | 141.4 | 708.2 |

- The native engine took 0.11 to 0.85 of QEMU's time on all ten.
- The better of Tier-3 and Tier-4 took 1.1 to 14 times as long as QEMU.
- Most of these programs run for well under a second, so startup is a large part of the shortest ones.
- The x86-64 job of the same run (`x86-RESULTS.md`, QEMU 10.2.1) has no native engine.
- The reports label the tree dirty. `scripts/bench/vs_qemu.sh` writes into `bench-out/`, which `.gitignore` does not
  list; that is the likely reason, not checked.

## Native engine on the repository's test programs

On an Apple M3 (Ubuntu aarch64 virtual machine), each `tests/linux-elf` program with an `.expected` file ran under
`--cpu=native`; a program that did not match ran again on the default engine.

| Result | Programs |
|---|---|
| Matched the expected output | 20 |
| Failed only on the native engine: `fork`, which `docs/LIMITS.md` says it cannot do | 18 |
| Failed only on the native engine: threads, signals or timers | 10 |
| Differed on both engines, so not comparable as run here | 3 |

The ten: `futexkeys`, `itimer`, `lockfair`, `pifutex`, `signalfd`, `sigwait`, `threadsleep`, `timedwaits`,
`timeorder`, `waitintr`. Each behaved the same before the `mmap` range change,
on ounce-core `c5ddb07923f63e2543fe0242875dedb7fd6879a8`, and after it: same exit
status and same stdout. Their causes are not diagnosed. `docs/LIMITS.md` says native threads are tested on
one program; it does not describe these failures.

`native-sweep.log` holds the output and `native-sweep.sh` the commands.
