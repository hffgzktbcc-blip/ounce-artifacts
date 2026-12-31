# Whole real programs under ounce-core, 31 December 2026

ounce-core `02ef6f8cec4a70672b28f42f62ed7cdacdfe997b`, the head of [pull request 1767](https://github.com/hffgzktbcc-blip/ounce-core/pull/1767). It was merged as `395d89c39bd64a75549cff296555763af8f06f65`, with the same files.

Unchanged Alpine v3.23 aarch64 programs, run by a shell inside the emulator. Running them showed three gaps, fixed
before these runs: pull requests [1765](https://github.com/hffgzktbcc-blip/ounce-core/pull/1765) (edge-triggered
`epoll`), [1766](https://github.com/hffgzktbcc-blip/ounce-core/pull/1766) (System V shared memory) and 1767 (the
parent-death signal).

| Job | Tier-3 | Tier-4 | Checked against |
|---|---|---|---|
| PHP 8.4.27 script: word counts, a hash, a file, a child shell | runs | runs | the count and both hashes, computed by Python |
| PHP's built-in server and curl | runs | runs | what it printed only |
| nginx 1.28.3 in one process: a file, the same file gzipped, 30 requests | runs | runs | `seq 2000 \| sha256sum` |
| nginx with two worker processes | **does not run** | not run | |
| PostgreSQL 17.12: `initdb`, start, 50,000 rows, a query, stop | runs | runs | the four values, computed by Python |
| CMake 4.1.3, samurai 1.2 (Alpine's `ninja`) and g++ 15.2.0 build a C++ program, which runs | runs | runs | the same source, built natively with g++ 13.3.0 |
| FFmpeg 8.0.1 makes a 3 second video and reads it back | runs | runs | the same binary and commands under QEMU 8.2.2 |
| `file`, `sha256sum`, `curl` on a local file, `sort`, `timeout` | runs | runs | the hashes and size, computed by Python |

[verify.py](verify.py) computes the PHP, PostgreSQL, nginx and file values itself, and takes the FFmpeg and C++ ones
from [reference.log](reference.log), which [reference.sh](reference.sh) wrote without ounce-core.
[verify.log](verify.log) is its output.

## What does not work

nginx with worker processes stops at `ioctl(FIOASYNC)`, which answers "not a tty", so no worker starts
([nginx-workers.log](nginx-workers.log), a short run with the same worker settings by
[nginx-workers.sh](nginx-workers.sh)). In [tier3.log](tier3.log) the job ran until the 900 second limit.

Since [pull request 1768](https://github.com/hffgzktbcc-blip/ounce-core/pull/1768) it runs: see
[2026-12-31-nginx-workers-run](../2026-12-31-nginx-workers-run/).

## The logs

- [tier3.log](tier3.log) comes from [jobs.py](jobs.py) before two changes: the one-process nginx job was added, and
  the last job was renamed (it fetches no URL over TLS) and calls `busybox awk`, because the root has no `awk` link.
  [tier3-added.log](tier3-added.log) has those two jobs, from two further runs.
- [tier4.log](tier4.log) holds one run of every job but the worker one; its last job is the renamed one, run again.
- Calls answered `ENOSYS`, after which the program carried on: 0 (`io_setup`), 84 (`sync_file_range`), 107
  (`timer_create`) and 425 (`io_uring_setup`).

## Limits

- The times in the logs are single runs on a shared container. Tier-4 took longer than Tier-3 on the CMake build
  (296 s against 116 s), nginx (35 s against 8 s), the PHP server (4.8 s against 1.3 s), FFmpeg (36 s against 24 s)
  and PostgreSQL (135 s against 115 s). The cause was not looked into. No speed was compared with QEMU.
- PostgreSQL (about 3.5 billion instructions) and the CMake build (about 4.1 billion) need `--max-insns` raised above
  its default.
- No Arm chip was involved.
- [assemble-and-run.sh](assemble-and-run.sh) builds the root again with [apk.py](apk.py) and
  [copylinks.py](copylinks.py) and runs the jobs.
  [packages.txt](packages.txt) has the sha256 of the 177 packages used here.
