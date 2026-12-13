#!/usr/bin/env python3
"""Fresh-seed horizon-vs-control ratio test, rule pre-registered before running.

Rule (written before this run, seed 105, never used before):
  PASS  <=>  minG[horizon] < -3e-5
        AND |minG[horizon]| >= 5 * |minG[control_step]|
        AND |minG[horizon]| >= 5 * |minG[control_uniform]|

Honesty note: the 5x margin was chosen after seeing the seed-5 magnitudes
(11x and 16x). It is a conservative margin, and this run uses fresh seeds,
so the outcome is not a reuse of the numbers that suggested it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hawking_tw as h
import numpy as np

SEED = 105
NS = 200


def run(cfg, label):
    batch = min(100, NS)
    nb = max(1, NS // batch)
    seeds = np.random.SeedSequence(SEED).spawn(nb)
    parts = [h.simulate((cfg, s, batch, True, True, True)) for s in seeds]
    print(f"  [{label}] done", flush=True)
    return np.concatenate([p["dens"] for p in parts], axis=1)[-1]


def metric(cfg, dens):
    xs, _, _, _ = h.setup(cfg)
    block = cfg.get("block", 1)
    sub = np.where(xs[::block] < 0)[0]
    sup = np.where(xs[::block] > 0)[0]
    n_mean = dens.mean(axis=0)
    G = np.cov(dens.T) / (n_mean[:, None] * n_mean[None, :])
    Gs = G[np.ix_(sub, sup)]
    mv = Gs.min()
    i, j = np.unravel_index(np.argmin(Gs), Gs.shape)
    rho = abs(xs[sup[j] * block] / abs(xs[sub[i] * block]))
    return mv, rho


cases = {
    "horizon": h.make_cfg(tmax=100.0, nsnap=2),
    "control_step": h.make_cfg(cR=0.8, tmax=100.0, nsnap=2),
    "control_uniform": h.make_cfg(cR=1.0, tmax=100.0, nsnap=2),
}
minG = {}
for name, cfg in cases.items():
    mv, rho = metric(cfg, run(cfg, name))
    minG[name] = mv
    print(f"  [{name}] min G = {mv:.3e} at rho = {rho:.3f}", flush=True)

ok = (minG["horizon"] < -3e-5
      and abs(minG["horizon"]) >= 5 * abs(minG["control_step"])
      and abs(minG["horizon"]) >= 5 * abs(minG["control_uniform"]))
print(f"[{'PASS' if ok else 'FAIL'} horizon vs no-horizon controls (fresh seed {SEED}, 5x rule): "
      f"horizon {minG['horizon']:.3e}, step {minG['control_step']:.3e}, uniform {minG['control_uniform']:.3e}")
sys.exit(0 if ok else 1)
