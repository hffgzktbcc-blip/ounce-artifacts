VERDICT: The horizon-ridge metric is a lead, not evidence; the -3e-5 threshold is non-discriminating (both controls cross it); the fresh-seed 5x ratio test (~17x observed) is a single-seed post-hoc check; Tier-4 instruction deltas are path-dependent and do not affect science outputs; receipt must tier claims honestly with no "proof" language.

---

## 1. What the horizon-ridge evidence actually supports

**The -3e-5 threshold is not a discriminating test.** The controlled run (seed 5, ns=200) showed:
- horizon: min G = -2.823e-03 at rho = 0.977
- control_step (cR=0.8, subsonic both sides): min G = -2.499e-04 at rho = 0.992
- control_uniform (cR=1.0, no step): min G = -1.762e-04 at rho = 0.603

Both no-horizon controls cross the -3e-5 threshold by factors of ~8x and ~6x respectively. The original science script (`hawking_twa_science.py`) had **no controls at all** — it reported the horizon PASS in isolation. The controlled script added the pre-registered rule: horizon PASS only counts if controls stay above threshold. That combined verdict is **FAIL**.

**The 11x / 16x depth ratios are a lead.** The horizon min G is ~11x deeper than control_step and ~16x deeper than control_uniform. The fresh-seed ratio test (seed 105, never used before, ns=200) pre-registered a 5x margin (chosen *after* seeing the seed-5 magnitudes) and observed ~17x. This is honest **only because the seed is fresh**, but:
- The 5x margin was post-hoc (admitted in the script: "chosen after seeing the seed-5 magnitudes")
- Only **one** fresh seed was tested
- No uncertainty quantification on the ratio

**What a pre-registered prediction with tolerance would look like:**
- A specific quantitative prediction for minG[horizon] (e.g., "minG = -3.0e-3 ± 0.5e-3") derived from theory/simulation *before* any emulator run
- A pre-registered ratio threshold (e.g., "|minG[horizon]| > 10 × max(|minG[controls]|)") fixed *before* seeing any control data
- Multiple independent seeds (n ≥ 10) to estimate sampling variability of the ratio
- A tolerance on the ridge location (rho) matching the kinematic prediction (hydrodynamic ray rho = 1.60, dispersion window 1.0–1.6)
- The current "PASS at -3e-5" is none of these — it is an arbitrary threshold that the controls violate.

**Bottom line:** The ridge exists in the simulation output and is deeper with a horizon than without. That is a **lead** (T3 robustness tier at best, single-seed). It is not evidence of analogue Hawking radiation (which would require T4 independent data or T5 prospective validation).

---

## 2. Problems in the science scripts and their statistics

### Ridge metric estimator (`ridge_metric` / `metric` functions)
- **Inconsistent Wigner shift subtraction:** The full analysis (`analyse_case` in `hawking_tw.py`) subtracts `1/(2*dx)` from the mean density for the Wigner shift: `nbar = d.mean(0) - 1 / (2 * dx)`. The science scripts (`hawking_twa_science.py`, `hawking_twa_science_controlled.py`, `hawking_ratio_test.py`) use raw `n_mean = dens.mean(axis=0)` **without** this subtraction. This biases `G` upward (less negative) by a small but non-zero amount. The sign of the bias depends on the local density; since all three cases use the same density profile shape, the *relative* comparison may be less affected, but the absolute minG values are not directly comparable to the full analysis.
- **Covariance on blocked data:** `G = np.cov(dens.T) / (n_mean[:, None] * n_mean[None, :])` computes the sample covariance across `ns` trajectories for each pair of blocked spatial cells. With `ns=200` and `Nb=256` (block=2, N=512), the covariance matrix is 256×256 estimated from 200 samples — **rank-deficient** (200 < 256). The minimum eigenvalue is zero; `np.cov` returns a singular matrix. The minimum of a singular normalized covariance is not a well-behaved statistic; its sampling distribution has heavy tails. The full run uses `ns=2000` (rank-sufficient).
- **No uncertainty on minG:** The scripts report a point estimate `min_val` with no standard error, no bootstrap, no jackknife. The "PASS/FAIL" is on a raw number.

### Control design
- **Original script had zero controls.** The controlled script adds two: `control_step` (cR=0.8, same g-step, subsonic both sides) and `control_uniform` (cR=1.0, no step). Both share the same quench cut at x=0 (the initial state is the Bogoliubov vacuum of each homogeneous half, not the exact in-vacuum). This is correct — the controls share the quench transient. However, `control_step` has a weaker cut (cR=0.8 vs cL=1.0) while `control_uniform` has no cut. The fact that both cross -3e-5 means the threshold is contaminated by the quench/transient, not by the horizon.
- **Same seed for all three cases:** `run_case_fast(cfg, 200, 5, ...)` uses seed=5 for horizon, control_step, and control_uniform. This induces correlation across the three minG estimates (same noise realisations up to the g-difference). The fresh-seed test (seed 105) avoids this but only for one seed.

### Seed handling
- `np.random.SeedSequence(seed).spawn(nb)` is correct for splitting a seed into independent batch streams.
- However, the **same base seed (5)** is used for all three cases in the controlled script. Different cases should use different base seeds (or a SeedSequence spawn per case) to ensure independence.

### "PASS" threshold logic
- The -3e-5 threshold appears nowhere in the main simulator (`hawking_tw.py`). It was introduced in the fast science script with no justification other than "expect ~1.0-1.6" for rho. The full analysis uses a **window statistic** (mean G in predicted rho window minus mean G outside) with bootstrap errors, and reports a 3.1 sigma result for the window — not a threshold on minG.
- The 5x ratio in `hawking_ratio_test.py` was explicitly chosen *after* seeing the seed-5 magnitudes (11x and 16x). The comment admits this: "the 5x margin was chosen after seeing the seed-5 magnitudes... It is a conservative margin, and this run uses fresh seeds, so the outcome is not a reuse of the numbers that suggested it." This is **post-hoc threshold selection** — honest only because the test seed is fresh, but the margin itself is data-derived.

### Multiple testing
- Four k-bands tested in vacuum stationarity, two phase checks (comp=True/False), one ridge check. No correction (Bonferroni, FDR, or pre-registration of a single primary endpoint).
- The controlled script adds two control checks. The ratio test adds two ratio checks. All are treated as independent PASS/FAIL.

### Sample sizes
- `ns=100` for vacuum (full run: 1000), `ns=200` for horizon/controls (full run: 2000). The fast scripts are explicitly for emulator speed. The covariance estimator with `ns=200`, `Nb=256` is rank-deficient (see above). The reported numbers are **not reliable estimates** of the true minG — they are noisy realisations from an undersampled covariance.

---

## 3. Does the Tier-4 vs interpreter instruction-count difference affect the science output?

**No.** The evidence is clear:
- **Every engine printed identical output** (stdout, exit status 0, syscall counts 17,808 for mean-field; 21,705 for science).
- The instruction-count delta is **path-dependent**: +67 (mean-field, 2026-12-12 env), +98 (medium script, same env), **0** (mean-field, fresh 2026-12-13 env).
- The tier4-insn-count report concludes: "A fixed '+67 anomaly' is **not supported**... Nor is 'telemetry only' established — the path-dependent delta is unexplained."
- The delta arises from Tier-4 block-boundary budget checks and environment-dependent guest paths (PYTHONHASHSEED not pinned), not from a systematic miscount or semantic difference.
- Since the guest-visible behaviour is identical, **no science claim is affected**. The instruction-count anomaly is a telemetry issue for the emulator, not a physics issue for the simulation.

---

## 4. Hawking receipt — claim by claim with evidence tiers

**Receipt culture rules applied:** Never "proof". PASS lines alone are never evidence. `could_not_check` is never green. Each claim gets a tier (T2 numerical, T3 robustness, T4 independent data, T5 prospective) and a verdict.

| # | Claim | Evidence | Tier | Verdict |
|---|-------|----------|------|---------|
| 1 | Mean-field flow is stationary (noise-free, no Wigner shift) | Interpreter, Tier-3, Tier-4 all produce identical output: max \|phi - sqrt(n)\| = 1.0e-10 after t=20 | T2 (numerical, multiple engines, same code) | **Supported** — reproducible numerical result |
| 2 | Uniform vacuum stays near Bogoliubov vacuum (n_k within max(4 SEM, 10%) of v_k^2) | Interpreter run: worst deviation = 0.54× tolerance; ns=100 (fast) vs 1000 (full) | T2 (numerical, single engine, undersampled) | **Supported with caveat** — fast-script ns=100 is rank-limited for band SEMs; full run ns=1000 needed for precision |
| 3 | Condensate phase stationary across step (compensated and uncompensated) | Interpreter: phase drift < 0.05 rad at t=100 for both comp=True/False | T2 (numerical) | **Supported** — consistent with mean-field compensation working |
| 4 | Horizon run shows a negative density-correlation ridge (min G < -3e-5) | Interpreter + Tier-4: min G = -2.823e-03 at rho = 0.977 | T2 (numerical, reproduced across engines) | **True but misleading** — the *same* threshold is crossed by no-horizon controls (see claim 5) |
| 5 | The ridge is *distinct* from no-horizon artefacts (controls stay above -3e-5) | Controlled run (seed 5): control_step min G = -2.499e-04, control_uniform = -1.762e-04 — **both cross -3e-5** | T3 (robustness check) | **FAIL** — the -3e-5 threshold does not discriminate horizon from no-horizon |
| 6 | Horizon ridge is deeper than controls by a large factor (~11–16× at seed 5, ~17× at fresh seed 105) | Seed 5: 11.3× and 16.0×. Fresh seed 105 (pre-registered 5× margin): observed ~17× | T3 (single-seed robustness) | **Lead only** — post-hoc margin, n=1 fresh seed, no uncertainty on ratio; not a pre-registered quantitative prediction |
| 7 | Ridge location (rho) matches dispersion kinematics (hydrodynamic ray rho=1.60, window 1.0–1.6) | Interpreter: ridge at rho=0.977 (min G); full analysis reports ridge profile peak in window | T3 (robustness, if full analysis reproduced) | **Not checked in fast scripts** — the fast scripts only report minG rho, not the profile; full run needed |
| 8 | Tier-4 instruction-count delta is "telemetry only" (no guest effect) | Delta is path-dependent (+67, +98, 0); identical guest output in all runs | T2 (numerical, multiple environments) | **Partly supported** — no guest effect confirmed; "telemetry only" overstates it since the delta is unexplained and path-dependent |
| 9 | Analogue Hawking radiation is demonstrated | — | T4/T5 | **Not supported** — no independent data (T4), no prospective validation (T5); the simulation shows a horizon-correlated ridge in a specific model with known limitations (quench transient, TWA heating, Bogoliubov initial state) |

### Summary for the receipt
- **T2 (numerical, reproduced):** Claims 1, 2 (with ns caveat), 3, 4, 8 (guest-effect part only)
- **T3 (robustness, limited):** Claim 6 (lead, single fresh seed, post-hoc margin); Claim 7 (not verified in fast scripts)
- **FAIL at T3:** Claim 5 (threshold non-discriminating)
- **No T4/T5:** Claim 9 (analogue Hawking radiation) — the simulation is a model check only, as stated in `hawking_tw.py` docstring: "This checks the model and numerics only; it says nothing about real black holes."

**Receipt must not say:** "The horizon ridge proves Hawking radiation", "The 5x ratio test validates the prediction", "Tier-4 instruction anomaly is explained".
**Receipt should say:** "A negative density-correlation ridge appears in the horizon case and is 11–17× deeper than in no-horizon controls (single fresh seed, post-hoc margin). The -3e-5 threshold is not discriminating. The ridge location is broadly consistent with dispersion kinematics. No independent or prospective validation exists. Emulator instruction-count differences are path-dependent but guest-invisible."