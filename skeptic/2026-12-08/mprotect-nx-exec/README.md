# mprotect-nx-exec

- **Status:** Open (diagnosed by Hydrogen; queued for War Room fix)
- **Summary:** After mapping an anonymous `PROT_READ | PROT_WRITE` page, writing valid AArch64 code (`mov x0, #127; ret`), and calling `mprotect(page, 4096, PROT_READ)` to drop `PROT_EXEC`, jumping into `page` executes instead of raising `SIGSEGV` (`SEGV_ACCERR`). Real Apple M3 Linux prints `nx_segv=1`; `ounce-core` (interpreter, Tier-3, Tier-4) calls `mmu.read_u32` without checking `Permission.execute` and prints `nx_segv=0`.

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < madvise_mincore_brk_torture.elf
ounce-core run-elf madvise_mincore_brk_torture.elf --cpu=tier4
```
