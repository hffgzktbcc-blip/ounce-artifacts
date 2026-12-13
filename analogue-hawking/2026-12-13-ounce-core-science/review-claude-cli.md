VERDICT: Every engine gives the same output, so the emulator check holds, but the horizon evidence is still only a lead: the metric takes the single most extreme value of a noisy 200-sample map, it lands about 80× deeper than the documented Hawking ridge, at the wrong place, and the "~17×" ratio exists only in a council note I could not check against an output file.

# Hawking TWA science check: independent review (2026-12-13, read-only)

I ran nothing. Everything below comes from reading the files.

## 1. What the horizon-ridge evidence supports

**The -3e-5 threshold tells horizon and no-horizon cases apart: no.** That number is the ridge amplitude reported by the reference run (`hawking_tw.py` docstring: "about -3.6e-5 … at rho ~1.0-1.6", 2000 samples). There it was a *mean of G over many pairs in each rho bin*. The science scripts compare it to something different: the *single most negative* entry of a whole sub×super block of G (about 64×64 ≈ 4,000 pairs), from only 200 samples. That is an extreme-value statistic, so it scales with sampling noise. Rough scale: the reference figure code says per-pixel noise is about 2e-5 at 2000 samples. At 200 samples that becomes about 6e-5. The minimum of about 4,000 such values falls near 3.5–4σ, roughly -2e-4. That is exactly where both controls land (-2.5e-4, -1.8e-4). The controls look like pure noise extremes. Any threshold of -3e-5 on this statistic will pass almost any run.

**The horizon value -2.82e-3 is real but probably not the Hawking ridge.**
- It is about 80× larger than the documented ridge amplitude.
- It sits at rho = 0.977. That is at the very edge of the predicted 1.0–1.6 window (strictly just outside), and is a single pixel.
- Two more likely sources:
  - (a) The quench transient from the cut at x=0. In the horizon case g jumps by a factor of 16 (c² from 1 to 0.0625). In the c_R=0.8 control the jump is only 1.56×, so the transient is not matched.
  - (b) The periodic box. Its second interface at x=±L/2 (supersonic back to subsonic, white-hole-like) puts sub-side cells next to super-side cells across the wrap. The reference code itself warns that "pairs across the periodic wrap set a far larger scale".
- A third factor makes the comparison unfair: the super side has a lower sound speed in the horizon case (0.25 vs 0.8/1.0). Lower c means larger relative density fluctuations, so the noise floor of min-G is not the same in horizon and control runs.

The ratio "horizon/control ≥ 5×" therefore partly measures "smaller c_R and a bigger step give bigger extremes", not "pair correlation on the Hawking ray".

**The ratio test (5×, seed 105, observed ~17×).**
- It is a lead, and a slightly better one than seed 5, because the seeds were fresh.
- It is one realisation per case, it reuses the same flawed statistic, and it has no error bar.
- Wording needs correcting. The script's own docstring says the 5× margin was chosen *after* seeing the seed-5 ratios (11×, 16×). It was fixed before *this* run, but it was not chosen blind.
- I found no output file for the ratio test among the files given. The 17× is reported only in council note 0003, so in this review it is not checked.

**What a proper pre-registered prediction with a tolerance would look like.** Write it down, hash it and commit it before any run:
- **Statistic:** the reference `analyse_case` window statistic R = mean G(in rho window) − mean G(outside). Use:
  - |x| between 8 and 40, with wrap pairs excluded;
  - nbar corrected for the Wigner shift;
  - the rho window taken from `pair_kinematics` (dispersion-predicted, about 1.0–1.6), not chosen from the data;
  - bootstrap errors over trajectories.
- **Prediction for the horizon case:** R < 0, with |R|/σ ≥ 3. The ridge peak (argmax|A(rho)|) lies in [rho_min − 0.1, rho_max + 0.1] of the kinematic window. Amplitude -3.6e-5 ± 50% (that is, -1.8e-5 to -5.4e-5) at t=100–150 and 2000 samples.
- **Prediction for both controls:** |R| < 2σ, and |A(rho)| < 1e-5 in every bin.
- **Growth:** the ridge length grows from t=75 to t=150 at roughly (c_L − v)·t.
- **Seeds:** at least 5 independent seed families, fixed in advance. The rule must hold in at least 4 of 5. Report every seed, including failures.
- **Failure is failure:** if a control crosses or the peak is outside the window, the verdict is FAIL, not "inconclusive".

## 2. Problems in the scripts and statistics

1. **Wrong estimator for the claim.**
   - `G_subsup.min()` over all sub×sup pairs is an extreme-value statistic.
   - It includes adjacent cells at x≈0 and wrap pairs at x≈±L/2.
   - It does not bin by rho, and the reported rho is just wherever the noise minimum happened to fall.
   - It differs from the reference `ridge_profile` and `analyse_case`, which the docstring claims to reproduce.
2. **Threshold mismatch.** -3e-5 is a bin-mean amplitude from 2000 samples. It is applied to a single-pixel minimum from 200 samples. The original science check's PASS was guaranteed whatever the physics.
3. **Wigner shift not removed from nbar.** The science scripts use `dens.mean(0)`. The reference uses `mean − 1/(2dx)`. The effect is about 0.1% at n=1000, so it is harmless here but is an unexplained divergence.
4. **Control design.**
   - The controls differ from the horizon case in step size and super-side c, not only in "horizon or not". A matched control is missing: same g ratio at the cut, but v below c_R. This would need a different v or c_L.
   - Wrap pairs are not excluded.
5. **Seed handling.**
   - All three cases use the same `SeedSequence(seed)`: 5 in the controlled run, 105 in the ratio test. That gives common random numbers. This is fine for a paired comparison, but the three cases are not independent samples, and the docstring does not mention it.
   - In both science scripts, the horizon run reuses seed 5 and the same config as the comp=True phase check, so it is an exact recomputation, not new evidence.
   - Only one seed family per test.
6. **Sample sizes.**
   - 200 trajectories against 2000 in the reference, so per-pixel noise is about √10 ≈ 3.2× larger.
   - The uniform-vacuum test uses 100 trajectories against 1000. The docstring notes that TWA heating is sensitive, and the tolerance `max(4·sem, 10%)` widens as samples are cut. The worst band (1.0–2.0: 0.0973 vs 0.0779, +25%) passes only because 4·sem = 0.036. At the reference's 1000 samples this band would likely fail, roughly 2× the tolerance. This is the open "sample-cut tolerance honesty" item, and it is real.
   - The stationarity check compares n_k(50) with v_k², not with n_k(0). n_k(0) is already +3–21% above v_k² (finite-sample and lattice effects), so "stationary" is not what is tested.
7. **comp=False gating.** comp=False also passes the phase check (-0.002, -0.005 rad). So the check cannot tell whether the mean-field compensation matters, and the PASS says nothing about the compensation.
8. **Multiple testing and PASS logic.**
   - Five or six checks are combined with AND, each with an ad-hoc tolerance and no stated false-positive rate.
   - The threshold, then the 5× margin, were both set after looking at data (garden of forking paths).
   - The 5× rule with no error bar on either term is not a statistical test.
9. **Cosmetic:** the PASS/FAIL tag is missing its closing bracket (`[PASS name:`). Harmless, but grep-based tooling may trip on it.

## 3. Does the Tier-4 instruction-count difference affect the science output?

**On the evidence here: no observed effect on the science output.**
- The interpreter and Tier-3 full science runs have byte-identical text output and identical counts (617,633,394,198 instructions, 21,705 syscalls).
- The Tier-4 full science run is still live. It matches line for line through the comp=False phase check (line 13 of its log). The horizon section and its final count are not in yet, so for the full run this is **could_not_check**.
- Mean-field script: identical output and syscalls, Tier-4 +67.
- Medium script: identical output and band hashes, Tier-4 +98.
- Fresh environment: delta 0.

The delta depends on the execution path and the unpinned environment (PYTHONHASHSEED). It is an open emulator-accounting anomaly, and the report correctly refuses both labels: "fixed +67" and "telemetry only".

For the science, the differing count changes no printed number, because the printed numbers are computed from guest floating-point state, not from the instruction counter. It must not be cited as evidence either way, and the full-run Tier-4 equality is not established until that run finishes.

Separately: matching engines show that the *emulation* is consistent. They say nothing about whether the *physics* is right.

## 4. What the Hawking receipt should say

| # | Claim (as worded on receipt) | Tier | Evidence | Status |
|---|---|---|---|---|
| 1 | Bogoliubov dispersion roots solved correctly (residual 2.2e-15) | T2 | interpreter run, council note 0003 | supported (T2 only) |
| 2 | Noise-free flow stays stationary (mean-field) on interpreter, Tier-3 and Tier-4 | T2 | sci-mf files, identical output | supported |
| 3 | Uniform Bogoliubov vacuum stays within max(4·sem, 10%) of v_k² at t=50 **with 100 samples** | T2 | sci-interpreter lines 3–7 | supported with caveat: the tolerance is loose at this sample size; band 1.0–2.0 is +25%; n_k(t=0) vs n_k(t=50) is not tested |
| 4 | Condensate phase drift < 0.05 rad at t=100 | T2 | lines 10, 13 | supported, but it does not discriminate: comp=False also passes |
| 5 | "Horizon ridge below -3e-5" | — | original script | **not evidence**: both no-horizon controls also cross (-2.5e-4, -1.8e-4). Remove as a pass item. |
| 6 | Horizon case shows a much deeper single-pixel min G than the controls (11–16× at seed 5; reported ~17× at fresh seed 105 under a 5× rule fixed before that run but chosen after seed 5) | T2, single realisation each | council 0002/0003; ratio-test output not in files reviewed | **lead only**. Statistic is noise-dominated, location rho=0.977 is at or just outside the predicted window, amplitude is ~80× the documented ridge, controls not matched for step size. Ratio-test output: could_not_check. |
| 7 | Negative ridge in the dispersion-predicted rho window, absent in controls | T3 needed | reference run 2026-12-02 (2000 samples, one seed, archived) | prior single-seed numerical result. Not reproduced by this check, because the estimator differs. |
| 8 | Robustness across seeds, resolution (N, dt), box size and wrap exclusion | T3 | none | could_not_check |
| 9 | Native AArch64 reference matches | T4 (independent machine) | council 0002: ounce-act ARM64 VM, same PASS lines, norm drift 5.9e-13 vs 5.8e-13 | partial. Only the PASS lines and drift were compared, not full numeric output. Needs a numeric diff. |
| 10 | Pre-registered prediction (Section 1 design) confirmed on unseen seeds | T5 | none | could_not_check, not yet run |
| 11 | Tier-4 runs this physics script identically | T2 (emulator) | interpreter = Tier-3 identical; Tier-4 identical so far, run incomplete | partial / could_not_check for the full run. Instruction-count delta is an open anomaly, with no guest-visible effect observed. |
| 12 | Scope | — | — | A numerical model check of a lattice TWA GPE. It is not a demonstration of Hawking radiation in any physical system, and not a precision test of the dispersion relation. |

Receipt summary line (suggested): *"Emulator reproduces the TWA science script identically on interpreter and Tier-3, with Tier-4 matching so far (full run pending). Self-consistency checks pass at reduced sample sizes. The horizon-correlation signal is a lead, not established: the current ridge statistic does not reject noise, and a properly pre-registered, multi-seed test with matched controls is still to be done."*
