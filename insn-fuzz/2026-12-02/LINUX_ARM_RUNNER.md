# Integer-class probes and edge corpus on a GitHub-hosted Linux AArch64 runner, 2 Dec 2026

The same 15 integer-class probes and the edge corpus that were run on an Apple M3 (`INTEGER_CLASSES.md`, `FP_EDGE_M3.md`) were run on a GitHub-hosted `ubuntu-24.04-arm` runner and, for the edge corpus, on `macos-latest`. They used the `Nightly instruction fuzz` workflow's new manual inputs `word_mask`, `word_value` and `corpus` (ounce-core PR #789, workflow file at commit `abd1201acdedb44b515c8c80f07b9dbd2ea8d46f`, dispatched from that PR's branch). The reference is each runner's own CPU, via `fuzz_host`. Counts below were read from the job logs.

## Edge corpus (`corpus=edge`, 277 words)

| Host | Run | CPU as logged | Executed on host | Mismatches |
|---|---|---|---|---|
| `ubuntu-24.04-arm` | 46870484928 | `CPU part 0xd49` | 389,556 | 0 |
| `macos-latest` | 46870490217 | `Apple M1 (Virtual)` | 389,556 | 0 |

Tier-3 and Tier-4 give identical counts. The executed count is the same as the 389,556 cases of the M3 run (`FP_EDGE_M3.md`); no word was undefined on either runner.

## Integer classes (seed 20261202, 100,000 words each, `ubuntu-24.04-arm`)

Mask/value pairs are the ones recorded in `INTEGER_CLASSES.md` (`dp_1source` is its rerun row, mask `0x7fff03ff`). The runner's CPU was not read from these logs; the edge run above shows part `0xd49`.

| class | run | conclusion | executed on host | host SIGILL | mismatches |
|---|---|---|---|---|---|
| addsub_imm | 46870546366 | success | 56,664 | 43,336 | 0 |
| logical_imm | 46870551653 | success | 51,581 | 48,419 | 0 |
| move_wide | 46870557720 | success | 48,467 | 51,533 | 0 |
| bitfield | 46870744362 | success | 11,193 | 88,807 | 0 |
| extract | 46870766193 | success | 4,957 | 95,043 | 0 |
| addsub_shifted | 46870789617 | success | 42,451 | 57,549 | 0 |
| addsub_extended | 46870811255 | success | 59,342 | 40,658 | 0 |
| logical_shifted | 46870880605 | success | 54,609 | 45,391 | 0 |
| addsub_carry | 46870900176 | success | 100,000 | 0 | 0 |
| condcmp_reg | 46870965880 | success | 40,740 | 59,260 | 0 |
| condcmp_imm | 46870989345 | success | 40,740 | 59,260 | 0 |
| cond_select | 46871055593 | success | 26,504 | 73,496 | 0 |
| dp_1source | 46871076881 | success | 7,590 | 92,410 | 0 |
| dp_2source | 46871101452 | **failure** | 19,202 | 80,798 | **152** |
| dp_3source | 46871167909 | success | 8,243 | 91,757 | 0 |

Total executed on the host across the 15 runs: 572,283 words.

## The one failure

All 152 mismatches in `dp_2source` are word `0x9ac53064` (`PACGA`) with different NZCV inputs, the same word and the same count as on the M3. `PACGA` output depends on a per-process secret key, so host and emulator cannot agree (see `INTEGER_CLASSES.md`). It is not evidence of an emulator bug, and it makes that class red whenever it is run, so it cannot be a pass/fail gate unless that word is excluded.

## What this does and does not show

- Zero mismatches in the other 14 classes and in the edge corpus, for one seed, on one runner type. The seed and the words are the same as the M3 probe, so this repeats those words on another CPU (the Linux runner reports Arm part `0xd49`); it does not draw new ones.
- Two classes differ from the M3 probe in how many words the host executed: `addsub_imm` 56,664 here against 56,106 on the M3 (558 more, all "emulator unimplemented"), and `dp_2source` 19,202 against 18,774 (428 more, all "emulator unimplemented", in 3 classes). The Linux runner's CPU executes words the M3 reported as undefined, and the interpreter does not decode them. They look like Memory Tagging Extension encodings (ADDG/SUBG, SUBP/IRG/GMI), an identification from the encodings alone, not from a disassembler. They are not compared and carry no evidence either way.
- `dp_3source` reports 1,162 unimplemented words here, the same as the M3: `SMULH`/`UMULH` with Ra=6, a should-be-one field (see `INTEGER_CLASSES.md`). That is not the same cause as the two bullets above.
- Per-class one-sided 95% bounds (3 / executed words) are weak for the small classes, for example `extract` at about 6e-4.
- The runs were triggered by an AI agent, not by an independent party, from a PR branch rather than from `main`. The per-run logs are Actions logs in the ounce-core repository and may expire; the counts above are copied from them.
