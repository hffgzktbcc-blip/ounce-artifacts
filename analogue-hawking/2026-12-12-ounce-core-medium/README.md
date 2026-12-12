# analogue-hawking 2026-12-12, ounce-core medium config (tmax=8.0, nsnap=5)

**Machine Check:** ounce-core (interpreter/tier3/tier4, one shared decoder) printed identical output on all three engines against the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (docker linux/arm64), live 2026-12-12, medium config (N=512, 8 trajectories, t=8, nsnap=5).

**Science Check:** Not re-checked here under the emulator. The 2 Dec run (x86-64, outside ounce-core, recorded: analogue-hawking/2026-12-02) compared the model with Bogoliubov theory and dispersion kinematics. It checks the model and numerics only, not real black holes. Note: a native macOS run (numpy 2.0.2/scipy 1.13.1) produces different floating-point digests than the Ubuntu 24.04 reference (numpy 1.26.4/scipy 1.11.4) — expected, not an emulator bug.

## Files

`out_interpreter.txt`, `out_tier3.txt`, `out_tier4.txt` (stdout only, one file per engine), `tier4-report.json` (ounce.run.v1 JSON with insns_native/insns_fallback breakdown), `commands.txt`, `versions.txt`, `MANIFEST.txt`.

## Result

`cmp out_interpreter.txt out_tier3.txt` and `cmp out_interpreter.txt out_tier4.txt` both exit 0 — all three engines agree byte-for-byte.

Instruction counts:
- Interpreter: 5,594,439,710 instructions, 17,803 syscalls
- Tier-3: 5,594,439,710 instructions, 17,803 syscalls
- Tier-4: 5,594,439,808 instructions (+98 vs interpreter, +0.0000018%), 17,803 syscalls
  - Native: 5,019,759,478 instructions
  - Fallback: 574,680,330 instructions

Noise-free stationarity residual: 3.715e-13 (mark: below 1e-10).

Tier-4 instruction divergence vs interpreter: 98 instructions (vs 67 on the small config). Not a correctness bug — all outputs identical — but worth understanding if precise instruction counting matters.

`hawking_tw.py` and `hawking_twa_medium.py` are not copied here: they are unchanged, in ounce-core `tools/analogue-hawking/` and `/tmp/` respectively.
