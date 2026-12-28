"""F410. Copied stretches in the daily nursing home staffing file. python -m augur.pbjcopy scan | sum   (rules: research/pbjcopy/PLAN.md)"""
import sys, time
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

DAY = DATA / "nursing/day"; OUT = DATA / "nursing/copy"
COL = ["rndon", "rnadmin", "rn", "lpnadmin", "lpn", "cna", "natrn", "medaide"]; W = 7


def load(q):
    d = pd.read_parquet(DAY / f"{q}.parquet"); d = d.dropna(subset=["home", "date"]).sort_values(["home", "date"], kind="stable").reset_index(drop=True)
    H = np.rint(np.nan_to_num(d[COL].to_numpy("float64")) * 100).astype("int64"); return d, H


def windows(home, day, H, w=W, distinct=5):
    """home codes, day numbers, hours x100 (rows, 8) -> start rows of valid 7-day stretches and their fingerprints"""
    core = H[:, [2, 4, 5]]; odd = ((core > 0) & (core % 25 != 0)).sum(1) >= 2
    h = pd.util.hash_array(H[:, 0]).astype("uint64")
    for k in range(1, 8): h = h * np.uint64(1099511628211) ^ pd.util.hash_array(H[:, k])
    n = len(h); ok = np.zeros(n, bool); m = n - w + 1; ok[:m] = (home[:m] == home[w - 1:]) & (day[w - 1:] - day[:m] == w - 1)
    c = np.concatenate([[0], np.cumsum(odd)]); ok[:m] &= (c[w:] - c[:m]) == w; i = np.flatnonzero(ok)
    S = np.stack([h[i + k] for k in range(w)], 1); T = np.sort(S, 1); nd = 1 + (T[:, 1:] != T[:, :-1]).sum(1); keep = nd >= distinct; i = i[keep]; S = S[keep]
    f = np.zeros(len(i), "uint64")
    for k in range(w): f = f * np.uint64(1099511628211) + S[:, k]
    return i, f, h, odd


def pairs(home, day, i, f):
    """same home, same fingerprint, not overlapping: (row a, row b), each b with its nearest earlier a"""
    o = np.lexsort((day[i], f, home[i])); r = i[o]; g = f[o]; a, b = r[:-1], r[1:]
    k = (g[:-1] == g[1:]) & (home[a] == home[b]) & (day[b] - day[a] >= W); return a[k], b[k]


def runs(home, day, a, b):
    """join windows that go on with the same lag"""
    x = pd.DataFrame(dict(home=home[b], b=b, lag=day[b] - day[a])).sort_values(["home", "lag", "b"]); new = (x.home != x.home.shift()) | (x.lag != x.lag.shift()) | (x.b != x.b.shift() + 1); x["run"] = new.cumsum()
    return x.groupby("run").agg(home=("home", "first"), lag=("lag", "first"), first=("b", "min"), n=("b", "size")).assign(days=lambda t: t.n + W - 1).reset_index(drop=True)


def scan(only=None):
    OUT.mkdir(parents=True, exist_ok=True); R = []; C = []; rng = np.random.default_rng(410)
    for p in sorted(DAY.glob("*.parquet")):
        q = p.stem
        if only and q not in only: continue
        d, H = load(q); code, names = pd.factorize(d.home); day = (d.date - pd.Timestamp("2016-01-01")).dt.days.to_numpy(); i, f, h, odd = windows(code, day, H); a, b = pairs(code, day, i, f)
        # control: days shuffled inside each home and weekday
        o1 = np.lexsort((day, day % 7, code)); o2 = np.lexsort((rng.random(len(day)), day % 7, code)); Hs = H.copy(); Hs[o1] = H[o2]; i2, f2, _, _ = windows(code, day, Hs); a2, b2 = pairs(code, day, i2, f2)
        r = runs(code, day, a, b) if len(a) else pd.DataFrame()
        if len(r):
            r["q"] = q; r["home"] = names[r.home]; s = r["first"].to_numpy(); r["start"] = d.date.to_numpy()[s]; r["state"] = d.state.astype(str).to_numpy()[s]; cs = d.census.to_numpy(); hd = H.sum(1) / 100
            r["same_census"] = [float((cs[x:x + n] == cs[x - l:x - l + n]).mean()) for x, n, l in zip(s, r.days, r.lag)]; r["hours"] = [hd[x:x + n].mean() for x, n in zip(s, r.days)]; R.append(r.drop(columns="first"))
        np.savez(OUT / f"{q}.npz", home=d.home.to_numpy()[i].astype("U6"), day=day[i].astype("int32"), f=f)
        C.append(dict(q=q, rows=len(d), homes=len(names), odd=round(float(odd.mean()), 3), windows=len(i), homes_w=len(np.unique(code[i])), copies=len(r), homes_copied=r.home.nunique() if len(r) else 0, days=int(r.days.sum()) if len(r) else 0, control=len(a2)))
        print(time.strftime("%H:%M:%S"), C[-1], flush=True)
    pd.DataFrame(C).to_csv(OUT / "quarters.csv", index=False)
    if R: pd.concat(R, ignore_index=True).to_parquet(OUT / "within.parquet", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "scan": scan(sys.argv[2:] or None)
