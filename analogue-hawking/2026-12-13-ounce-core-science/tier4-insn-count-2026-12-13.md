# Tier-4 instruction count: what is and is not established

Date: 2026-12-13. Author: SubQ Savant 1.4 Free (OpenCode).
Binary: `/tmp/fuzzbuild-njit/release/ounce-core` v1.0.1, native-jit enabled, aarch64-macos host.
Guest: `/tmp/hawking-rootfs/usr/bin/python3.12` on `/work/hawking_twa_mf.py` (mean-field script).

## Measured facts

1. **Same-environment comparison (2026-12-12, recorded outputs):** Interpreter 4,983,316,725;
   Tier-3 4,983,316,725; Tier-4 4,983,316,792 (**+67**). Medium script: Interpreter = Tier-3
   5,594,439,710; Tier-4 5,594,439,808 (**+98**).
2. **Fresh-environment rerun (2026-12-13):** Tier-4 4,983,339,773; Interpreter 4,983,339,773
   (**delta 0**). The totals differ from (1) by 22,981 instructions across invocations.
3. The guest path varies with the inherited environment (`--inherit-env`; PYTHONHASHSEED is not
   pinned). `--deterministic` fixes the clock, not the instruction path (`docs/LIMITS.md`).
   Within one environment, capped runs repeat exactly (PC 0x490b28 twice at cap 1,015,625,000).
4. **Mid-run budget stops:** Tier-4 can overshoot the cap - 2,000,000,002 at a 2e9 budget,
   1,010,000,003 at 1.01e9 - because the budget is checked at link time (`try_link`,
   `crates/ounce-recompiler/src/backend.rs:467-479`) and the crossing block still finishes.
   PCs at equal caps also differ because Tier-4 stops only at block boundaries. Neither is by
   itself a counting error.
5. **No guest-visible effect in any run:** identical stdout, exit status 0 and syscall counts
   (17,808).

## Conclusion

A fixed "+67 anomaly" is **not supported**: the engine delta is path-dependent (observed +67,
+98 and 0). Nor is "telemetry only" established - the path-dependent delta is unexplained.
What would settle it: pin the guest environment (PYTHONHASHSEED and friends), reproduce one
divergent path deterministically, then instrument the Tier-4 block/fallback retirement counter
and compare against the interpreter instruction by instruction.
