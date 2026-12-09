# Skeptic War Room Findings — 2026-12-09

## 1. `lseek` `SEEK_DATA`/`SEEK_HOLE` and Virtual `/dev` (`ounce-core#994`)

| Folder | What it covers | PR |
|---|---|---|
| [`lseek_seek_data_dev/`](lseek_seek_data_dev/) | `lseek` `SEEK_DATA`/`SEEK_HOLE` and the virtual `/dev` directory: Apple M3 Docker vs `ounce-core` before (`2d9cb4e`) and after (`3bbf060`) | [`ounce-core#994`](https://github.com/hffgzktbcc-blip/ounce-core/pull/994) |

## 2. `sigaltstack` Parity with Linux (`ounce-core#993`)

`sigaltstack` parity with Linux: `SS_ONSTACK`, `SS_AUTODISARM`, `EPERM`, `ENOMEM`, `old_ss` flags.

- **Reference:** Apple M3 under Linux, `docker run --platform linux/arm64 alpine:latest` (static musl ELFs, copied in with `docker cp`). Engines share one decoder, so their agreement with each other is regression evidence only; the M3 is the reference.
- **Before:** `ounce-core` `main` at `3759bf0`, release build with `--features native-jit`, `--cpu=interpreter|tier3|tier4`.
- **After:** `ounce-core` PR [#993](https://github.com/hffgzktbcc-blip/ounce-core/pull/993), head `a56ab72`, same build and engines.

| Folder | Catch | Before (`3759bf0`) | After (`a56ab72`) |
|---|---|---|---|
| [`sigaltstack_onstack_break/`](sigaltstack_onstack_break/) | skeptic repro: a handler on the alt stack reads `ss_flags & SS_ONSTACK` | `on_alt=0` in all 5 handler records, M3 `1` (1 line differs, 3 engines) | byte-identical to M3 on interpreter, tier3, tier4 |
| [`sigaltstack_parity_break/`](sigaltstack_parity_break/) | new 91-line break test: enable flags, mode validation, size limits, `EFAULT` order of effects, `sp` edge probe, nested signals, `EPERM`, `SS_AUTODISARM` + `sigreturn` | 47 M3 lines differ (3 engines) | byte-identical to M3 on interpreter, tier3, tier4 (M3 stable over 2 runs) |

Files per folder: `<name>.c`, `<name>.elf`, `<name>.m3.txt`, `<name>.before-<engine>.txt`, `<name>.fixed-<engine>.txt`. `MANIFEST.txt` holds the SHA-256 of every file; `verify.sh` at the repository root checks it.

## 3. `rt_sigaction(SIG_IGN)` Drops Pending Blocked Signals (`ounce-core#995`)

| Folder | What it covers | PR |
|---|---|---|
| [`sig_ign_pending/`](sig_ign_pending/) | `rt_sigaction` with `SIG_IGN`, or `SIG_DFL` where the default is ignore, drops a blocked pending signal and its queued `siginfo`: Apple M3 Docker vs `ounce-core` before (`447cac5`) and after (`c69908c`); break test byte-identical to M3 on all 3 engines after the fix | [`ounce-core#995`](https://github.com/hffgzktbcc-blip/ounce-core/pull/995) |

## 4. `timerfd` Syscalls (`ounce-core#997`)

| Folder | What it covers | PR |
|---|---|---|
| [`timerfd/`](timerfd/) | `timerfd_create`/`settime`/`gettime`: Apple M3 Docker vs `ounce-core` before (`39403a9`, `-ENOSYS`) and after (PR branch); 75-line break test byte-identical to M3 on all 3 engines after, 74 of 75 lines different before; torture program `tmr=38` before, `tmr=0` after | [`ounce-core#997`](https://github.com/hffgzktbcc-blip/ounce-core/pull/997) |

## Facts the M3 gave that differ from the Linux source one might assume

- Minimum alt stack is **5120** (`MINSIGSTKSZ` on arm64): `5119` is `ENOMEM`, `5120` works. Not 2048.
- The signal frame's `uc_stack.ss_flags` holds the **stored** flags (`0`, `1` or `0x80000000`), never `SS_ONSTACK`, even for a signal taken while on the stack.
- "On the stack" is `base < sp <= base + size` (edge probe in the break test: `sp = base` is off, `sp = base + size` is on). An armed `SS_AUTODISARM` stack is never on.
- A failing call leaves `old_ss` untouched; a bad `old_ss` pointer still applies `ss` (`EFAULT` after the change); a bad `ss` pointer changes nothing.

## Limits

- One run of each ELF per engine, one M3. The break test's `nested_sp_below_outer` check is printed only when both handlers ran on the same stack, because mmap address order differs between Linux (down) and `ounce-core` (up).
- The `sp` edge probe uses a 64 KiB stack only. `--cpu=native` was not run.
- Instruction counts differ between runs and are not compared; only stdout is.
