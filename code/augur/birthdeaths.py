"""When scores jump at shift change, is it the baby or the scorer? Births linked to deaths before the first birthday (Claude, 2026-12-22; plan: plans/patterns.md, H11)

python -m augur.birthdeaths load 2016 ... 2024 | run      CDC linked files, births of 2016 to 2024. Population statistics, not advice about a birth."""
from __future__ import annotations
import json, subprocess, sys, zipfile
import numpy as np, pandas as pd
from .births import D, number
from .birthscan import OUT, YES, NO, additive
from . import birthscan as S

NUM = dict(yr=(9, 4), mm=(13, 2), tt=(19, 4), wk=(23, 1), bfac=(32, 1), resid=(104, 1), rout=(402, 1), ap5=(444, 2), plur=(454, 1), oe=(499, 2), bw=(512, 4), yod=(372, 4)); LET = dict(indl=383, seq=371, match=1346)


def load(*years):
    for y in map(int, years):
        out = D / f"dead{y}.parquet"; z = D / f"zip/{y + 1}PE{y}CO.zip"
        if out.exists(): print(y, "is there"); continue
        with zipfile.ZipFile(z) as Z: M = [i for i in Z.infolist() if "DEN" in i.filename.upper() and (f"VS{y % 100}LINK" in i.filename or f"VS{y}LINK" in i.filename)]
        assert len(M) == 1, (y, [i.filename for i in M]); m = M[0]; run = subprocess.Popen([os.environ.get("SEVENZIP", "7z"), "e", "-so", str(z), m.filename], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 22); f = run.stdout; head = f.readline(); n = len(head); left = head; L = []; k = 0
        while True:
            b = left + f.read(n * 60000 - len(left)); cut = len(b) // n * n; left = b[cut:]
            if not cut: break
            A = np.frombuffer(b[:cut], np.uint8).reshape(-1, n); assert (A[:, -1] == 10).all(), "lines are not all the same length"; k += len(A); T = {c: number(A[:, s - 1:s - 1 + w]) for c, (s, w) in NUM.items()} | {c: A[:, s - 1].copy() for c, s in LET.items()}; L.append(pd.DataFrame(T))
        assert run.wait() == 0 and k * n == m.file_size, (run.returncode, k * n, m.file_size); T = pd.concat(L, ignore_index=True); T["dead"] = ((T.seq >= 48) & (T.seq <= 57)).astype(np.uint8); T.drop(columns="seq").to_parquet(out, compression="zstd")
        N = pd.read_parquet(D / f"b{y}.parquet", columns=["tt", "ap5", "bw"]); print(y, m.filename, "births", k, "in the birth file", len(N), "died", int(T.dead.sum()), "per 1,000", round(1000 * float(T.dead.mean()), 2), "same mean minute, score, weight:", *(f"{float(T[c].mean()):.3f}/{float(N[c].mean()):.3f}" for c in ("tt", "ap5", "bw")), flush=True)


def read(indl=NO, years=range(2016, 2025)):
    L = []
    for y in years: T = pd.read_parquet(D / f"dead{y}.parquet"); T = T[(T.plur == 1) & T.resid.between(1, 3) & (T.bfac == 1) & T.rout.between(1, 3) & (T.indl == indl) & T.tt.between(0, 2359) & (T.tt % 100 < 60) & T.ap5.between(0, 10)]; L.append(pd.DataFrame(dict(m=T.tt // 100 * 60 + T.tt % 100, ap5=T.ap5, oe=T.oe, bw=T.bw, dead=T.dead, month=(T.yr - 2016) * 12 + T.mm - 1, early=T.yod == T.yr)))
    return pd.concat(L, ignore_index=True)


def expect(T, fit):
    """Chance of death from weeks and weight (E1) and from weeks, weight and score (E2), fitted on the rows in fit."""
    w = np.where(T.oe.between(17, 47), 1 + np.searchsorted([22, 23, 24, 25, 26, 28, 30, 32, 34, 36, 37, 39, 41, 42], T.oe, "right"), 0); g = np.where(T.bw.between(100, 8165), 1 + np.searchsorted([500, 750, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500], T.bw, "right"), 0)
    F = pd.DataFrame({"weeks and weight": (w * 12 + g).astype(np.int32), "score by weight": (np.searchsorted([1500, 2500], T.bw, "right") * 11 + T.ap5).astype(np.int32)}); S.LAB["weeks and weight"], S.LAB["score by weight"] = [""] * 192, [""] * 33; y = T.dead.values.astype(np.uint8); E = []
    x = F["weeks and weight"].values; k1, n1 = np.bincount(x[fit], y[fit], 192), np.bincount(x[fit], minlength=192); r = y[fit].mean(); E.append(((k1 + 20 * r) / (n1 + 20))[x]); print("  weeks and weight by cell, deaths", int(y[fit].sum()), "expected", round(float(E[0][fit].sum())), flush=True)      # cell averages: the first run fitted this part by turns and stopped too early for the smallest babies
    for c in (["weeks and weight", "score by weight"],):
        G = F[c]; _, W, n, worst = additive(G[fit].reset_index(drop=True), y[fit], sweeps=80); r = y[fit].mean(); eta = np.full(len(G), np.log(r / (1 - r))); [np.add(eta, np.asarray(b)[G[k].values], out=eta) for k, b in W.items()]; E.append(1 / (1 + np.exp(-eta))); print("  fitted", c, "turns", n, "worst", round(worst, 4), "deaths", int(y[fit].sum()), "expected", round(float(E[-1][fit].sum())), flush=True)
    return E


def three(T, E1, E2, h, B=1000, seed=3):
    """promise, actual, broken promise (percent, after against before) with ranges by resampling months."""
    d0, d1 = (T.m - (60 * h - 75)) % 1440 < 60, (T.m - (60 * h + 15)) % 1440 < 60; M = int(T.month.max()) + 1; f = lambda v, w: np.bincount(T.month[w], v[w], M); A = [f(np.asarray(v, float), w) for w in (d0, d1) for v in (T.dead.values, E1, E2)]; n = [int(d0.sum()), int(d1.sum())]
    def g(s): o0, a0, b0, o1, a1, b1 = s; return np.array([(b1 / a1) / (b0 / a0) - 1, (o1 / a1) / (o0 / a0) - 1, (o1 / b1) / (o0 / b0) - 1]) * 100
    W = np.random.default_rng(seed).multinomial(M, np.ones(M) / M, size=B); p = g([a.sum() for a in A]); b = np.array([g([w @ a for a in A]) for w in W]); lo, hi = np.percentile(b, [2.5, 97.5], axis=0); return dict(births=n, deaths=[int(A[0].sum()), int(A[3].sum())], **{k: [round(float(v), 2) for v in (p[i], lo[i], hi[i])] for i, k in enumerate(("promise", "actual", "broken"))})


def run():
    T = read(); fit = ~(((T.m - 345) % 1440 < 60) | ((T.m - 435) % 1440 < 60)).values; print("births", len(T), "deaths", int(T.dead.sum()), flush=True); E1, E2 = expect(T, fit); r = three(T, E1, E2, 7); p, a, b = r["promise"], r["actual"], r["broken"]; D1, D2 = b[1] > 0, a[1] <= 0 <= a[2] and abs(a[0]) < abs(a[0] - p[0])
    v = "nothing: the promise is under 3%" if abs(p[0]) < 3 else "the scorer" if D1 and D2 else "the baby" if a[2] < 0 and not D1 else "cannot tell"; R = dict(seven=r, D1=bool(D1), D2=bool(D2), verdict=v); print(json.dumps(R), flush=True); (OUT / "birthdeaths.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
