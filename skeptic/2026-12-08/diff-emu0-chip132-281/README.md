# diff-emu0-chip132-281

- **Status:** Open (queued for `fix/warroom-decoder-br-imm`)
- **Summary:** Mutated `primes.elf` flips 1 byte at `vaddr 0x10147dc` (`br x10` `0xd61f0140` -> unallocated `0xd6df0140`, `opc=0110`). Real Apple M3 Linux exits `132` (`SIGILL`); `ounce-core` (interpreter, Tier-3, Tier-4) ignores bits `24:23` in `decoder.rs`, silently executes it as `br x10`, and exits `0`.
