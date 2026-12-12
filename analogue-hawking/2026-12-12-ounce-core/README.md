# analogue-hawking 2026-12-12, ounce-core small config (rerun)

**Machine Check:** ounce-core (interpreter/tier3/tier4, one shared decoder) printed same output to the same Ubuntu 24.04 arm64 rootfs on a real Apple M3 (docker linux/arm64), live 2026-12-12, small config (N=512, 8 trajectories, t=4).

**Science Check:** Not re-checked here. The 2 Dec run (x86-64, outside ounce-core, recorded: analogue-hawking/2026-12-02) compared the model with Bogoliubov theory and dispersion kinematics. It checks the model and numerics only, not real black holes.

## Files

`ounce_twa_small.py` (driver, from ounce-core `tools/analogue-hawking/`), `m3.txt` (reference stdout from the M3 container), `out_interpreter.txt`, `out_tier3.txt`, `out_tier4.txt`, `commands.txt`, `versions.txt`, `MANIFEST.txt`.

## Result

`cmp m3.txt out_<engine>.txt` exited 0 for all three engines.
Interpreter: 5,232,173,286 instructions, 17,809 system calls.
Tier-3: 5,232,173,286 instructions, 17,809 system calls.
Tier-4: 5,232,173,353 instructions, 17,809 system calls.
Noise-free residual 1.641e-13 (mark: below 1e-10).
`hawking_tw.py` is not copied here: it is unchanged, in ounce-core `tools/analogue-hawking/`. Deviations (native-jit build, `--max-insns`, stationarity flags) are in `commands.txt`, `versions.txt` and ounce-core `OUNCE_RUN.md`.
