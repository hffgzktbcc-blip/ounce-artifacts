# `rt_sigaction(SIG_IGN)` and pending blocked signals (`ounce-core#995`)

Linux (`kernel/signal.c`, `do_sigaction`) drops a signal, and its queued `siginfo`, from the pending sets the moment its action becomes `SIG_IGN`, or `SIG_DFL` where the default action is ignore (`SIGCHLD`, `SIGCONT`, `SIGURG`, `SIGWINCH`). `ounce-core` dropped it only at delivery, so a blocked pending signal survived the change.

- **Reference:** Apple M3 under Linux, `docker run -i --platform linux/arm64 rust:1-bookworm` (static musl ELFs piped in). Engines share one decoder, so their agreement with each other is regression evidence only.
- **Before:** `ounce-core` `main` at `447cac5`, release build with `--features native-jit`, `--cpu=interpreter|tier3|tier4`.
- **After:** `ounce-core` PR [#995](https://github.com/hffgzktbcc-blip/ounce-core/pull/995), head `c69908c`, same build and engines.

| Program | M3 | Before (`447cac5`) | After (`c69908c`) |
|---|---|---|---|
| `sig_ign_pending_repro.elf` (skeptic repro), `ign_pend=` | `1->0` | `1->1` on all 3 engines | `1->0` on all 3 engines, line byte-identical to M3 |
| `sig_ign_pending_break.elf` (new, 11 lines + exit code) | exit 3 | prints line 1 (`pend=1->1 hits=1`), then dies of `SIGUSR2`, exit 140, on all 3 engines | stdout and exit code byte-identical to M3 on all 3 engines |

The break test covers `SIGUSR1` and `SIGUSR2` with `SIG_IGN` (then `SIG_DFL` plus unblock must not kill), `SIGCHLD`/`SIGURG`/`SIGWINCH` with `SIG_DFL`, a query-only `sigaction` and a same-handler control (both keep the pending signal), three `sigqueue` instances of `SIGRTMIN+1` with `SIG_IGN`, an untouched second RT number, `SIG_IGN` while unblocked, and `SIGKILL`/`SIGSTOP` (`EINVAL`).

## Files

`sig_ign_pending_repro.{c,elf}`, `sig_ign_pending_break.{c,elf}` (`zig cc -target aarch64-linux-musl -O2 -static`); `chip_output.txt` (M3 output of both programs); `ounce_core_before.txt` and `ounce_core_after.txt` (per engine, both programs, stdout then `exit=`); `MANIFEST.txt` (SHA-256, checked by `verify.sh`).

## Limits

One run per engine, one M3 (M3 output was identical over 2 runs of each program). `--cpu=native` was not run. The repro's other fields (`cnt`, `neon`, `rec`) match the M3 before and after; only `ign_pend` differed.

> 14 Dec 2026: binaries here were rebuilt to drop a home-folder path, so their SHA-256 changed. Running code is identical; see [`skeptic/rebuild-2026-12-14/`](../../rebuild-2026-12-14/).
