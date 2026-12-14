# Hawking truncated-Wigner combined science check under the ounce-core emulator

**Machine Check + Science Check.** Runs the trWHawking model (analogue gravity,
truncated-Wigner BEC) against its known limits: Bogoliubov vacuum, stationary
mean-field, condensate phase across the step, horizon density ridge.

## Results — all three engines, byte-identical output

| Engine | insns | syscalls | exit | Result |
|--------|-------|----------|------|--------|
| Interpreter | 617,633,394,198 | 21,705 | 0 | PASS |
| Tier-3 | 617,633,394,198 | 21,705 | 0 | PASS |
| Tier-4 (run 1) | 617,633,394,272 | 21,705 | 0 | PASS |
| Tier-4 (run 2, --report-json) | 617,632,753,130 | 21,704 | 0 | PASS |

All six claims reproduce Bogoliubov theory within tolerance. Output is byte-identical
across all engines. Tier-4 instruction counts vary between runs (+74 vs −641,068 vs
interpreter) — a telemetry/counting issue, not a correctness bug.

## Horizon caveat

The horizon threshold (−3e-5) is **not discriminating** — both no-horizon controls
cross it. The ridge (−2.82e-03) is ~11× deeper than controls: a lead, not evidence
of Hawking emission.

## Files

- `receipt.md` — full honest receipt (see ounce-core docs/verify/analogue-hawking/)
- `MANIFEST.txt` — SHA-256 checksums
- `commands.txt` — commands used
- `versions.txt` — environment versions

## ounce-core link

Receipt: `docs/verify/analogue-hawking/hawking-emulator-receipt-20261212.md`
PR: #1401 (Tier-4 non-determinism documentation)
