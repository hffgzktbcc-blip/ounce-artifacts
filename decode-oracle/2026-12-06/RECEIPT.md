# Receipt: decode-oracle sweep, 1,000,000 random A64 words (6 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Matched.** The sweep ran twice (the original on 2026-12-06 and a rerun on this commit) and the two JSON reports are byte-identical; exit status 0 ("failed": false). |
| **Science Check, Tier A** | **Counts recorded.** On 1,000,000 random words (splitmix64, seed 20261206): both decoders accept 286,943; both reject 596,084; the oracle accepts and ounce-core rejects 102,120; ounce-core accepts and the oracle rejects 0 (bucket absent); 14,853 excluded as oracle-unpredictable. |
| **Science Check, Tier B** | **0 mismatches.** On the 286,943 words both accept: 206,571 pass, 5,150 intentional hint-nop (prfm/prfum decoded as Nop), 75,222 unchecked; 0 mismatches. All 19 `tests/linux-elf/bin` ELFs: 0 Tier B mismatches. |

This compares the decoder with one independent oracle (exarmo-aarch64 0.4.0) on these inputs; it does not check the decoder against hardware or show that it is correct. Tier B compares mnemonic family, registers, immediates and flag-setting only for the variant families the tool models; every other variant is counted as unchecked, never as passed (RESULTS.md).

## Rerun it

- Date: 2026-12-06 (archive date; the folder records no timezone).
- Runner commit: `a04a8e5029a33e304f00832eabc0777d77b8a127` (PROVENANCE.md; branch v1.1/decode-oracle).
- Environment: Apple M3, Darwin 25.6.0 arm64; rustc and cargo 1.98.0; built with `cargo build --release --locked`.
- Command:

```
cd tools/decode-oracle && cargo build --release --locked && cd ../.. && ./tools/decode-oracle/target/release/decode-oracle --sweep --seed 20261206 --count 1000000 --elf tests/linux-elf/bin/*.elf --out decode-oracle-1m-20261206.json
```

- Output: `decode-oracle-1m-20261206.json` (the full tool report; its sha256 is in MANIFEST.txt).

## Limits of this check

- One oracle, not hardware; the oracle is itself one implementation of the A64 definition.
- Random words from the tool's own distribution, not a uniform sample of the encoding space.
- 75,222 Tier B words unchecked (variant families the tool does not model).
- One machine, one seed: the byte-identical rerun shows determinism on this setup, not portability.
