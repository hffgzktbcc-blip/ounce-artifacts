# diff-emu71-chip132-117

- **Status:** Open (diagnosed by Hydrogen; decoder follow-up pending)
- **Summary:** Mutated `primes.elf` executes unallocated AdvSIMD encoding `0x6E8A2863` (`Q=1, U=1, bit21=0, bits[11:10]=10, size=10`) at `pc=0x10153cc`. Real Apple M3 Linux raises `SIGILL` (`132`); `ounce-core` (interpreter, Tier-3, Tier-4) returns `None` from `src/cpu/decoder.rs` (`26b2`/`26c`/`27b`) and stops with exit `71` (`Unimplemented`).

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x 1000' < diff-emu71-chip132-1796744734-117.elf
ounce-core run-elf diff-emu71-chip132-1796744734-117.elf --cpu=tier4 -- 1000
```
