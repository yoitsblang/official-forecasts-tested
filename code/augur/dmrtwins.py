"""F408 part B: two permits with the same numbers. python -m augur.dmrtwins <year>"""
import sys
from collections import Counter, defaultdict
import numpy as np, pandas as pd
from .dmrcopy import D, sig

K = ["PARAMETER_CODE", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE", "VALUE_TYPE_CODE", "DMR_UNIT_CODE"]


def main(y, need=6):
    names, H, Q, E, PA = {}, [], [], [], []; ends = {}; pars = {}
    for c in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, usecols=K + ["EXTERNAL_PERMIT_NMBR", "MONITORING_PERIOD_END_DATE", "DMR_VALUE_NMBR"], chunksize=400_000):
        S = {v: sig(v) for v in c.DMR_VALUE_NMBR.unique()}; c = c[c.DMR_VALUE_NMBR.map(S) >= 4]
        H.append(pd.util.hash_pandas_object(c[K + ["DMR_VALUE_NMBR"]], index=False).to_numpy()); Q.append(np.array([names.setdefault(p, len(names)) for p in c.EXTERNAL_PERMIT_NMBR], np.int32)); E.append(np.array([ends.setdefault(p, len(ends)) for p in c.MONITORING_PERIOD_END_DATE], np.int16)); PA.append(np.array([pars.setdefault(p, len(pars)) for p in c.PARAMETER_CODE], np.int16))
    H, Q, E, PA = map(np.concatenate, (H, Q, E, PA)); print("lines with 4+ digits", len(H), "permits", len(names), flush=True); inv = {v: k for k, v in names.items()}; ie = {v: k for k, v in ends.items()}
    for what in ("same month", "any month"):
        h = H if what == "any month" else H ^ (E.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)); o = np.argsort(h, kind="stable"); hs = h[o]; cut = np.flatnonzero(np.r_[True, hs[1:] != hs[:-1], True]); C = Counter(); V = defaultdict(set)
        for a, b in zip(cut[:-1], cut[1:]):
            if 2 <= b - a <= 12:
                i = o[a:b]; s = sorted({(int(Q[j]), int(E[j])) for j in i})
                for x in range(len(s)):
                    for z in range(x + 1, len(s)):
                        if s[x][0] != s[z][0]: k = (s[x], s[z]); C[k] += 1; V[k].add(int(PA[i[0]]))
        R = [(inv[a[0]], ie[a[1]], inv[b[0]], ie[b[1]], n, len(V[(a, b)])) for (a, b), n in C.items() if n >= need and len(V[(a, b)]) >= 3]; R = pd.DataFrame(R, columns="p1 m1 p2 m2 same pars".split()).sort_values("same", ascending=False)
        print(what, "permit-month pairs with", need, "or more equal lines", len(R), "permit pairs", len(R[["p1", "p2"]].drop_duplicates()), "| histogram of equal lines", dict(sorted(Counter(min(v, 12) for v in C.values()).items()))); R.to_csv(D + f"twins_{y}_{what[:4].strip()}.csv", index=False); print(R.drop_duplicates(["p1", "p2"]).head(40).to_string())


if __name__ == "__main__": main(sys.argv[1])
