#!/usr/bin/env python3
"""SGP4 consistency with the tracking network's own later element sets (Space-Track TLEs).

usage: residuals.py TLE_FILE OUT_DIR
For each satellite and each pair of its element sets i<j with 0 < dt <= 13 days: propagate TLE i
to the epoch of TLE j and compare with TLE j evaluated at its own epoch (tsince = 0).  Difference in
TEME km, split into radial/in-track/cross-track (RIC) about the reference state.
This measures consistency of SGP4 with later fits by the same network, NOT accuracy against
truth or radar, and says nothing about the emulator.  Neighbouring elsets share observation arcs,
so short horizons look optimistic; GEO and LEO must not be pooled.
Maneuver detection (fixed in advance, not tuned): between consecutive elsets of a satellite, a
jump is |d semi-major axis| > 0.25 km or |d inclination| > 0.005 deg.  Pairs spanning a jump are
reported separately.  Statistics use python-sgp4 with WGS72 (library default opsmode 'i').
"""
import csv, json, math, os, statistics, sys
from collections import defaultdict
import numpy as np
from sgp4.api import Satrec, WGS72

MU = 398600.8  # WGS72 km^3/s^2, to get a from mean motion
A_JUMP_KM, I_JUMP_DEG, MAX_DT = 0.25, 0.005, 13.0
BINS = [(0, 1), (1, 2), (2, 4), (4, 7), (7, 13)]

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
lines = [l for l in open(src, newline="").read().replace("\r", "").split("\n") if l]
raw = [(lines[i][:69], lines[i + 1][:69]) for i in range(0, len(lines), 2)]
by = defaultdict(list)
dups = 0
seen = set()
for l1, l2 in raw:
    if (l1, l2) in seen:
        dups += 1
        continue
    seen.add((l1, l2))
    s = Satrec.twoline2rv(l1, l2, WGS72)
    by[l1[2:7]].append((s.jdsatepoch + s.jdsatepochF, s))
rows, jumps, errs = [], defaultdict(list), 0
for sid, lst in sorted(by.items()):
    lst.sort(key=lambda t: t[0])
    n_rad = [s.no_kozai / 60.0 for _, s in lst]  # rad/s
    a = [(MU / n ** 2) ** (1 / 3) for n in n_rad]
    inc = [math.degrees(s.inclo) for _, s in lst]
    jump_after = [False] * len(lst)  # jump between k and k+1
    for k in range(len(lst) - 1):
        if abs(a[k + 1] - a[k]) > A_JUMP_KM or abs(inc[k + 1] - inc[k]) > I_JUMP_DEG:
            jump_after[k] = True
            jumps[sid].append((lst[k + 1][0] - 2400000.5, a[k + 1] - a[k], inc[k + 1] - inc[k]))
    for i in range(len(lst)):
        for j in range(i + 1, len(lst)):
            dt = lst[j][0] - lst[i][0]
            if dt <= 0:
                continue
            if dt > MAX_DT:
                break
            jd, fr = lst[j][1].jdsatepoch, lst[j][1].jdsatepochF
            e1, r1, v1 = lst[i][1].sgp4(jd, fr)
            e2, r2, v2 = lst[j][1].sgp4(jd, fr)
            if e1 or e2:
                errs += 1
                continue
            r1, r2, v2 = np.array(r1), np.array(r2), np.array(v2)
            d = r1 - r2
            R = r2 / np.linalg.norm(r2)
            C = np.cross(r2, v2); C /= np.linalg.norm(C)
            I = np.cross(C, R)
            rows.append(dict(norad=sid, dt_days=dt, epoch_i_mjd=lst[i][0] - 2400000.5, epoch_j_mjd=lst[j][0] - 2400000.5,
                             dr_km=float(np.linalg.norm(d)), radial_km=float(d @ R), intrack_km=float(d @ I),
                             crosstrack_km=float(d @ C), spans_jump=any(jump_after[i:j])))
with open(os.path.join(out, "pairs.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

def stats(v):
    v = np.abs(np.array(v))
    return dict(n=int(v.size), median=float(np.median(v)), p90=float(np.percentile(v, 90)), max=float(v.max())) if v.size else dict(n=0)

summary = dict(source=os.path.basename(src), propagator="python-sgp4 (WGS72, opsmode i)", pairs=len(rows), duplicate_elsets_dropped=dups,
               sgp4_error_pairs_skipped=errs, thresholds=dict(da_km=A_JUMP_KM, dinc_deg=I_JUMP_DEG, max_dt_days=MAX_DT),
               jumps={k: [dict(epoch_mjd=round(m, 3), da_km=round(da, 3), dinc_deg=round(di, 4)) for m, da, di in v] for k, v in jumps.items()},
               stats={})
print(f"pairs {len(rows)}; duplicate elsets dropped {dups}; pairs with sgp4 error skipped {errs}")
print("detected jumps (da>0.25 km or dinc>0.005 deg):", {k: len(v) for k, v in sorted(jumps.items())})
for scope in ("no_jump", "all"):
    print(f"\n== |dr| km by horizon, {'pairs NOT spanning a detected jump' if scope == 'no_jump' else 'ALL pairs'}   (median / p90 / max, N)")
    for sid in sorted(by):
        cells = []
        for lo, hi in BINS:
            sel = [r for r in rows if r["norad"] == sid and lo < r["dt_days"] <= hi and (scope == "all" or not r["spans_jump"])]
            st = stats([r["dr_km"] for r in sel])
            summary["stats"].setdefault(scope, {}).setdefault(sid, {})[f"{lo}-{hi}d"] = dict(
                dr=st, radial=stats([r["radial_km"] for r in sel]), intrack=stats([r["intrack_km"] for r in sel]),
                crosstrack=stats([r["crosstrack_km"] for r in sel]))
            cells.append(f"{st['median']:.3f}/{st['p90']:.3f}/{st['max']:.3f} n={st['n']}" if st["n"] else "-")
        print(f"  {sid}  " + "  |  ".join(f"{lo}-{hi}d {c}" for (lo, hi), c in zip(BINS, cells)))
json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=1)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 3, figsize=(14, 8), sharex=True)
for a_, sid in zip(ax.ravel(), sorted(by)):
    s_ = [r for r in rows if r["norad"] == sid]
    a_.scatter([r["dt_days"] for r in s_ if not r["spans_jump"]], [r["dr_km"] for r in s_ if not r["spans_jump"]], s=3, alpha=.35, label="no detected jump")
    a_.scatter([r["dt_days"] for r in s_ if r["spans_jump"]], [r["dr_km"] for r in s_ if r["spans_jump"]], s=3, alpha=.5, c="C3", label="spans jump")
    a_.set_yscale("log"); a_.set_title(f"NORAD {sid}" + (" (GEO)" if sid == "41866" else ""), fontsize=10)
    a_.set_xlabel("dt between element sets [days]"); a_.set_ylabel("|dr| km")
ax[0, 0].legend(fontsize=7)
fig.suptitle("SGP4 from TLE i to the epoch of later TLE j vs TLE j (TEME). Data: USSPACECOM via Space-Track.org. Consistency with later fits, not accuracy vs truth.", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(out, "residuals.png"), dpi=150)
