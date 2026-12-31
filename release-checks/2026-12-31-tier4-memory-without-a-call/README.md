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

Single pairs on this machine differ by up to about 20%, sometimes more, even side by side (Node's pairs ran from 0.92
to 1.19, Ruby's from 0.94 to 1.21). Python and Ruby first gave 1.18 and 1.19 over 3 pairs and were run again with 7;
the table has the repeats. javac also had one separate pair at 1.12.

## Same answers

`gcc`, `javac` and `java`, Node with a worker, Python, Ruby, Perl, SQLite, a Redis server and client, and
`git clone` with `fsck` printed the same output under Tier-3 and Tier-4 (`programs.py`). So did a cross-built Go
program. Lua 5.4 built with `gcc` under Tier-4 and run over ounce-core's source also printed exactly the word counts
made natively. The CI matrix at `f632d87174c24c07c87f29f943a9dd45ce7ba736` ran the Tier-4 tests on Linux (x86-64 and
Arm), macOS (Apple Silicon and Intel) and Windows (x86-64 and Arm): all passed.

## What was tried and not taken

Writing the page lookup out at every store made tar and gzip faster still (0.54 of the loads build, against 0.79 for
the version taken) but made `javac` take 11% to 13% longer, about 24 of the 32 extra seconds of it spent compiling. The version taken has each
store call a small generated routine.

## Limits

- Timed on one x86-64 Linux virtual machine only.
- `javac` is slower than before.
- Tier-4 is still slower than the default engine on much of this work: run one after the other, it took longer on 7 of
  the 10 programs (`javac hello` 252 s against 97 s) and on the Lua build (2,094 s against 568 s).
- The default engine is Tier-3; none of this changes it.

`timings.log` has the medians and ranges, and the pair lines for `javac`; its output hashes are the only ones kept. `programs.py`, `pair.py` and `time.py` are the scripts, kept as run; their paths
are those of the machine.
