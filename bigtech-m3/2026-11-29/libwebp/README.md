# libwebp bigtech rerun — 29 Nov 2026 (SAST, UTC+2)

Complete six-engine run of the committed `webp_drv.c` driver against a native Apple M3 oracle.
Do not confuse this with the 25 Nov 50-line driver.

## Result

libwebp `5eddebf239648449cbf97dc73ede61e4eddf58ae` (`v1.6.0-424`).
Native oracle: 57 lines (`cases=56` = 7 sizes × 8 modes + summary).
All 6 runs (webp_O2 / webp_O3 × interpreter, Tier-3, Tier-4) exited 0, printed 57 lines, and were byte-identical to `webp.ref`.

| Opt | Engine | Wall (s) | Instructions | Syscalls | vs oracle |
|---|---|---:|---:|---:|---|
| -O2 | Tier-4 | 135.972 | 14,429,300,726 | 1183 | 57/57 match |
| -O2 | interpreter | 550.012 | 14,429,300,726 | 1183 | 57/57 match |
| -O2 | Tier-3 | 342.676 | 14,429,300,726 | 1183 | 57/57 match |
| -O3 | Tier-4 | 134.765 | 14,417,547,857 | 1183 | 57/57 match |
| -O3 | interpreter | 550.160 | 14,417,547,857 | 1183 | 57/57 match |
| -O3 | Tier-3 | 344.132 | 14,417,547,857 | 1183 | 57/57 match |

Times are wall-clock from the Apple M3 MacBook (macOS 26.6.2 / 25G83, 8 cores, 16 GiB), measured in SAST on 29 Nov 2026. ounce-core `6124d860814f794be0d35e4f0d510f4ef91ab8f8` (then `origin/main`, `#628`), built `cargo build --release --locked --features native-jit` (rustc 1.98.0). Zig 0.17.1. Apple clang 21.0.0. Run order: Tier-4 first, then interpreter, then Tier-3, with a 30 s pause between the two Tier-4 runs and 120 s cool-downs before and between the longer interpreter and Tier-3 runs. One heavy job, in the foreground, with at least 2 GiB free. secp256k1 was not run.

## How to reproduce

Work in a temporary directory or a git worktree of `~/orca/ounce-core-hffgzktbcc-blip` at `6124d860` or later. Do not use `~/Projects/ounce-core`. Keep at least 2 GiB free and run one heavy job at a time, in the foreground, on a cool machine.

1. Checkout ounce-core at `6124d860814f794be0d35e4f0d510f4ef91ab8f8` (or later, if you are measuring a newer tree — label the SHA).
2. `cargo build --release --locked --features native-jit` and confirm `ounce-core info` shows `native-jit (Tier-4): enabled`.
3. Install Zig 0.17.1 for aarch64-macos.
4. Copy `docs/verify/bigtech/` into `$BT/h` and clone libwebp at `5eddebf239648449cbf97dc73ede61e4eddf58ae` into `$BT/libwebp`.
5. From `$BT/h`, run `BT=$BT ZIG=/path/to/zig-0.17.1/zig bash run_webp.sh`. This builds `webp_native`, `webp_O2`, `webp_O3` and writes the 57-line native oracle to `webp.ref`.
6. For each ELF in `webp_O2` then `webp_O3`, and for each engine in this order — `tier4`, `interpreter`, `tier3` — run:

   `ounce-core run-elf ./$ELF --cpu=$ENGINE --max-insns=400000000000 --report-json=report.json > out 2> err`

   Let the machine cool for about 30 s between the two Tier-4 runs, and for about 120 s before the interpreter, between the two interpreter runs, before Tier-3, and between the two Tier-3 runs.
7. Each run must exit 0, print 57 lines, and `cmp` equal to `webp.ref`. Instruction counts must agree across the three engines of the same ELF (O2: 14429300726; O3: 14417547857).

The script used for this run is `run.sh` in this directory. Raw per-engine `stdout.txt`, `stderr.txt`, `report.json`, `meta.txt` and `wall.txt` are under `webp_O2-*` and `webp_O3-*`. `summary.log` is the diary. `webp.ref` is the native oracle. The guest ELFs and `webp_native` are included so the exact binaries can be re-run without rebuilding.
