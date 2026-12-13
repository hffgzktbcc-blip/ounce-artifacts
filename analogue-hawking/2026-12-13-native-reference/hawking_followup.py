#!/usr/bin/env python3
"""Follow-up checks on the analogue-Hawking science script. Run from the folder holding hawking_tw.py.

Seed list and the ridge rule are fixed here, before the run:
  seeds 201..210, one per case; horizon "5x" holds for a seed iff
  |minG horizon| >= 5 * |minG| of BOTH no-horizon controls. Every seed is printed.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hawking_tw as h

BANDS = [(0.2, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 4.0)]


def sim(cfg, seed, ns):
    seeds = np.random.SeedSequence(seed).spawn(max(1, ns // 100))
    return [h.simulate((cfg, s, 100, True, True, True)) for s in seeds]


def uniform(ns):
    cu = h.make_cfg(cR=1.0, tmax=50.0, nsnap=2, bands=BANDS)
    parts = sim(cu, 11, ns)
    band = np.concatenate([p["band"] for p in parts], axis=1)
    nk = sum(p["nk_sum"] for p in parts) / ns
    _, k, _, _ = h.setup(cu)
    _, vk = h.bog_uv(k, cu["cL"])
    print(f"== uniform vacuum, ns={ns}")
    worst = 0.0
    for bi, (lo, hi) in enumerate(BANDS):
        m = (np.abs(k) >= lo) & (np.abs(k) < hi)
        th = (vk[m] ** 2).mean()
        n0, n1 = nk[0][m].mean() - 0.5, nk[-1][m].mean() - 0.5
        se = band[-1][:, bi].std(ddof=1) / np.sqrt(ns)
        tol = max(4 * se, 0.10 * th)
        worst = max(worst, abs(n1 - th) / tol)
        d = band[-1][:, bi] - band[0][:, bi]
        dse = d.std(ddof=1) / np.sqrt(ns)
        print(f"  [{lo},{hi}) theory {th:.4f} n0 {n0:.4f} n50 {n1:.4f} "
              f"| n50-n0 {n1 - n0:+.4f} paired_sem {dse:.4f} ({(n1 - n0) / dse:+.1f} sigma) "
              f"| tol {tol:.4f} = {100 * tol / th:.0f}% of theory ({'4sem' if 4 * se > 0.10 * th else '10%'}) "
              f"| (n50-theory)/sem {(n1 - th) / se:+.1f} | zero particles would {'PASS' if th / tol < 1 else 'FAIL'}")
    print(f"  worst = {worst:.2f} x tolerance", flush=True)


def min_g(cfg, seed):
    parts = sim(cfg, seed, 200)
    dens = np.concatenate([p["dens"] for p in parts], axis=1)[-1]
    xs, _, _, _ = h.setup(cfg)
    b = cfg.get("block", 1)
    mean = dens.mean(axis=0)
    g = np.cov(dens.T) / (mean[:, None] * mean[None, :])
    sub, sup = np.where(xs[::b] < 0)[0], np.where(xs[::b] > 0)[0]
    gs = g[np.ix_(sub, sup)]
    i, j = np.unravel_index(np.argmin(gs), gs.shape)
    return gs.min(), abs(xs[sup[j] * b] / abs(xs[sub[i] * b]))


uniform(100)
uniform(1000)
print("== ridge metric, seeds 201..210, ns=200")
cases = {"horizon": h.make_cfg(tmax=100.0, nsnap=2),
         "step": h.make_cfg(cR=0.8, tmax=100.0, nsnap=2),
         "uniform": h.make_cfg(cR=1.0, tmax=100.0, nsnap=2)}
held, ratios, rhos = 0, [], []
for seed in range(201, 211):
    r = {name: min_g(cfg, seed) for name, cfg in cases.items()}
    ratio = abs(r["horizon"][0]) / max(abs(r["step"][0]), abs(r["uniform"][0]))
    held += ratio >= 5
    ratios.append(ratio)
    rhos.append(r["horizon"][1])
    print(f"  seed {seed}: " + ", ".join(f"{n} {v:.3e} @ rho {rho:.3f}" for n, (v, rho) in r.items())
          + f", ratio {ratio:.1f}x", flush=True)
print(f"  5x held on {held}/10 seeds; ratio min {min(ratios):.1f} median {np.median(ratios):.1f} max {max(ratios):.1f}; "
      f"horizon rho {min(rhos):.3f}..{max(rhos):.3f}; rho inside 1.0..1.6 on {sum(1.0 <= x <= 1.6 for x in rhos)}/10")
