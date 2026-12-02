# Integer data-processing classes against an Apple M3, 2 Dec 2026

A manual probe by an AI agent (not a workflow run, not an independent party) on the owner's MacBook: `fuzz_host --word-mask M --word-value V` forces the class bits of every generated word, the host CPU executes each word, and `ounce-core fuzz-replay` replays it in Tier-3 and Tier-4 and compares X0-X30, V0-V31, NZCV and QC. Host: Apple M3. ounce-core checkout `7a70d747423be02c345b4d539eafb7ac537f8ea1` (same `src/` as `main` at the time). Seed 20261202, 100,000 words per class. Tier-3 and Tier-4 gave identical counts in every row, so one row per class is shown.

Rd, Rn and Ra were fixed in every class where they exist (Rd=4, Rn=3, Ra=6), and Rm (=5) in every class except `condcmp_reg`, where Rm is free and so `XZR` (register 31) can occur as an operand; no word uses `SP`, which would corrupt the fuzzer's own stack. The rest of each encoding was random. As in the other runs, x18 is not compared.

| class | word mask | word value | host executed | host SIGILL | emulator unimplemented | exact match | mismatch |
|---|---|---|---|---|---|---|---|
| addsub_imm | 0x1f0003ff | 0x11000064 | 56106 | 43894 | 0 | 56106 | 0 |
| logical_imm | 0x1f8003ff | 0x12000064 | 51581 | 48419 | 0 | 51581 | 0 |
| move_wide | 0x1f80001f | 0x12800004 | 48467 | 51533 | 0 | 48467 | 0 |
| bitfield | 0x1f8003ff | 0x13000064 | 11193 | 88807 | 0 | 11193 | 0 |
| extract | 0x1f9f03ff | 0x13850064 | 4957 | 95043 | 0 | 4957 | 0 |
| addsub_shifted | 0x1f3f03ff | 0x0b050064 | 42451 | 57549 | 0 | 42451 | 0 |
| addsub_extended | 0x1fff03ff | 0x0b250064 | 59342 | 40658 | 0 | 59342 | 0 |
| logical_shifted | 0x1f1f03ff | 0x0a050064 | 54609 | 45391 | 0 | 54609 | 0 |
| addsub_carry | 0x1fffffff | 0x1a050064 | 100000 | 0 | 0 | 100000 | 0 |
| condcmp_reg | 0x1fe00ff0 | 0x1a400060 | 40740 | 59260 | 0 | 40740 | 0 |
| condcmp_imm | 0x1fe00ff0 | 0x1a400860 | 40740 | 59260 | 0 | 40740 | 0 |
| cond_select | 0x1fff03ff | 0x1a850064 | 26504 | 73496 | 0 | 26504 | 0 |
| dp_1source (rerun, opcode free) | 0x7fff03ff | 0x5ac00064 | 7590 | 92410 | 0 | 7590 | 0 |
| dp_2source | 0x7fff03ff | 0x1ac50064 | 18774 | 81226 | 0 | 18622 | 152 |
| dp_3source (Ra=6) | 0x1f1f7fff | 0x1b051864 | 8243 | 91757 | 1162 | 7081 | 0 |

Counts are of the 100,000 words generated per class; words the host rejects (SIGILL) are not compared.

## What the differences are

- **dp_2source, 152 mismatches, one class (`0x9ac03000`)** is `PACGA` (pointer-authentication generic code), and the host result is not reproducible between processes. Two checks: (1) `llvm-mc --disassemble -triple=aarch64` decodes the example word `0x9ac53064` as `pacga x4, x3, x5`; (2) running that one word with identical register inputs in three separate host processes (300 cases each) gave a different x4 every time: runs 1 and 2 differed on 300 of 300 cases, runs 2 and 3 differed on 300 of 300, runs 1 and 3 agreed on 0 of 300, only x4 differed (no other output field), and x4's low 32 bits were zero in every case while the upper 32 bits changed. That fits a keyed code with a secret per-process key; so this comparison cannot judge `PACGA`: these 152 mismatches are not evidence of an emulator bug, and the emulator's `PACGA` result is unchecked. It does not show where the host key comes from or how the emulator's `PACGA` (`src/cpu/pauth.rs`) is keyed. All other dp_2source classes matched.
- **dp_3source, 1,162 unimplemented words, two classes (`0x9b401800`, `0x9bc01800`)**: these are `SMULH` and `UMULH` with Ra=6. For those two the Ra field should be all ones: the host executes these words with Ra=6, and ounce-core's decoder rejects them. The real encodings (Ra=31) were run separately: `0x9b457c64` (SMULH) and `0x9bc57c64` (UMULH), 50,000 words each, Tier-3 and Tier-4: 50,000 exact matches, 0 mismatches.
- **dp_1source**: the first run froze the opcode bits and so only tested `RBIT` (two encodings); it is not counted. The rerun with the opcode free and opcode2 = 0 executed 7,590 words in 11 classes: 0 mismatches on both tiers.

## What this does and does not show

- Zero mismatches in every class except the PACGA one (dp_3source: 1,162 words were not compared; see above), on one Apple generation (M3), one seed, 100,000 words per class. It is not a statement about the Linux runner: the same probe has not been run on `ubuntu-24.04-arm` (the nightly workflow takes no word mask).
- 3/n bounds per class would be 3/(host-executed count) at 95%, for this generator's distribution only; classes with few executed words (extract: 4,957) have the weakest bound (about 6e-4). `addsub_carry` leaves only sf, op and S free, so its 100,000 words are 8 distinct encodings with random register values; `dp_1source` (rerun) and `dp_2source` are similarly narrow.
- Not covered: register 31 forms (SP and XZR), register aliasing (Rd = Rn = Rm), PC-relative and memory instructions, system instructions, atomics, crypto, SVE.
