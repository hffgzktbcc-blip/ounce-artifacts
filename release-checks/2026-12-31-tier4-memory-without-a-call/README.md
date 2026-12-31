# Tier-4 reads and writes guest memory without a call (31 December 2026)

Two changes to ounce-core's optional compiled engine (`--cpu=tier4`), merged as pull requests
[1763](https://github.com/hffgzktbcc-blip/ounce-core/pull/1763) (loads) and
[1764](https://github.com/hffgzktbcc-blip/ounce-core/pull/1764) (stores). Before them, every guest memory access from
compiled code called back into the emulator.

## Builds compared

| Name | ounce-core commit | What it does |
| --- | --- | --- |
| before | `0cd099810e12e6b6335cdef4da148c985da064a3` | every access calls. This is `main` of 30 December, already 55 commits past v1.3.0: it is not the published release |
| loads | `edabeb7d09a776aa10f6184ff0eb60918ebbacc8` | loads read a held page |
| loads and stores | `f632d87174c24c07c87f29f943a9dd45ce7ba736` | stores write a lent page too |

## CPU time, loads and stores against before

Two builds running at the same moment, median of the ratios (less than 1 is faster). Every pair printed the same
output.

| Job | ratio | pairs |
| --- | --- | --- |
| tar, gzip, checksum | 0.61 | 5 |
| word counts | 0.64 | 5 |
| SQLite | 0.77 | 3 |
| git log and diff | 0.79 | 5 |
| Perl | 0.82 | 3 |
| gcc build | 0.92 | 3 |
| Node with a worker | 1.00 | 3 |
| Python compression and threads | 1.00 | 7 |
| Python JSON sort | 1.01 | 5 |
| javac | 1.08 | 3 |
| Ruby | 1.09 | 7 |

Single runs on this machine vary by about 10% either way even side by side.

## Same answers

`gcc`, `javac` and `java`, Node with a worker, Python, Ruby, Perl, SQLite, a Redis server and client, and
`git clone` with `fsck` printed the same output under Tier-3 and Tier-4 (`programs.py`). So did a cross-built Go
program. Lua 5.4 built with `gcc` under Tier-4 and run over ounce-core's source also printed exactly the word counts
made natively. The CI matrix at `f632d87174c24c07c87f29f943a9dd45ce7ba736` ran the Tier-4 tests on Linux (x86-64 and
Arm), macOS (Apple Silicon and Intel) and Windows (x86-64 and Arm): all passed.

## What was tried and not taken

Writing the page lookup out at every store made tar and gzip faster still (0.54 of the loads build, against 0.79 for
the version taken) but made `javac` take 11% to 13% longer, all of it time spent compiling. The version taken has each
store call a small generated routine.

## Limits

- Timed on one x86-64 Linux virtual machine only.
- `javac` is slower than before.
- The default engine is Tier-3; none of this changes it.

`timings.log` has every timing line. `programs.py`, `pair.py` and `time.py` are the scripts, kept as run; their paths
are those of the machine.
