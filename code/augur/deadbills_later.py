"""F603, extra (looked at after the exam, so a description, not a tested claim): in which later year does a dead bill's text first become law?"""
import sys, csv, pickle, re
import numpy as np
from deadbills_table import D, best, load, sorted_last
R = [r for p in D.glob("table_*_n8_c0.csv") for r in csv.DictReader(open(p, encoding="utf-8"))]; seen = {}
for r in R: seen[(int(r["year"]), r["bill"])] = r
A = {y: load(y, 8) for y in range(2011, 2027) if y != 2026}; T26 = pickle.load(open(D / "text_2026.pkl", "rb"))["act"]; acts = {y: A[y][2] for y in A}; acts[2026] = [(f, v["all8"], "") for f, v in T26.items()]; out = []
for (y, b), r in sorted(seen.items()):
    if y in (2019, 2020, 2026) or r["law"] == "True" or int(r["runs"]) < 30 or max(float(r["same"]), float(r["early"])) >= .5: continue
    g = sorted_last(A[y][0][b])[-1][1]["new8"]; first = next((k for k in range(y + 1, min(y + 5, 2026) + 1) if best(g, acts[k])[0] >= .5), 0); out.append((y, b, int(r["pass_h"] == "1" or r["pass_s"] == "1"), first))
csv.writer(open(D / "later.csv", "w", newline="")).writerows(out)
for one in (1, 0):
    print("passed a chamber" if one else "others", end=": ")
    for h in range(1, 6): v = [0 < f <= y + h for y, _, o, f in out if o == one and y + h <= 2026]; print(f"{h}y {np.mean(v):.1%} (n {len(v)})", end="  ")
    v = [[0 < f <= y + h for h in range(1, 6)] for y, _, o, f in out if o == one and y <= 2021]; print("| same bills, 2011-2021:", len(v), " ".join(f"{x:.1%}" for x in np.mean(v, axis=0)))
