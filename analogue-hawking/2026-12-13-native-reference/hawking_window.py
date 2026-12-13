#!/usr/bin/env python3
"""The reference script's own windowed ridge statistic (analyse_case) on a fresh seed.

Rule fixed before running: seed 2027 (reference used 2026), 2000 samples, tmax 150.
PASS iff horizon R < 0 with |R|/err >= 3 AND both no-horizon controls have |R|/err < 2.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hawking_tw as h

SEED = int(sys.argv[1])
cases = {"horizon": h.make_cfg(tmax=150.0), "control_step": h.make_cfg(cR=0.8, tmax=150.0),
         "control_uniform": h.make_cfg(cR=1.0, tmax=150.0)}
_, kin = h.pair_kinematics(cases["horizon"])
win = (kin[:, 3].min() - 0.03, kin[:, 3].max() + 0.03)
edges = np.arange(0.3, 2.41, 0.1)
rc = 0.5 * (edges[1:] + edges[:-1])
st = {}
for name, cfg in cases.items():
    res = h.run_case(cfg, 2000, SEED, 2, label=name)
    st[name] = h.analyse_case(res, cfg, edges, win, 200)
    r, e = st[name]["R"], st[name]["R_err"]
    print(f"[{name}] R = {r:.3e} +- {e:.2e} ({r / e:+.2f} sigma), |A| peak at rho {rc[np.argmax(np.abs(st[name]['A']))]:.2f}", flush=True)
ok = (st["horizon"]["R"] < 0 and abs(st["horizon"]["R"] / st["horizon"]["R_err"]) >= 3
      and all(abs(st[n]["R"] / st[n]["R_err"]) < 2 for n in ("control_step", "control_uniform")))
print(f"seed {SEED}: {'PASS' if ok else 'FAIL'} (pre-set rule)")
