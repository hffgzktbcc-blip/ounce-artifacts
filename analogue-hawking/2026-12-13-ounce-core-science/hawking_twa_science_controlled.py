#!/usr/bin/env python3
"""Science check with the missing no-horizon controls.

Copy of hawking_twa_science.py (unmodified original) with section 3 fixed:
the horizon ridge is only accepted when the horizon case crosses the
threshold AND both no-horizon controls stay above it. Pre-registered rule,
written before the run:

  horizon PASS  <=>  minG[horizon] < -3e-5
  control PASS  <=>  minG[control_step] >= -3e-5 and minG[control_uniform] >= -3e-5

If the controls cross too, the horizon metric is indistinguishable from
noise and the combined verdict is FAIL (not "inconclusive-green").
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hawking_tw as h
import numpy as np


def run_case_fast(cfg, ns, seed, noise=True, wigner=True, shift_comp=True, label=""):
    """Run simulate() directly without multiprocessing, fewer samples for speed."""
    batch = min(100, ns)
    nb = max(1, ns // batch)
    seeds = np.random.SeedSequence(seed).spawn(nb)
    jobs = [(cfg, s, batch, noise, wigner, shift_comp) for s in seeds]
    parts = []
    for i, job in enumerate(jobs):
        r = h.simulate(job)
        parts.append(r)
        print(f"  [{label}] batch {i + 1}/{nb} done", flush=True)
    tot = batch * nb
    return dict(dens=np.concatenate([p["dens"] for p in parts], axis=1),
                nk=sum(p["nk_sum"] for p in parts) / tot,
                phi=sum(p["phi_sum"] for p in parts) / tot,
                norm=np.concatenate([p["norm"] for p in parts], axis=1),
                band=np.concatenate([p["band"] for p in parts], axis=1),
                times=parts[0]["times"], ns=tot)


def ridge_metric(cfg, r, xs):
    """Same G estimator as the original section 3."""
    block = cfg.get("block", 1)
    sub_blocks = np.where(xs[::block] < 0)[0]
    sup_blocks = np.where(xs[::block] > 0)[0]
    dens = r["dens"][-1]
    n_mean = dens.mean(axis=0)
    G = np.cov(dens.T) / (n_mean[:, None] * n_mean[None, :])
    G_subsup = G[np.ix_(sub_blocks, sup_blocks)]
    min_val = G_subsup.min()
    min_i, min_j = np.unravel_index(np.argmin(G_subsup), G_subsup.shape)
    ridge_rho = abs(xs[sup_blocks[min_j] * block] / abs(xs[sub_blocks[min_i] * block]))
    return min_val, ridge_rho


def main():
    ok_all = True

    def check(name, ok, detail):
        nonlocal ok_all
        ok_all &= bool(ok)
        print(f"[{'PASS' if ok else 'FAIL'} {name}: {detail}", flush=True)

    # 1. Uniform vacuum vs Bogoliubov (smaller sample for speed)
    bands = [(0.2, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 4.0)]
    cu = h.make_cfg(cR=1.0, tmax=50.0, nsnap=2, bands=bands)
    ns = 100  # smaller than native's 1000 for emulator speed
    r = run_case_fast(cu, ns, 11, noise=True, wigner=True, label="uniform")
    x, k, _, _ = h.setup(cu)
    _, vk = h.bog_uv(k, cu["cL"])
    worst = 0.0
    print("   |k| band     n_k(t=0)  n_k(t=50)  v_k^2 (Bogoliubov)  sem(t=50)")
    for bi, (lo, hi) in enumerate(bands):
        m = (np.abs(k) >= lo) & (np.abs(k) < hi)
        th = (vk[m] ** 2).mean()
        n0, n1 = r["nk"][0][m].mean() - 0.5, r["nk"][-1][m].mean() - 0.5
        se = r["band"][-1][:, bi].std(ddof=1) / np.sqrt(ns)
        worst = max(worst, abs(n1 - th) / max(4 * se, 0.10 * th))
        print(f"   [{lo:.1f},{hi:.1f})   {n0:9.4f}  {n1:9.4f}   {th:9.4f}          {se:.4f}")
    drift = np.abs(r["norm"][-1] / r["norm"][0] - 1).max()
    check("uniform vacuum stationary", worst < 1.0,
          f"worst deviation = {worst:.2f} x tolerance (<1 passes); norm drift {drift:.1e}")

    # 2. Condensate phase across step
    ch = h.make_cfg(tmax=100.0, nsnap=2)
    xs, _, _, _ = h.setup(ch)
    for comp in (True, False):
        r = run_case_fast(ch, 200, 5, shift_comp=comp, label=f"step comp={comp}")
        ph = r["phi"][-1] / 200
        a = lambda m: np.angle(ph[m].mean())
        dL, dR = a((xs < -20) & (xs > -100)), a((xs > 20) & (xs < 100))
        check(f"condensate phase comp={comp}", abs(dL) < 0.05 and abs(dR) < 0.05,
              f"phase left {dL:+.3f}, right {dR:+.3f} rad at t=100")

    # 3. Horizon ridge WITH no-horizon controls (pre-registered rule, see docstring)
    cases = {
        "horizon": ch,                                              # cR=0.25 < v: horizon
        "control_step": h.make_cfg(cR=0.8, tmax=100.0, nsnap=2),     # subsonic both sides, same g step
        "control_uniform": h.make_cfg(cR=1.0, tmax=100.0, nsnap=2),  # no step at all
    }
    minG = {}
    for name, cfg in cases.items():
        r = run_case_fast(cfg, 200, 5, label=name)
        cxs, _, _, _ = h.setup(cfg)
        mv, rr = ridge_metric(cfg, r, cxs)
        minG[name] = mv
        print(f"   [{name}] min G = {mv:.3e} at rho = {rr:.3f}")
    check("horizon ridge below -3e-5", minG["horizon"] < -3e-5,
          f"horizon min G = {minG['horizon']:.3e}")
    check("no-horizon controls stay above -3e-5",
          minG["control_step"] >= -3e-5 and minG["control_uniform"] >= -3e-5,
          f"control_step {minG['control_step']:.3e}, control_uniform {minG['control_uniform']:.3e}")

    print(f"SCIENCE CHECK {'PASSED' if ok_all else 'FAILED'}")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
