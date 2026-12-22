"""The US military's new body rule (waist under 0.55 of height, Army Directive 2026-13) against body scans, and a card-sized formula from the same tape measure (Claude, 2026-12-22; plan: plans/patterns.md, H4).

python -m augur.waistrule test       Data: CDC NHANES. Group statistics, not advice about anybody's body."""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

H = DATA / "health"; OUT = Path(__file__).resolve().parents[1] / "research/patterns"; YR = (1999, 2001, 2003, 2005, 2011, 2013, 2015, 2017)


def limit(age, male): return np.where(age < 21, 20, np.where(age < 28, 22, np.where(age < 40, 24, 26))) + np.where(male, 0, 10)


def data():
    """One row per person of 18 to 54 with a scan and a tape measure. fat: percent of the whole body, mean of the CDC's filled-in values where a scan had gaps."""
    P = pd.read_parquet(H / "people.parquet"); L = []
    for y in YR: x = pd.read_sas(H / f"raw/{y}_dxx.xpt", format="xport"); x = x[x.DXDTOPF.notna()].groupby("SEQN").agg(fat=("DXDTOPF", "mean")); x.index = [f"{y}-{int(i)}" for i in x.index]; L.append(x.assign(year=y))
    T = P.join(pd.concat(L), how="inner"); T = T[T.age.between(18, 54) & (T.waist > 40) & (T.ht > 100) & (T.wt > 25) & ~T.preg.eq(1) & (T.wmec > 0)].copy(); T["male"] = T.sex.eq(1); T["lim"] = limit(T.age.values, T.male.values); T["over"] = T.fat > T.lim; T["w"] = T.wmec; return T


def fits(A):
    """The card: a straight line for each sex. Inches, pounds, years."""
    R = {}
    for m, g in A.groupby("male"): X = np.c_[np.ones(len(g)), g.waist / 2.54, g.ht / 2.54, g.wt * 2.20462, g.age]; w = np.sqrt(g.w.values)[:, None]; R[bool(m)] = np.linalg.lstsq(X * w, g.fat.values * w[:, 0], rcond=None)[0].tolist()
    return R


def scores(T, card):
    """Each method as one number: the higher, the more over the limit it says a person is."""
    wi, hi, lb = T.waist / 2.54, T.ht / 2.54, T.wt * 2.20462; m = T.male.values; f = lambda k: k[0] + k[1] * wi + k[2] * hi + k[3] * lb + k[4] * T.age
    S = {"rule": T.waist / T.ht, "ours": pd.Series(np.where(m, f(card[True]), f(card[False])), T.index) - T.lim, "bmi": T.bmi if "bmi" in T else T.wt / (T.ht / 100) ** 2}
    S["tape test"] = pd.Series(np.where(m, -27.05 + 2.06 * wi - .12 * lb, -8.06 + 1.25 * wi - .004 * lb), T.index) - T.lim; S["relative fat mass"] = 64 - 20 * T.ht / T.waist + 12 * ~T.male - T.lim; return S


def cut(s, w, share):      # the cut that flags this weighted share
    o = np.argsort(-s.values); c = np.cumsum(w.values[o]) / w.sum(); return s.values[o][min(np.searchsorted(c, share), len(s) - 1)]


def judge(T, flag):
    w, o, f = T.w.values, T.over.values, np.asarray(flag); return dict(flagged=float(w[f].sum() / w.sum()), missed=float(w[o & ~f].sum() / w[o].sum()), wrongly=float(w[~o & f].sum() / w[~o].sum()), wrong=float(w[o != f].sum() / w.sum()))


def test():
    T = data(); A, B = T[T.year < 2010], T[T.year > 2010]; card = fits(A); R = dict(learn=len(A), score=len(B), over_share=float((B.w * B.over).sum() / B.w.sum()), card={"men" if k else "women": [round(x, 3) for x in v] for k, v in card.items()}); print(R, flush=True)
    # the best rival: the same ratio with a cut for each sex, chosen on the learning years to make the fewest mistakes while flagging as many as 0.55 does
    r = A.waist / A.ht; tot = float((A.w * (r >= .55)).sum()); best = None
    for cm in np.arange(.46, .66, .005):
        n = tot - float((A.w * (A.male & (r >= cm))).sum()); W = A[~A.male]
        if n <= 0 or n > W.w.sum(): continue
        cw = cut(W.waist / W.ht, W.w, n / W.w.sum()); q = judge(A, np.where(A.male, r >= cm, r >= cw))["wrong"]
        if best is None or q < best[0]: best = (q, cm, cw)
    _, cm, cw = best; R["own cut for each sex"] = dict(men=round(float(cm), 3), women=round(float(cw), 3))

    def run(B, shift=0.0):
        B = B.assign(waist=B.waist + shift); S = scores(B, card); share = float(B.w[S["rule"] >= .55].sum() / B.w.sum()); F = {"rule": (S["rule"] >= .55).values}
        off = cut(pd.Series(np.where(B.male, S["rule"] - cm, S["rule"] - cw), B.index), B.w, share); F["own cut for each sex"] = np.where(B.male, S["rule"] - cm, S["rule"] - cw) >= off
        for k in ("ours", "bmi", "tape test", "relative fat mass"): F[k] = (S[k] >= cut(S[k], B.w, share)).values
        return F
    F = run(B); R["all"] = {k: judge(B, f) for k, f in F.items()}; tall = B.groupby("male").ht.transform(lambda x: pd.qcut(x, 5, labels=False)); G = {"men": B.male, "women": ~B.male, "shortest men": B.male & (tall == 0), "tallest men": B.male & (tall == 4), "shortest women": ~B.male & (tall == 0), "tallest women": ~B.male & (tall == 4), "under 30, BMI to 32": (B.age < 30) & (B.wt / (B.ht / 100) ** 2 <= 32)}
    for n, g in G.items(): R[n] = dict(people=int(g.sum()), over=float((B.w * B.over)[g].sum() / B.w[g].sum()), **{k: judge(B[g], f[g.values]) for k, f in F.items() if k in ("rule", "own cut for each sex", "ours")})
    rng = np.random.default_rng(4); u = (B.stra * 10 + B.psu).values; su = pd.DataFrame(dict(s=B.stra.values, u=u)).drop_duplicates(); D = {k: [] for k in ("rule", "own cut for each sex", "bmi", "tape test", "relative fat mass")}
    for _ in range(400):
        n = su.groupby("s").u.transform(lambda x: rng.multinomial(len(x), [1 / len(x)] * len(x))); Q = B.assign(w=B.w * pd.Series(u).map(dict(zip(su.u, n))).values); Q = Q[Q.w > 0]; f = run(Q); o = judge(Q, f["ours"])
        for k in D: z = judge(Q, f[k]); D[k].append([z["missed"] - o["missed"], z["wrongly"] - o["wrongly"], 1 - o["wrong"] / z["wrong"]])
    R["ours against"] = {k: {n: [round(float(x), 4) for x in np.quantile(np.array(v)[:, i], [.025, .5, .975])] for i, n in enumerate(("fewer missed", "fewer wrongly flagged", "fewer mistakes"))} for k, v in D.items()}
    R["waist moved"] = {f"{d:+d} cm": {k: judge(B.assign(waist=B.waist + d), f)["wrong"] for k, f in run(B, d).items()} for d in (-2, 2)}; (OUT / "waistrule.json").write_text(json.dumps(R, indent=1)); f = lambda d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
    for k, v in R.items(): print(k, {a: f(b) if isinstance(b, dict) else b for a, b in v.items()} if isinstance(v, dict) else v)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
