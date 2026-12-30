"""F522, the neighbor test: is this exact number standing under somebody else's name in another period?
Rules: research/neighbor/PLAN.md.   DOCTOR_SITE=data.cdc.gov python -m augur.neighbor hits|plant practice|exam
"""
import hashlib, json, sys
import numpy as np, pandas as pd
from augur import filedoctor as F


def telling(M):
    """numbers of at least four digits, zeros at the end not counted"""
    v = np.abs(M); ok = np.isfinite(v) & (v > 0); w = np.where(ok, v, 1.0); m = w / 10.0 ** np.floor(np.log10(w))   # 1 to 10
    return ok & (np.abs(m * 100 - np.round(m * 100)) > 1e-6)


def pairs(T): return [(a, a + g) for g in (range(1, T) if T <= 40 else (1, 2, 3, 12)) for a in range(T - g)]


def once(v, ok):
    """the values found exactly once in a period, sorted, with their rows"""
    r = np.where(ok)[0]; u, i, n = np.unique(v[r], return_index=True, return_counts=True); return u[n == 1], r[i[n == 1]]


def neighbor(M, u=None, least=4, reach=12):
    """[(period, other period, step, [(unit, unit whose number it is)])]: at least four units, all off by the same number of places,
    in the table's own order or in the order of the alphabet"""
    ok = telling(M); n, T = M.shape; O = [once(M[:, t], ok[:, t]) for t in range(T)]; hits = []; P = [np.arange(n)]
    if u is not None: q = np.empty(n, int); q[np.argsort(np.array([str(x).lower() for x in u], dtype=object), kind="stable")] = np.arange(n); P.append(q)
    for a, b in pairs(T):
        x, i, j = np.intersect1d(O[a][0], O[b][0], assume_unique=True, return_indices=True); r, s = O[a][1][i], O[b][1][j]; k = r != s
        if k.sum() < least: continue
        r, s = r[k], s[k]; best = None
        for q in P:
            e = q[s] - q[r]; v, c = np.unique(e[np.abs(e) <= reach], return_counts=True)
            if len(c) and c.max() >= least and (best is None or c.max() > best[1]): best = (int(v[c.argmax()]), int(c.max()), e == v[c.argmax()])
        if best is None: continue
        r, s = r[best[2]], s[best[2]]; twin = np.array([np.nanmean(M[p] == M[q]) > .2 for p, q in zip(r, s)]); r, s = r[~twin], s[~twin]
        if len(r) >= least: hits.append((a, b, best[0], list(zip(r.tolist(), s.tolist()))))
    return hits


def tables(part):
    for i in F.ids(part):
        try: d = F.read(i); s, _ = F.shapes_of(d)
        except Exception as e: print("ERR", i, type(e).__name__); continue
        yield i, [x for x in s if x[1].size <= 400000]


def hits(part="practice"):
    L = {x["id"]: x["name"] for x in json.load(open(F.D / "list.json", encoding="utf8"))}; out = []; n = 0
    for i, s in tables(part):
        n += bool(s)
        for name, M, u, names, ts in s:
            for a, b, step, z in neighbor(M, u): out.append(dict(id=i, file=L.get(i, ""), column=name, a=names[a], b=names[b], units=len(z), of=int(np.isfinite(M[:, a]).sum()), step=step, what="; ".join(f"{u[p][:40]} = {u[q][:40]} ({M[p, a]:g})" for p, q in z[:6])))
    o = pd.DataFrame(out); o.to_csv(F.D / f"neighbor_{part}.csv", index=False); print(F.SITE, part, n, "files with a table,", len(o), "alarms in", o.id.nunique() if len(o) else 0, "files")


def plant(part="practice", times=20, seed=522):
    got = old = tried = 0; per = []
    for i, s in tables(part):
        g = np.random.default_rng(int(hashlib.md5((i + str(seed)).encode()).hexdigest()[:8], 16)); s = [x for x in s if x[1].shape[0] >= 6]; h = k = 0
        if not s: continue
        for _ in range(times):
            M = s[int(g.integers(len(s)))][1]; n, T = M.shape; m = int(g.integers(4, 13)); t = int(g.integers(1, T))
            if n < m + 2: continue
            a = int(g.integers(1, n - m)); src = M[a - 1:a + m - 1, t - 1]
            if not (F.big(src).all() and np.isfinite(M[a:a + m, t]).all()): continue
            w = slice(max(0, a - 15), a + m + 15); X = M.copy(); X[a:a + m, t] = src; k += 1; was = neighbor(M[:, t - 1:t + 1])
            h += bool(neighbor(X[:, t - 1:t + 1])) and not was; Y = X[w]; old += any(z[2] == t for z in F.slid(Y)) or any(z[1] == t for z in F.scrambled(Y))
        if k: got += h; tried += k; per.append(h / k)
    print(F.SITE, part, "planted", tried, "in", len(per), "files; found", round(got / max(1, tried), 3), "mean of files", round(float(np.mean(per)), 3), "| file doctor's own", round(old / max(1, tried), 3))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
