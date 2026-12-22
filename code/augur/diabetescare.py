"""Diabetes in pregnancy and big babies: does the harm depend on who pays? (Claude, 2026-12-22; plan: plans/patterns.md, H13)

python -m augur.diabetescare look 2016 2020 | confirm 2021 2025      CDC birth files. Mothers are compared only with mothers of the same body mass, background, birthplace, age, schooling and birth number. Population statistics, not advice."""
from __future__ import annotations
import json, sys
import numpy as np, pandas as pd
from .births import D
from .birthscan import OUT

COLS = "plur resid bw oe bmi pay gdiab pdiab mbst meduc mage lbo sex mrace mhisp mm cig1 marp".split()


def read(a, b):
    L = []
    for y in range(int(a), int(b) + 1):
        T = pd.read_parquet(D / f"b{y}.parquet", columns=[c for c in COLS if c != "marp"]); T = T[(T.plur == 1) & T.resid.between(1, 3) & T.bw.between(227, 8165) & T.oe.between(24, 43) & T.pay.isin([1, 2]) & T.gdiab.isin([89, 78]) & (T.pdiab == 78) & T.bmi.between(130, 998) & T.meduc.between(1, 8) & T.mbst.isin([1, 2]) & T.lbo.between(1, 8) & T.mhisp.between(0, 5) & T.mrace.between(1, 6)]
        L.append(pd.DataFrame(dict(y=np.int16(y), mm=T.mm.astype(np.int8), g=T.gdiab == 89, med=T.pay == 1, wk=(T.oe.astype(np.int16) * 2 + (T.sex == 77)), bw=T.bw, bm=np.searchsorted([185, 220, 250, 275, 300, 325, 350, 400, 450], T.bmi, "right").astype(np.int8), who=np.where(T.mhisp > 0, 10 + T.mhisp, T.mrace).astype(np.int8), us=(T.mbst == 1), age=np.searchsorted([20, 25, 30, 35, 40], T.mage, "right").astype(np.int8), sch=np.searchsorted([3, 4, 6, 7], T.meduc, "right").astype(np.int8), par=np.minimum(T.lbo, 3).astype(np.int8), smoke=T.cig1.between(1, 98))))
    T = pd.concat(L, ignore_index=True); q = T[~T.g].groupby("wk").bw.quantile([.1, .9]).unstack(); T["big"] = T.bw.values > q[.9].reindex(T.wk).values; T["small"] = T.bw.values < q[.1].reindex(T.wk).values; T["heavy"] = T.bw > 4000; return T      # big: over the ninth tenth of babies of the same week and sex whose mothers had no diabetes


KEY = ["bm", "who", "us", "age", "sch", "par", "smoke"]


def alike(T, out="big", keys=KEY, B=400, seed=1, by="med"):
    """Diabetes against none, inside groups of alike mothers, for Medicaid and private: ratio, points, and the ratio of ratios; ranges by resampling months. Only groups that hold all four kinds of births count, and both payers get the same weights (births with diabetes, both payers together)."""
    k = T.groupby(keys, sort=False).ngroup().values.astype(np.int64); m = ((T.y - T.y.min()) * 12 + T.mm - 1).values.astype(np.int64); K, M = k.max() + 1, m.max() + 1; c = T[by].values.astype(int) * 2 + T.g.values; y = T[out].values.astype(float); N = np.bincount((k * 4 + c), minlength=K * 4).reshape(K, 4); good = (N >= 5).all(1); idx = good[k]; new = np.cumsum(good) - 1; k, m, c, y = new[k[idx]], m[idx], c[idx], y[idx]; K = int(good.sum()); w = (N[good][:, 1] + N[good][:, 3]).astype(float); w /= w.sum()
    def f(W): n = np.bincount(k * 4 + c, W, K * 4).reshape(K, 4); o = np.bincount(k * 4 + c, W * y, K * 4).reshape(K, 4); r = (w[:, None] * (o + 1e-9) / np.maximum(n, 1e-9)).sum(0); return np.array([100 * r[0], 100 * r[1], 100 * r[2], 100 * r[3], r[1] / r[0], r[3] / r[2], (r[3] / r[2]) / (r[1] / r[0]), 100 * (r[1] - r[0]), 100 * (r[3] - r[2])])
    p = f(np.ones(len(k))); rng = np.random.default_rng(seed); b = np.array([f(rng.multinomial(M, np.ones(M) / M).astype(float)[m]) for _ in range(B)]); lo, hi = np.nanpercentile(b, [2.5, 97.5], axis=0); n = ["private, no diabetes %", "private, diabetes %", "Medicaid, no diabetes %", "Medicaid, diabetes %", "private: times", "Medicaid: times", "times against times", "private: points", "Medicaid: points"]; return dict(groups=K, births=int(idx.sum()), share_used=round(float(idx.mean()), 3), **{a: [round(float(v), 3) for v in (p[i], lo[i], hi[i])] for i, a in enumerate(n)})


def look(a=2016, b=2020, B=60):
    T = read(a, b); print("births", len(T), "with diabetes", int(T.g.sum()), flush=True); R = {}
    for n, kw in {"big": {}, "big, crude": dict(keys=["mm"]), "small": dict(out="small"), "over 4,000 g": dict(out="heavy")}.items(): R[n] = alike(T, B=int(B), **kw); print(n, json.dumps(R[n]), flush=True)
    for n, q in {"normal body mass": T.bm.isin([1, 2]), "body mass 30 and over": T.bm >= 5, "white": T.who == 1, "Black": T.who == 2, "Asian": T.who == 4, "Mexican": T.who == 11, "born in US": T.us, "born abroad": ~T.us, "college degree": T.sch >= 3, "high school or less": T.sch <= 1}.items(): R[n] = alike(T[q], B=int(B)); print(n, {k: v for k, v in R[n].items() if k in ("births", "private: times", "Medicaid: times", "times against times", "private: points", "Medicaid: points")}, flush=True)
    (OUT / f"diabetescare_{a}_{b}.json").write_text(json.dumps(R, indent=1)); return R


def school(T, B):
    """The same with schooling in place of the payer: high school or less against a college degree, inside groups that also share the payer."""
    Q = T[(T.sch <= 1) | (T.sch >= 3)].assign(low=lambda q: q.sch <= 1); r = alike(Q, keys=["bm", "who", "us", "age", "par", "med"], B=B, by="low"); return {k.replace("private", "college degree").replace("Medicaid", "high school or less"): v for k, v in r.items()}


def steps(T, B):
    """Diabetes against none at each level of schooling, for each payer, inside groups of the same body mass, background, birthplace, age and birth number (weights: births with diabetes)."""
    R = {}
    for m in (False, True):
        for e, n in enumerate(("no high school diploma", "high school", "some college", "bachelor", "master or doctorate")):
            q = T[(T.med == m) & (T.sch == e)]; k = q.groupby(["bm", "who", "us", "age", "par"], sort=False).ngroup().values; K = k.max() + 1; f = lambda w: np.bincount(k, w, K); g, o = q.g.values.astype(float), q.big.values.astype(float); n1, n0 = f(g), f(1 - g); ok = (n1 > 0) & (n0 > 0); w = n1 * ok; w /= w.sum(); a, b = (w * f(o * g) / np.maximum(n1, 1)).sum(), (w * f(o * (1 - g)) / np.maximum(n0, 1)).sum(); R[("Medicaid, " if m else "private, ") + n] = [int(n1.sum()), round(100 * b, 2), round(100 * a, 2), round(a / b, 3)]
    return R


def confirm(a=2021, b=2025, B=300):
    """H13, once."""
    T = read(a, b); print("births", len(T), "with diabetes", int(T.g.sum()), flush=True); B = int(B); R = dict(payer=alike(T, B=B), school=school(T, B), steps=steps(T, B)); R["payer by year"] = {int(y): alike(T[T.y == y], B=2)["times against times"][0] for y in sorted(T.y.unique())}; R["school by year"] = {int(y): school(T[T.y == y], 2)["times against times"][0] for y in sorted(T.y.unique())}
    p, e = R["payer"]["times against times"], R["school"]["times against times"]; S = [[R["steps"][k][3] for k in R["steps"] if k.startswith(m)] for m in ("private", "Medicaid")]; R["C1 payer"] = bool(p[1] > 1.05 and min(R["payer by year"].values()) > 1); R["C2 schooling"] = bool(e[1] > 1.15 and min(R["school by year"].values()) > 1); R["C3 steps"] = bool(all(v[1] > v[2] > v[3] > v[4] for v in S)); print(json.dumps(R, indent=0)); (OUT / f"diabetescare_{a}_{b}.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
