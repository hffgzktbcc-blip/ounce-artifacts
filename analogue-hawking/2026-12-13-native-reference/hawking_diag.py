#!/usr/bin/env python3
"""Diagnostics. (1) 1000-sample vacuum check over base seeds 11..15, and seed 11 again with dt halved.
(2) x positions of the deepest sub x super pixel in the horizon case, seeds 201..205."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hawking_tw as h

B = [(0.2, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 4.0)]


def sim(cfg, seed, ns):
    return [h.simulate((cfg, s, 100, True, True, True)) for s in np.random.SeedSequence(seed).spawn(ns // 100)]


base = h.make_cfg(cR=1.0, tmax=50.0, nsnap=2, bands=B)
for seed, half in [(11, False), (12, False), (13, False), (14, False), (15, False), (11, True)]:
    cfg = dict(base)
    if half:
        cfg["dt"] = base["dt"] / 2
    parts = sim(cfg, seed, 1000)
    band = np.concatenate([p["band"] for p in parts], axis=1)
    nk = sum(p["nk_sum"] for p in parts) / 1000
    _, k, _, _ = h.setup(cfg)
    _, vk = h.bog_uv(k, cfg["cL"])
    out = []
    for i, (lo, hi) in enumerate(B):
        m = (np.abs(k) >= lo) & (np.abs(k) < hi)
        th = (vk[m] ** 2).mean()
        se = band[-1][:, i].std(ddof=1) / np.sqrt(1000)
        out.append(abs(nk[-1][m].mean() - 0.5 - th) / max(4 * se, 0.10 * th))
    top = band[-1][:, 3] - band[0][:, 3]
    print(f"seed {seed} dt {cfg['dt']}: worst {max(out):.2f}x tolerance ({'PASS' if max(out) < 1 else 'FAIL'}); "
          f"top band n50-n0 {top.mean():+.4f} +- {top.std(ddof=1) / np.sqrt(1000):.4f}", flush=True)

ch = h.make_cfg(tmax=100.0, nsnap=2)
xs = h.setup(ch)[0]
b = ch.get("block", 1)
for seed in range(201, 206):
    dens = np.concatenate([p["dens"] for p in sim(ch, seed, 200)], axis=1)[-1]
    mean = dens.mean(axis=0)
    g = np.cov(dens.T) / (mean[:, None] * mean[None, :])
    sub, sup = np.where(xs[::b] < 0)[0], np.where(xs[::b] > 0)[0]
    gs = g[np.ix_(sub, sup)]
    i, j = np.unravel_index(np.argmin(gs), gs.shape)
    print(f"seed {seed}: deepest pixel x_sub {xs[sub[i] * b]:.1f}, x_super {xs[sup[j] * b]:.1f} "
          f"(box {xs.min():.1f}..{xs.max():.1f}), G {gs.min():.3e}", flush=True)
