# fcntl_dup_cloexec_signals

- **Status:** fixed in hffgzktbcc-blip/ounce-core#987 (`cb2c69d`)
- **Summary:** `sigqueue(getpid(), SIGRTMIN+1, sv)`. Linux AArch64 on an Apple M3 delivers it (`sq=0:0 q=123456:-1`); `ounce-core` at `7896a37` returned `ENOSYS` (`sq=-1:38 q=-1:0`, `rt_sigqueueinfo` unimplemented) on the interpreter, Tier-3 and Tier-4. With #987 all three print the M3 line. `pipe2`, `F_DUPFD_CLOEXEC` and `clock_getres` already matched.
- Files: `chip_output.txt` (arm64 Docker on the M3), `ounce_core_before.txt` (`7896a37`), `ounce_core_after.txt` (#987).

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < fcntl_dup_cloexec_signals.elf
ounce-core run-elf fcntl_dup_cloexec_signals.elf --cpu=tier4
```
