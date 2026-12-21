# Decode Oracle 1M Sweep (2026-12-06)

Compares the ounce-core A64 decoder with the independent oracle `exarmo-aarch64 0.4.0`. Tier A: does each decoder accept the word. Tier B: mnemonic family, registers, immediates and flag-setting on words both accept, for the variant families the tool models; every other variant is counted as unchecked, never as passed. This checks decoder agreement with one oracle on these inputs. It is not a proof of decoder correctness.

- **`ounce-core` branch / commit:** `v1.1/decode-oracle` / `a04a8e5029a33e304f00832eabc0777d77b8a127`
- **Seed:** `20261206` (splitmix64, 1,000,000 random words)
- **Host:** Apple M3, Darwin 25.6.0 arm64, `rustc 1.98.0 (88d9e12ae 2026-08-18)`, `cargo 1.98.0`
- **Reproduction:** the sweep was run twice (the 2026-12-06 original and a rerun on this commit); the two JSON files are byte-identical.

Build and command, run from the `ounce-core` repository root:

```
cd tools/decode-oracle && cargo build --release --locked && cd ../..
./tools/decode-oracle/target/release/decode-oracle --sweep --seed 20261206 --count 1000000 \
  --elf tests/linux-elf/bin/*.elf --out decode-oracle-1m-20261206.json
```

The 19 ELFs are every `tests/linux-elf/bin/*.elf` at that commit. Exit status 0 (`"failed": false`).

- **Rerun (from the `ounce-core` root at `a04a8e5029a33e304f00832eabc0777d77b8a127`):** `sh -c 'cd tools/decode-oracle && cargo build --release --locked && cd ../.. && ./tools/decode-oracle/target/release/decode-oracle --sweep --seed 20261206 --count 1000000 --elf tests/linux-elf/bin/*.elf --out decode-oracle-1m-20261206.json'`

## Random words (1,000,000)

| Tier A bucket | Words |
|---|---|
| `BOTH_OK` | 286,943 |
| `BOTH_UNDEF` | 596,084 |
| `ORACLE_OK_OUNCE_UNDEF` | 102,120 |
| `OUNCE_OK_ORACLE_UNDEF` | 0 (bucket absent) |
| `EXCLUDED_ORACLE_UNPREDICTABLE` | 14,853 |

Tier B on the 286,943 `BOTH_OK` words: `PASS` 206,571; `INTENTIONAL_HINT_NOP` 5,150 (`prfm`/`prfum` decoded as `Nop`); `UNCHECKED` 75,222 (variants outside the modelled families; per-variant counts are in the JSON). **0 Tier B mismatches** (no mismatch or hard-fail groups, in the random words or in any ELF).

## ELFs (19)

0 Tier B mismatches in all 19. Per-ELF counts are under `elf` in `decode-oracle-1m-20261206.json`.

## Files

- `decode-oracle-1m-20261206.json`: full tool report
- `MANIFEST.txt`: sha256 of every file here
