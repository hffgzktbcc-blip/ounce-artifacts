# `timerfd_create` / `timerfd_settime` / `timerfd_gettime` (`ounce-core#997`)

Before this change `ounce-core` stopped these syscalls with `unimplemented Linux syscall 85 (timerfd_create): returning -ENOSYS`. PR #997 adds them. `epoll` stays refused on purpose.

- **Reference:** Apple M3 under Linux, `docker run -i --rm --platform linux/arm64 rust:1-bookworm` (static musl ELFs piped in). Engines share one decoder, so their agreement with each other is regression evidence only.
- **Before:** `ounce-core` `main` at `39403a9`, release build with `--features native-jit`, `--cpu=interpreter|tier3|tier4`.
- **After:** the `feat/timerfd` branch of `ounce-core` PR [#997](https://github.com/hffgzktbcc-blip/ounce-core/pull/997) as built when the files were captured. The commit was not recorded at capture time. The PR was later merged with only a changelog conflict fixed (merge commit `6bc27b9`, head `aea1ee7`), and the capture was not repeated on that head.

| Program | M3 | Before (`39403a9`) | After (PR #997 branch) |
|---|---|---|---|
| `timerfd_break.elf` (new, 75 output lines) | 75 lines | stops with `-ENOSYS`; 74 of the 75 M3 lines are missing or different, on all 3 engines | all 75 lines byte-identical to M3 on interpreter, tier3 and tier4 |
| `epoll_eventfd_timerfd_torture.elf`, `tmr=` field | `tmr=0` | `tmr=38` on all 3 engines | `tmr=0` on all 3 engines |

The torture program's `ep=38/-1/0` field (the deliberate `epoll` refusal) is the same before and after.

The probe covers bad clock ids, bad flags, `TFD_NONBLOCK` and `TFD_CLOEXEC`, relative and absolute arming, periodic timers, `timerfd_gettime`, `read` on an unexpired and an expired timer, `ppoll`, `dup`, a closed descriptor, a bad pointer, and creating 50 or more timers.

## Files

`timerfd_break.{c,elf}`, `epoll_eventfd_timerfd_torture.{c,elf}` (`zig cc -target aarch64-linux-musl -O2 -static`); `chip_output.txt` (M3 output of `timerfd_break.elf`: a `uname` line, 75 probe lines, `exit=0`); `ounce_core_before.txt` and `ounce_core_after.txt` (per engine, both programs); `MANIFEST.txt` (SHA-256, checked by `verify.sh`).

## Limits

- One run per engine, one M3. The M3 output was stable over repeated runs, but on an already-expired absolute timer the M3 itself raced, so the probe sleeps 5 ms there. Under `--deterministic` the clock starts at 0, so the probe avoids a zero `it_value` and negative absolute times.
- The `ounce_core_*.txt` files drop the `engine=` summary line and keep the engine banners; the `uname` line and `exit=0` appear only in the M3 file, so compare the 75 probe lines.
- Known gaps (documented in `ounce-core` `docs/LIMITS.md`): `TFD_TIMER_CANCEL_ON_SET` does nothing, `fchmod` on a timerfd is a no-op and was not probed on the M3, and expirations are counted lazily.
- `--cpu=native` was not run. The "after" files were not re-captured on the merged head.

> 14 Dec 2026: binaries here were rebuilt to drop a home-folder path, so their SHA-256 changed. Running code is identical; see [`skeptic/rebuild-2026-12-14/`](../../rebuild-2026-12-14/).
