# nx_preadv_eventfd_break

- **Status:** Fixed in `hffgzktbcc-blip/ounce-core#985` (`7896a37`) (found while break-testing `ounce-core#984`; older than it)
- **Summary:** a data read from a `PROT_EXEC`-only page. Linux AArch64 on an Apple M3 raises `SIGSEGV` `SEGV_ACCERR` (`xo=77,1`); `ounce-core` at `e810e41` let the read succeed (`xo=77,0`) on the interpreter, Tier-3 and Tier-4. With #985 all three print `xo=77,1`.
- Files: `chip_output.txt` (arm64 Docker on the M3), `ounce_core_before.txt` (`e810e41`), `ounce_core_after.txt` (#985).

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < nx_preadv_eventfd_break.elf
ounce-core run-elf nx_preadv_eventfd_break.elf --cpu=tier4
```
