#!/usr/bin/env python3
"""Seeded generator of synthetic two-line element sets covering the SGP4 input domain.

usage: gen_tles.py OUTDIR [--shards 8] [--per-shard 2500] [--seed 20261202]

Writes OUTDIR/shard_<i>.tle (LF line endings, two lines per element set) and OUTDIR/strata.json
(how many element sets of each stratum each shard holds). Standard library only. Only random(),
integer arithmetic and math.log/exp are used, so the same seed gives the same text on any
Python 3. All catalogue numbers are 90000-99999 and every international designator is SYNTH,
so nothing here can be mistaken for a real object. This is synthetic data, NOT Space-Track data.

Strata (each normal stratum has equal weight; 8% of every shard is the exception stratum):
  leo_circ, leo_ellip, sso_retro, eq_polar, meo, molniya_12h, geo_24h, deep_other, near_decay
Exception stratum (deliberately invalid or unpropagatable), equal weights over kinds:
  nonnumeric (a letter inside a numeric field), ecc_range (e >= 0.9999), ecc_high (e 0.8-0.99, valid
  line but SGP4 errors), n_zero, n_decay (n 17-60 rev/day), cat_mismatch (catalogue numbers of the
  two lines differ), bad_start (line one begins with '2'), inc_180, singular (e = 0 and inc = 0).
The parser used by the suite ignores the checksum digit, so bad checksums are not a stratum.
"""
import json
import math
import os
import sys

MU, RE = 398600.8, 6378.135  # WGS72 km^3/s^2 and km
NORMAL = ["leo_circ", "leo_ellip", "sso_retro", "eq_polar", "meo", "molniya_12h", "geo_24h", "deep_other", "near_decay"]
EXC = ["nonnumeric", "ecc_range", "ecc_high", "n_zero", "n_decay", "cat_mismatch", "bad_start", "inc_180", "singular"]


class R:
    def __init__(self, seed):
        import random
        self.r = random.Random(seed)

    def u(self, a, b):
        return a + (b - a) * self.r.random()

    def lu(self, a, b):
        return math.exp(math.log(a) + (math.log(b) - math.log(a)) * self.r.random())

    def i(self, n):  # integer in [0, n)
        return int(self.r.random() * n)

    def sgn(self, p_pos=0.5):
        return 1 if self.r.random() < p_pos else -1


def sma(n):  # semi-major axis km from mean motion rev/day
    return (MU / (n * 2 * math.pi / 86400.0) ** 2) ** (1.0 / 3.0)


def perigee_alt(n, e):
    return sma(n) * (1 - e) - RE


def checksum(line):
    s = 0
    for c in line[:68]:
        s += int(c) if c.isdigit() else (1 if c == "-" else 0)
    return s % 10


def f_ndot(v):  # 10 columns: sign, '.', 8 digits
    return ("-" if v < 0 else " ") + "." + "%08d" % min(99999999, int(round(abs(v) * 1e8)))


def f_exp(v):  # 8 columns: sign, 5 digits (implied leading point), exponent sign, 1 digit
    if v == 0:
        return " 00000+0"
    a = abs(v)
    e = math.floor(math.log10(a)) + 1
    d = int(round(a / 10.0 ** e * 1e5))
    if d >= 100000:
        d, e = 10000, e + 1
    assert abs(e) <= 9, v
    return ("-" if v < 0 else " ") + "%05d" % d + ("-" if e < 0 else "+") + str(abs(e))


def make(el, cat1=None, cat2=None):
    """el: dict of elements. Returns (line1, line2), 69 columns each, checksums correct."""
    c1 = el["cat"] if cat1 is None else cat1
    c2 = el["cat"] if cat2 is None else cat2
    l1 = "1 %05dU %-8s %02d%012.8f %s %s %s 0 %4d" % (
        c1, "SYNTH", el["year"] % 100, el["day"], f_ndot(el["ndot2"]), f_exp(el["nddot6"]), f_exp(el["bstar"]), el["elset"])
    l2 = "2 %05d %8.4f %8.4f %07d %8.4f %8.4f %11.8f%5d" % (
        c2, el["inc"], el["raan"], int(round(el["ecc"] * 1e7)), el["argp"], el["ma"], el["n"], el["rev"])
    assert len(l1) == 68 and len(l2) == 68, (len(l1), len(l2), l1, l2)
    return l1 + str(checksum(l1)), l2 + str(checksum(l2))


def refix(line):
    return line[:68] + str(checksum(line))


def common(g, i):
    year = 1957 + g.i(100)
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    return dict(
        cat=90000 + i % 10000, year=year, day=1 + g.r.random() * (366 if leap else 365),
        ndot2=0.0 if g.r.random() < 0.1 else g.sgn() * g.lu(1e-9, 5e-2),
        nddot6=0.0 if g.r.random() < 0.3 else g.sgn() * g.lu(1e-10, 1e-3),
        bstar=0.0 if g.r.random() < 0.05 else g.sgn(0.8) * g.lu(1e-8, 1e-1),
        elset=1 + g.i(9999), rev=g.i(100000),
        raan=g.u(0, 359.9999), argp=g.u(0, 359.9999), ma=g.u(0, 359.9999))


def normal(g, kind, i):
    el = common(g, i)
    for _ in range(1000):
        if kind == "leo_circ":
            n, e, inc = g.u(14, 16.4), g.u(0, 0.003), g.u(0, 100)
        elif kind == "leo_ellip":
            n, e, inc = g.u(10, 16), g.u(0.003, 0.25), g.u(0, 110)
        elif kind == "sso_retro":
            n, e, inc = g.u(13, 15.5), g.u(0, 0.02), g.u(96, 110)
        elif kind == "eq_polar":
            n, e = g.u(11, 16), g.u(0, 0.05)
            inc = g.u(0, 0.5) if g.r.random() < 0.5 else g.u(89.5, 90.5)
        elif kind == "meo":
            n, e, inc = g.u(2.0, 6.4), g.u(0, 0.05), g.u(0, 65)
        elif kind == "molniya_12h":
            n, e, inc = g.u(1.8, 2.2), g.u(0.3, 0.75), g.u(60, 66)
        elif kind == "geo_24h":
            n, e, inc = g.u(0.99, 1.01), g.u(0, 0.02), g.u(0, 15)
        elif kind == "deep_other":
            n, e, inc = g.lu(0.3, 3.0), g.u(0, 0.8), g.u(0, 180 - 1e-4)
        else:  # near_decay: perigee 140-200 km, heavy drag
            n = g.u(15.6, 16.5)
            e = 1 - (RE + g.u(140, 200)) / sma(n)
            inc = g.u(0, 100)
            el["bstar"] = g.sgn(0.9) * g.lu(1e-4, 1e-1)
            if e < 0:
                continue
        if kind == "near_decay" or perigee_alt(n, e) >= 160:
            break
    el.update(n=n, ecc=e, inc=inc)
    return make(el)


def exception(g, kind, i):
    el = common(g, i)
    n = g.u(14, 16.4)
    el.update(n=n, ecc=g.u(0, 0.003), inc=g.u(0, 100))
    cat1 = cat2 = None
    if kind == "ecc_range":
        el["ecc"] = g.u(0.9999, 0.9999999)
    elif kind == "ecc_high":
        el.update(ecc=g.u(0.8, 0.99), n=g.u(0.5, 10))
    elif kind == "n_zero":
        el["n"] = 0.0 if g.r.random() < 0.5 else 1e-8
    elif kind == "n_decay":
        el["n"] = g.u(17, 60)
    elif kind == "inc_180":
        el["inc"] = 180.0
    elif kind == "singular":
        el.update(ecc=0.0, inc=0.0)
    elif kind == "cat_mismatch":
        cat1, cat2 = el["cat"], 90000 + (el["cat"] - 90000 + 1) % 10000
    l1, l2 = make(el, cat1, cat2)
    if kind == "bad_start":
        l1 = refix("2" + l1[1:])
    elif kind == "nonnumeric":
        which = g.i(3)  # inclination, eccentricity or mean motion
        a, b = [(8, 16), (26, 33), (52, 63)][which]
        k = a + g.i(b - a)
        l2 = refix(l2[:k] + "xyzabc"[g.i(6)] + l2[k + 1:])
    return l1, l2


def shuffle(g, lst):
    for k in range(len(lst) - 1, 0, -1):
        j = g.i(k + 1)
        lst[k], lst[j] = lst[j], lst[k]


def main():
    a = sys.argv[1:]
    out = a[0]
    opt = {"--shards": 8, "--per-shard": 2500, "--seed": 20261202}
    for k in range(1, len(a), 2):
        opt[a[k]] = int(a[k + 1])
    os.makedirs(out, exist_ok=True)
    n_exc = int(round(opt["--per-shard"] * 0.08))
    counts = {}
    for s in range(opt["--shards"]):
        g = R(opt["--seed"] + s)
        tags = [NORMAL[j % len(NORMAL)] for j in range(opt["--per-shard"] - n_exc)] + [EXC[j % len(EXC)] for j in range(n_exc)]
        shuffle(g, tags)
        cnt = {}
        with open(os.path.join(out, "shard_%d.tle" % s), "w", newline="\n") as f:
            for j, tag in enumerate(tags):
                l1, l2 = (exception if tag in EXC else normal)(g, tag, s * opt["--per-shard"] + j)
                assert len(l1) == 69 and len(l2) == 69
                f.write(l1 + "\n" + l2 + "\n")
                cnt[tag] = cnt.get(tag, 0) + 1
        counts["shard_%d" % s] = cnt
    json.dump({"seed": opt["--seed"], "per_shard": opt["--per-shard"], "counts": counts}, open(os.path.join(out, "strata.json"), "w"), indent=1)
    tot = {}
    for c in counts.values():
        for k, v in c.items():
            tot[k] = tot.get(k, 0) + v
    print("shards", opt["--shards"], "x", opt["--per-shard"], "=", sum(tot.values()), "element sets;", {k: tot[k] for k in NORMAL + EXC})


if __name__ == "__main__":
    main()
