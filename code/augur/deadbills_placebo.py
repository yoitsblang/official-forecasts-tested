"""F603, placebo: the same dead bills held against the acts of the next year and against the acts of a year further off (3 and 4 years later)"""
import csv, numpy as np
from deadbills_table import D, best, load, sorted_last
A = {y: load(y, 8) for y in range(2011, 2026)}; O = {1: [], 3: [], 4: []}
for r in csv.DictReader(open(D / "later.csv"), ["y", "b", "one", "first"]):
    y = int(r["y"])
    if y > 2021: continue
    g = sorted_last(A[y][0][r["b"]])[-1][1]["new8"]
    for h in O:
        if y + h <= 2025: O[h].append((r["one"] == "1", best(g, A[y + h][2])[0] >= .5 and (h == 1 or int(r["first"]) in (0, y + h))))
for h, v in O.items(): v = np.array(v); print(f"acts {h} year(s) later: passed a chamber {v[v[:,0],1].mean():.1%} (n {v[:,0].sum()}), others {v[~v[:,0],1].mean():.1%} (n {(~v[:,0]).sum()})")
