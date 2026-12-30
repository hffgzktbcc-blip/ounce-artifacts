# Real programs on real data, before and after the changes of 29 and 30 December 2026

[bench.py](bench.py) ran four jobs on ounce-core's own source and history, under two builds and both block engines,
on one x86-64 Linux container. [timings.log](timings.log) is its output.

- "Before" is ounce-core `e7d1c8db99dbfa359903b009bed29418ea68d7ce`.
- "After" is ounce-core `c5ddb07923f63e2543fe0242875dedb7fd6879a8`. The speed changes between the two are #1755 (a process keeps
  its compiled code when another one runs) and #1759 (after a store to a code page, only that page's code is looked at).

Best time in seconds, with the slowest run in brackets.

| Job | Runs | Tier-3 before | Tier-3 after | Tier-4 before | Tier-4 after |
|---|---|---|---|---|---|
| Word counts over the Linux layer source (busybox pipeline) | 2 | 43.7 (52.5) | 38.6 (49.7) | 112.6 (132.4) | 16.9 (25.2) |
| tar, gzip and checksum of the source (busybox pipeline) | 3 | 12.5 (12.8) | 10.9 (12.3) | 53.1 (53.2) | 5.5 (6.2) |
| git log and diff on the real history | 3 | 41.8 (42.1) | 36.6 (37.9) | 146.3 (148.8) | 25.8 (28.3) |
| Build Lua 5.4 with make and gcc, then run it | 1 | 1047 | 1081 | 3433 | 3242 |

## What it shows

- Tier-4 took 5.7 to 9.6 times less time on the three pipelines after the changes, and was then the faster engine on them.
- Tier-3, the default, took 12 to 13% less time on the three pipelines.
- The gcc build did not get faster: about 18 minutes on Tier-3 and 54 on Tier-4.

## One check against QEMU

The Python transit-timing check of [papers/2202.03401](../../papers/2202.03401/2026-12-09/) is one process, so it also
ran under QEMU's user mode (`qemu-aarch64` 8.2.2, `-L` on the same root, same Python binary). One run each, on the
"after" build only.

| Engine | Seconds |
|---|---|
| QEMU | 127 |
| ounce-core Tier-4 | 1240 |
| ounce-core Tier-3 (default) | 2363 |

All three printed the receipt's recorded output. ounce-core took about 10 times as long as QEMU on Tier-4 and 19 times
as long on Tier-3.

## Checks

Every run exited 0, and the four builds printed the same bytes for each job. The first three outputs also match the
host's own tools ([native-check.sh](native-check.sh), [its output](native-check.log)); the Lua job's output matches
counts computed on the host by bench.py. ounce-core lists a directory by name, so the host's `tar` needs
`--sort=name` to match.

## Data

The source and history of ounce-core at `93ec3677a6798c2d186464baae8614781d391121`, and the Lua 5.4 sources shipped in
`lupa-2.9.tar.gz` from PyPI (sha256 `885a3c95ff7fad998bced6c576c69fa69ce6e245239a209be4693e9c8110fd6f`). The Alpine
aarch64 roots held BusyBox 1.38.0 for the pipelines, and gcc 15.2.0, make 4.4.1 and git 2.56.1 for the rest.

## Limits

One machine and four jobs. The word-count runs differ by up to half between runs, so read its small Tier-3 change as
noise. The Lua job ran once per build. The four jobs have no QEMU comparison: they start other programs, which
QEMU's user mode does not follow without `binfmt_misc`. Nothing here is compared with native speed.
