"""F603, step 3: one row per bill and session: did it die, does its text stand in a law of the same year, and in one act of the next year?
py -3.12 -W ignore augur/deadbills_table.py <first> <last> [run length] [skip runs in more than N bills]"""
import sys, re, json, pickle, csv
from pathlib import Path
from .paths import DATA
import numpy as np, pymupdf
D = DATA / "deadbills"; BN = re.compile(r"R00([HS]B)-?0*(\d+)(SS\d*)?-", re.I)


def tally(p):
    t = re.sub(r"<[^>]*>", " ", p.read_bytes().decode("cp1252", "replace")) if p.suffix.lower() == ".htm" else pymupdf.open(p)[0].get_text()
    g = lambda k: int(m[1]) if (m := re.search(k + r"[\s.]*(\d+)", t)) else -1
    return g("voting Yea"), g("voting Nay"), g(r"Necessary for (?:Adoption|Passage)")


def load(y, n):
    T = pickle.load(open(D / f"text_{y}.pkl", "rb")); idx = json.loads((D / str(y) / "index.json").read_text()); B = {}
    for f, r in T["bill"].items():
        m = re.match(r"\d{4}([HS]B)-0*(\d+)-R0*(\d+)", f, re.I)
        if m: B.setdefault(m[1].upper() + m[2], []).append((int(m[3]), r))
    N = {}
    for f, _ in idx["fc"][1]:
        m = re.match(r"\d{4}([HS]B)-0*(\d+)-R", f, re.I)
        if m: N[m[1].upper() + m[2]] = N.get(m[1].upper() + m[2], 0) + 1
    law = set(); A = []
    for f, r in T["act"].items():
        m = BN.search(f)
        if m and not m[3]: law.add(m[1].upper() + m[2])
        A.append((f, r[f"all{n}"], r["title"]))
    V, C = {}, {}
    for ch in "hs":
        for f, _ in sorted(idx[f"vote/{ch}"][1]):
            m = re.search(r"R00([HS]B)0*(\d+)-", f, re.I)
            if m: V.setdefault(m[1].upper() + m[2], {}).setdefault(ch, []).append(D / str(y) / f"vote_{ch}" / f)
        for f, _ in idx[f"jfr/{ch}"][1]:
            m = re.match(r"\d{4}([HS]B)-0*(\d+)-R00([A-Z&]+)-JFR", f, re.I)
            if m: C.setdefault(m[1].upper() + m[2], []).append(m[3].upper())
    return B, law, A, V, C, N


def best(g, A):
    """largest share of the runs in g that stand in one text of A (list of (name, sorted hashes))"""
    b, who = 0., ""
    for f, h, *_ in A:
        if not len(h): continue
        i = np.searchsorted(h, g); i[i == len(h)] = 0; s = float((h[i] == g).mean())
        if s > b: b, who = s, f
    return b, who


def main(a, z, n=8, cap=0):
    a, z, n, cap = int(a), int(z), int(n), int(cap); Y = {y: load(y, n) for y in range(2011, 2027) if (D / f"text_{y}.pkl").exists()}; rows = []
    com = {}
    for y in Y:
        h, c = np.unique(np.concatenate([v[-1][1][f"new{n}"] for v in map(sorted_last, Y[y][0].values())] or [np.zeros(0, np.uint64)]), return_counts=True); com[y] = h[c > (cap or 10**9)]
    for y in range(a, z + 1):
        if y not in Y: continue
        B, law, A, V, C, N = Y[y]; early = [x for k in Y if k < y for x in Y[k][2]]; bills = {k: sorted_last(v)[-1][1][f"new{n}"] for k, v in B.items()}
        for k, v in B.items():
            v = sorted_last(v); r = v[-1][1]; g = r[f"new{n}"]; g = g[~np.isin(g, com[y])] if cap else g; o = dict(year=y, bill=k, title=r["title"], runs=len(g), words=r["words"], new=r["new"], secs=r["secs"], amend=r["amend"], copies=N[k], law=k in law, coms=" ".join(C.get(k, [])))
            for ch in "hs":
                L = V.get(k, {}).get(ch, []); t = tally(L[-1]) if L else (-1, -1, -1); o[f"pass_{ch}"] = int(bool(L) and t[0] >= max(t[2], 1)); o[f"yea_{ch}"] = round(t[0] / max(1, t[0] + t[1]), 3) if L else ""; o[f"votes_{ch}"] = len(L)
            if len(g) >= 30:
                o["same"], o["same_act"] = best(g, A); o["early"], o["early_act"] = best(g, early); o["next"], o["next_act"] = best(g, Y[y + 1][2]) if y + 1 in Y else ("", "")
                P = {q: best(g, [(j, x[-1][1][f"all{n}"]) for j, x in ((j, sorted_last(x)) for j, x in Y[q][0].items())])[0] for q in Y if y - 4 <= q < y}
                o["tried"] = sum(s >= .5 for s in P.values()); o["tried_last"] = round(P.get(y - 1, 0), 3); o["twins"] = sum(best(g, [(j, x)])[0] >= .5 for j, x in bills.items() if j != k and len(x))
            rows.append(o)
        print(y, len(B), "dead", sum(1 for r in rows if r["year"] == y and not r["law"]), flush=True)
    keys = list(dict.fromkeys(k for r in rows for k in r)); w = csv.DictWriter(open(D / f"table_{a}_{z}_n{n}_c{cap}.csv", "w", newline="", encoding="utf-8"), keys); w.writeheader(); w.writerows(rows)


def sorted_last(v): return sorted(v, key=lambda t: t[0])


if __name__ == "__main__": main(*sys.argv[1:])
