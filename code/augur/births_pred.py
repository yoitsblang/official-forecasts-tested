"""Forecasts about births against the official rules (Claude, 2026-12-22; plan: plans/patterns.md, H2): the due date, birth before 37 weeks, death in the first year.

python -m augur.births_pred due | early | clock     Population statistics from the CDC's public files, not advice about a pregnancy."""
from __future__ import annotations
import json, sys, time
import numpy as np, pandas as pd
from .births import D
from .birthscan import facts, OUT, LAB, YES, NO, NEED

EARLY = ["month", "mother age", "mother height", "body mass index", "mother school", "married", "born in US", "smoking", "birth number", "gap before this pregnancy", "pregnancies lost", "diabetes before", "blood pressure before", "earlier early birth", "earlier caesarean", "fertility treatment"]      # settled by the third month. Left out because the length of the pregnancy or the fate of the baby can change what is written down: smoking later on, food aid, payer, the father's facts, children who died
KNOWN = {"mother height": 7, "body mass index": 6, "mother school": 0, "married": 0, "born in US": 0, "smoking": 4, "birth number": 0, "gap before this pregnancy": 8, "pregnancies lost": 5, "diabetes before": 2, "blood pressure before": 2, "earlier early birth": 2, "earlier caesarean": 2, "fertility treatment": 3}      # the code for "not written down"


def part(years, n, seed=1, singles=True):
    """n births a year at random, one baby, US residents."""
    L = []
    for y in years: T = pd.read_parquet(D / f"b{y}.parquet", columns=NEED); T = T[(T.plur == 1) & T.resid.between(1, 3) & T.oe.between(20, 45)]; T = T.sample(min(n, len(T)), random_state=seed).reset_index(drop=True); F = facts(T); F["exact age"], F["exact height"], F["exact bmi"] = T.mage, T.ht.where(T.ht.between(30, 78), -1), T.bmi; F = F.drop(columns=["month"]); k = np.logical_and.reduce([F[c] != v for c, v in KNOWN.items()]); L.append((T[k].assign(y=y).reset_index(drop=True), F[k].reset_index(drop=True)))      # complete records only: a blank can give the ending away
    return pd.concat([a for a, _ in L], ignore_index=True), pd.concat([b for _, b in L], ignore_index=True)


def due(n=600000):
    """The week of birth, forecast from what is known by the third month; the official due date is week 40."""
    import lightgbm as lgb
    fe = [k for k in EARLY if k != "month"] + ["exact age", "exact height", "exact bmi"]; T, F = part(range(2016, 2022), n); V, G = part(range(2022, 2026), n); print(len(T), len(V), flush=True); R = dict(learn=len(T), score=len(V)); P = dict(n_estimators=300, learning_rate=.08, num_leaves=63, min_child_samples=400, n_jobs=2, verbose=-1, seed=7)
    m = {q: lgb.LGBMRegressor(objective="quantile", alpha=q, **P).fit(F[fe], T.oe + .5) for q in (.1, .5, .9)}; mean = lgb.LGBMRegressor(**P).fit(F[fe], T.oe + .5); a = V.oe.values + .5      # 39 on the certificate means 39 weeks and some days
    first = T.lbo == 1; g = V.lbo == 1; r = {"official: week 40": np.full(len(V), 40.0), "average of everybody": np.full(len(V), float((T.oe + .5).median())), "average, first or later child": np.where(g, (T.oe[first] + .5).median(), (T.oe[~first] + .5).median()), "ours": m[.5].predict(G[fe]), "ours, mean": mean.predict(G[fe])}
    for k, p in r.items(): R[k] = dict(miss_weeks=round(float(np.abs(a - p).mean()), 4), squared=round(float(((a - p) ** 2).mean()), 4), right_week=round(float((np.floor(p) == V.oe.values).mean()), 4))
    lo, hi = m[.1].predict(G[fe]), m[.9].predict(G[fe]); R["80% range"] = dict(caught=round(float(((a >= lo) & (a <= hi)).mean()), 4), width=round(float((hi - lo).mean()), 2)); R["born"] = {w: round(float(v), 4) for w, v in V.oe.value_counts(normalize=True).sort_index().items() if v > .001}; R["by year, squared miss closer than first or later"] = {int(y): round(float(1 - ((a - r["ours, mean"]) ** 2)[V.y == y].mean() / ((a - r["average, first or later child"]) ** 2)[V.y == y].mean()), 4) for y in range(2022, 2026)}
    q = pd.qcut(r["ours, mean"], 20, labels=False, duplicates="drop"); R["twentieths"] = [dict(said=round(float(r["ours, mean"][q == i].mean()), 2), was=round(float(a[q == i].mean()), 2), before37=round(float((V.oe[q == i] < 37).mean()), 4), after40=round(float((V.oe[q == i] >= 40).mean()), 4)) for i in range(q.max() + 1)]
    (OUT / "due.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=0))


def early(n=900000):
    """Birth before 37 and 32 weeks from facts known by the third month, against the guideline's flag: an earlier early birth."""
    import lightgbm as lgb
    fe = [k for k in EARLY if k != "month"] + ["exact age", "exact height", "exact bmi"]; T, F = part(range(2016, 2022), n); V, G = part(range(2022, 2026), 10 ** 7); R = dict(learn=len(T), score=len(V)); flag = (G["earlier early birth"] == 1).values
    for w in (37, 32):
        z = (V.oe < w).values; hot = [(c, int(i), int(r["size"]), round(float(r["mean"]), 4)) for c in fe[:-3] for i, r in pd.DataFrame(dict(x=G[c].values, z=z)).groupby("x").z.agg(["size", "mean"]).iterrows() if r["size"] > 1000 and r["mean"] > 5 * z.mean()]; print("leak check", w, hot, flush=True)
        y, a = (T.oe < w).values, (V.oe < w).values; M = lgb.LGBMClassifier(n_estimators=400, learning_rate=.06, num_leaves=63, min_child_samples=1000, reg_lambda=20, n_jobs=2, verbose=-1, seed=7).fit(F[fe], y); p = M.predict_proba(G[fe])[:, 1]; A = lgb.LGBMClassifier(n_estimators=400, learning_rate=.1, num_leaves=12, min_child_samples=1000, interaction_constraints=[[i] for i in range(len(fe))], n_jobs=2, verbose=-1, seed=7).fit(F[fe], y); s = A.predict_proba(G[fe])[:, 1]; k = int(flag.sum()); r = dict(rate=round(float(a.mean()), 5), flagged=k, share=round(float(flag.mean()), 4)); rng = np.random.default_rng(2)
        def top(v): o = np.argpartition(-(v + rng.random(len(v)) * 1e-9), k)[:k]; z = np.zeros(len(v), bool); z[o] = True; return z
        for nme, z in (("guideline flag", flag), ("ours", top(p)), ("facts added up", top(s))): r[nme] = dict(caught=int((a & z).sum()), share_of_all=round(float((a & z).sum() / a.sum()), 4), hit_rate=round(float(a[z].mean()), 4))
        fst = (G["birth number"] == 1).values; z = np.zeros(len(a), bool); o = np.where(fst)[0]; z[o[np.argsort(-p[o])[:len(o) // 10]]] = True; r["first babies, top tenth"] = dict(first=int(fst.sum()), rate=round(float(a[fst].mean()), 4), hit_rate=round(float(a[z].mean()), 4), guideline="says nothing: there was no earlier birth"); q = np.argsort(np.argsort(p)) * 20 // len(p); r["twentieths"] = [[round(float(p[q == i].mean()), 4), round(float(a[q == i].mean()), 4)] for i in range(20)]; r["years"] = {int(u): [int((a & flag & (V.y == u)).sum()), int((a & top(p) & (V.y == u)).sum())] for u in V.y.unique()}; R[f"before {w}"] = r; print(w, json.dumps(r), flush=True)
    (OUT / "early.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
