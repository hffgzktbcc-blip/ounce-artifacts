#!/usr/bin/env python3
"""Cross-check the dnwrnr/sgp4 guest output against the Vallado `sgp4` Python package.

usage: cross_vallado.py TLE_FILE DRIVER_OUTPUT
Both are SGP4 implementations of the same model, so this checks the C++ port used by the guest
against another port; it does NOT test the emulator. Position differences in metres and velocity
in mm/s over the driver's grid (0..4320 min, step 120). Constants/opsmode: python-sgp4 defaults
(opsmode 'i') with WGS72 and WGS72OLD; both are reported, none is chosen after the fact.
"""
import statistics, struct, sys
from collections import defaultdict
from sgp4.api import Satrec, WGS72, WGS72OLD

lines = [l for l in open(sys.argv[1], newline="").read().replace("\r", "").split("\n") if l]
sats = [(lines[i][:69], lines[i + 1][:69]) for i in range(0, len(lines), 2)]
dbl = lambda h: struct.unpack(">d", bytes.fromhex(h))[0]
guest = defaultdict(dict)
for ln in open(sys.argv[2]):
    f = ln.split()
    if len(f) == 8:
        guest[int(f[0])][int(f[1])] = [dbl(h) for h in f[2:]]
for name, wc in (("WGS72", WGS72), ("WGS72OLD", WGS72OLD)):
    per = defaultdict(lambda: ([], [], [0, 0]))
    for idx, (l1, l2) in enumerate(sats):
        sat = Satrec.twoline2rv(l1, l2, wc)
        dr, dv, cnt = per[l1[2:7]]
        for m, g in guest[idx].items():
            e, r, v = sat.sgp4_tsince(m)
            cnt[0] += 1
            if e != 0:
                cnt[1] += 1
                continue
            dr.append(1000 * sum((a - b) ** 2 for a, b in zip(r, g[:3])) ** 0.5)
            dv.append(1e6 * sum((a - b) ** 2 for a, b in zip(v, g[3:])) ** 0.5)
    print(f"== python-sgp4 {sat and ''}{name} (opsmode i) vs dnwrnr guest output")
    print("  NORAD   points  pyerr   median|dr| m   max|dr| m   max|dv| mm/s")
    for k in sorted(per):
        dr, dv, c = per[k]
        print(f"  {k}  {c[0]:6d}  {c[1]:5d}  {statistics.median(dr):12.3e}  {max(dr):10.3e}  {max(dv):12.3e}")
