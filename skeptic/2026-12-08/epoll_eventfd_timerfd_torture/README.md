# epoll_eventfd_timerfd_torture

- **Status:** Partial — `eventfd2`, `preadv`, and `pwritev` fixed in `hffgzktbcc-blip/ounce-core#984` (`e810e41`); `epoll_create1` stays intentionally refused (`-ENOSYS`) per `docs/LIMITS.md` so runtimes fall back to `poll`; `timerfd_create` (`85`) remains open (`-ENOSYS`).
- **Summary:** Tests `eventfd2` (`19`), `epoll_create1` (`20`), `preadv` (`69`), `pwritev` (`70`), and `timerfd_create` (`85`). Real Apple M3 Linux prints `efd=0/8/1/10/11 ep=0/1/1 iov=8/8/AZ tmr=0`. Before `#984`, all three `ounce-core` engines returned `-ENOSYS` (`38`) on all five (`efd=38/-1/-1/0/0 ep=38/-1/0 iov=-1/-1/   tmr=38`). After `#984` (verified at `7896a37`), `eventfd2`, `preadv`, and `pwritev` match the M3 (`efd=0/8/1/10/11 ... iov=8/8/AZ`) across `interpreter`, `tier3`, and `tier4`, while `ep=38/-1/0` and `tmr=38` remain `-ENOSYS`.
- Files: `chip_output.txt` (arm64 Docker on the M3), `ounce_core_before.txt` (`15f315d`), `ounce_core_after.txt` (`7896a37`).

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < epoll_eventfd_timerfd_torture.elf
ounce-core run-elf epoll_eventfd_timerfd_torture.elf --cpu=tier4
```
