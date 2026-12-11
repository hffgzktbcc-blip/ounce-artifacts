import csv, re, glob, os

T3 = "tt/tt-master/3_database/table3.csv"
t3 = {r["System"]: r for r in csv.DictReader(open(T3))}

pairs = {
    "HAT-P-16 b": "HAT-P-16", "WASP-20 b": "WASP-020", "WASP-12 b": "WASP-012",
    "WASP-108 b": "WASP-108", "CoRoT-11 b": "CoRoT-11", "WASP-89 b": "WASP-089",
    "HAT-P-69 b": "HAT-P-69", "HD 189733 b": "HD_189733", "HATS-15 b": "HATS-15",
    "KELT-24 b": "KELT-24",
}

for path in sorted(glob.glob("perref/*.csv")):
    aname = os.path.basename(path)[:-4].replace("_", " ", 1)
    aname = aname.replace("_b", " b") if aname.endswith("_b") else aname
    # recover archive name from the mapping by matching file base
    arch = next((a for a in pairs if a.replace(" ", "_").replace("/", "_") + ".csv" == os.path.basename(path)), None)
    if arch is None:
        # try loose match
        arch = next((a for a in pairs if a.split(" b")[0].replace(" ", "_") == os.path.basename(path)[:-4].rsplit("_", 1)[0]), None)
    if arch is None:
        print("skip", path); continue
    pname = pairs[arch]
    r0 = t3[pname]
    P0, T0 = float(r0["Period (days)"]), float(r0["T0 (BJD TDB)"])
    rows = list(csv.DictReader(open(path)))
    good = []
    for r in rows:
        try:
            P = float(r["pl_orbper"]); T = float(r["pl_tranmid"])
        except (ValueError, TypeError):
            continue
        n = round((T - T0) / P0)
        d = (T - (T0 + n * P0)) * 86400
        ref = re.sub(r"<[^>]+>", "", r["pl_refname"] or "")[:45]
        good.append((r["pl_pubdate"], n, d, P, ref))
    good.sort(reverse=True)
    print(f"=== {arch} (paper {pname}: P={P0} T0={T0}) rows with P+T0: {len(good)}")
    for pub, n, d, P, ref in good[:14]:
        flag = "  <-- >3sig if composite" if abs(d) > 300 else ""
        print(f"  {pub:8s} n={n:6d} diff={d:+10.1f}s P={P:.9f} {ref}{flag}")
    if good:
        ds = sorted(abs(g[2]) for g in good)
        print(f"  median |diff| = {ds[len(ds)//2]:.1f}s, max = {ds[-1]:.1f}s")
