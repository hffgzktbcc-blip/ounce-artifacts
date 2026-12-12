import lightkurve as lk, traceback
queries = [
    dict(target="TIC 185483304"),
    dict(target="TIC 185483304", mission="TESS"),
    dict(target="XO-3", mission="TESS"),
    dict(target="XO-3"),
    dict(target=185483304, mission="TESS"),
]
for q in queries:
    try:
        print("\nQUERY", q, flush=True)
        s = lk.search_lightcurve(**q)
        print("count", len(s), flush=True)
        print(s, flush=True)
    except Exception as e:
        print("ERR", repr(e), flush=True)
        traceback.print_exc(limit=2)
