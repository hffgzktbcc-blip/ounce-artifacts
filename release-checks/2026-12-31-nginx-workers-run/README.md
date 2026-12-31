# nginx with worker processes under ounce-core, 31 December 2026

ounce-core `7add325ffd96e74fb610376f6af319bcde06bdf7`, the head of [pull request 1768](https://github.com/hffgzktbcc-blip/ounce-core/pull/1768). It was merged as `1ce5286849301acee9022bdc8564c8f82b3ace5d`, with the same files.

In the [earlier record of the same day](../2026-12-31-real-programs-run-whole/) nginx 1.28.3 with two worker processes
did not run: `ioctl(FIOASYNC)` failed, so no worker started. Pull request 1768 adds `SIGIO` for sockets and pipes.
With it the job serves a file, the same file gzipped and 30 requests, and stops cleanly.

| Log | What it is | Result |
|---|---|---|
| [tier3.log](tier3.log) | the earlier record's `jobs.py`, job `nginx serves files`, Tier-3 | runs |
| [tier4.log](tier4.log) | the same, Tier-4 | runs |
| [nginx-workers.log](nginx-workers.log) | the earlier record's `nginx-workers.sh`, which shows the two workers start | both start |

[check.sh](check.sh) compares the two downloads with `seq 2000 | sha256sum` and looks for the counts: 30 answered
requests and 33 lines in the access log.

## Limits

- nginx still logs `io_setup` (`ENOSYS`) and `prctl(PR_SET_DUMPABLE)` as failing in each worker, and goes on.
- The times are single runs on a shared container: 7.4 s on Tier-3 and 31.3 s on Tier-4. The cause of the difference
  was not looked into, and no speed was compared with QEMU.
- The nginx root is the one the earlier record describes. No Arm chip was involved.
