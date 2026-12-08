# openat_efault_break

- **Status:** Open (pre-existing syscall bug caught while break-testing `hffgzktbcc-blip/ounce-core#985`)
- **Summary:** Execute-only (`PROT_EXEC`) checks in `#985` match the M3 bit-for-bit on hot 500x JIT execution, `u8`/`u32`/`u64` data reads, cross-page unaligned load (`si_addr=+2`), `write(fd, xpage, 4)` (`-EFAULT`), and `X -> RW (NX fault) -> X -> RX` transitions. However, `open((const char *)xpage, O_RDONLY)` on an unreadable pointer returns `-1` / `ENOENT` (`2`, `op=-1:2`) on all 3 engines at `7896a37` instead of real M3 `-1` / `EFAULT` (`14`, `op=-1:14`), because `sys_openat` maps all `read_path` errors (`Err(-EFAULT)`) to `-ENOENT`.
- Files: `chip_output.txt` (arm64 Docker on the M3), `ounce_core_output.txt` (`7896a37`).

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < openat_efault_break.elf
ounce-core run-elf openat_efault_break.elf --cpu=tier4
```
