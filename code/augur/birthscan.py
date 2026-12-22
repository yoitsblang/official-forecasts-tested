"""A search for patterns in every US birth: which PAIRS of facts do something together that neither does alone? (Claude, 2026-12-22; plan: plans/patterns.md, H1)

python -m augur.birthscan fit pre37 ...    additive model (no two facts may meet) on 2016 to 2020, then every pair of facts is searched
python -m augur.birthscan show             the candidates, strongest first
python -m augur.birthscan confirm          the committed list on 2021 to 2025, once"""
from __future__ import annotations
import json, sys, time
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
from .births import D

OUT = Path(__file__).resolve().parents[1] / "research/patterns"; YES, NO = 89, 78      # letters Y and N
c = lambda v, e: np.searchsorted(np.asarray(e), v, "right").astype(np.uint8)      # bin number


def facts(T):
    """All facts as small whole numbers; the labels are in LAB."""
    y = lambda n: np.where(T[n] == YES, 1, np.where(T[n] == NO, 0, 2)).astype(np.uint8); u = lambda n, k: np.where((T[n] >= 1) & (T[n] <= k), T[n], 0).astype(np.uint8); F = {}
    F["month"], F["weekday"], F["hour"] = u("mm", 12), u("wk", 7), np.where((T.tt >= 0) & (T.tt < 2400), T.tt // 100, 24).astype(np.uint8); F["place"] = u("bfac", 7)
    F["mother age"] = c(T.mage, [18, 20, 25, 30, 35, 40, 45]); F["mother height"] = np.where((T.ht >= 30) & (T.ht <= 78), c(T.ht, [60, 62, 64, 66, 68, 70]), 7).astype(np.uint8); F["body mass index"] = np.where((T.bmi >= 130) & (T.bmi < 999), c(T.bmi, [185, 250, 300, 350, 400]), 6).astype(np.uint8)
    F["mother school"], F["father school"] = u("meduc", 8), u("feduc", 8); F["married"], F["born in US"], F["payer"] = u("mar", 2), u("mbst", 2), u("pay", 8)
    s0, s1, s2 = (np.where(T[k] < 0, 99, T[k]) for k in ("cig0", "cig1", "cig3")); F["smoking"] = np.select([(s0 == 99) | (s1 == 99), (s0 == 0) & (s1 == 0), s1 == 0, s1 < 10], [4, 0, 1, 2], 3).astype(np.uint8)      # before and in the first three months only: the question about the last three months is blank when the baby comes before them
    F["father age"] = np.where((T.fage >= 9) & (T.fage <= 98), c(T.fage, [20, 25, 30, 35, 40, 45, 55]), 8).astype(np.uint8); F["birth number"] = u("lbo", 8)
    il = T.illb; gap = np.floor(il - T.oe / 4.345); F["gap before this pregnancy"] = np.where(il == 888, 0, np.where((il < 4) | (il == 999) | (T.oe < 17) | (T.oe > 47), 8, 1 + c(gap, [6, 12, 18, 36, 60, 120]))).astype(np.uint8);      # the certificate counts months to THIS birth, so a short pregnancy makes a short gap: the pregnancy is taken out (found 2026-12-22, after the second look)
    F["pregnancies lost"] = np.where((T.pterm >= 0) & (T.pterm < 31), np.minimum(T.pterm, 4), 5).astype(np.uint8); F["children who died"] = np.where((T.pdead >= 0) & (T.pdead < 31), np.minimum(T.pdead, 2), 3).astype(np.uint8)
    F["first checkup"] = np.where((T.precare >= 0) & (T.precare <= 10), c(T.precare, [1, 2, 3, 4, 5, 7]), 7).astype(np.uint8)
    for k, n in (("diabetes before", "pdiab"), ("diabetes in pregnancy", "gdiab"), ("blood pressure before", "phyp"), ("blood pressure in pregnancy", "ghyp"), ("earlier early birth", "ppterm"), ("earlier caesarean", "cesar"), ("food aid", "wic")): F[k] = y(n)
    F["fertility treatment"] = np.where(T.inftr == NO, 0, np.where(T.art == YES, 2, np.where(T.inftr == YES, 1, 3))).astype(np.uint8); F["boy"] = (T.sex == 77).astype(np.uint8)
    return pd.DataFrame(F, index=T.index)


H = [f"{h}:00" for h in range(24)] + ["?"]; S8 = ["?", "8th grade", "some high school", "high school", "some college", "associate", "bachelor", "master", "doctorate"]; NYU = ["no", "yes", "?"]
LAB = {"month": ["?"] + "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), "weekday": ["?"] + "Sun Mon Tue Wed Thu Fri Sat".split(), "hour": H, "place": ["?", "hospital", "birth center", "home, planned", "home, not planned", "home, unknown", "clinic", "other"], "mother age": ["under 18", "18-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45+"],
       "mother height": ["under 5'0", "5'0-5'1", "5'2-5'3", "5'4-5'5", "5'6-5'7", "5'8-5'9", "5'10+", "?"], "body mass index": ["under 18.5", "18.5-25", "25-30", "30-35", "35-40", "40+", "?"], "mother school": S8, "father school": S8, "married": ["?", "yes", "no"], "born in US": ["?", "yes", "no"], "payer": ["?", "Medicaid", "private", "self-pay", "Indian Health", "military", "other government", "other", "8"],
       "smoking": ["never", "quit", "1-9 a day", "10+ a day", "?"], "father age": ["under 20", "20-24", "25-29", "30-34", "35-39", "40-44", "45-54", "55+", "?"], "birth number": ["?"] + [str(i) for i in range(1, 8)] + ["8+"], "gap before this pregnancy": ["first", "under 6 months", "6-12 months", "1-1.5 years", "1.5-3", "3-5", "5-10", "10+", "?"], "pregnancies lost": ["0", "1", "2", "3", "4+", "?"], "children who died": ["0", "1", "2+", "?"],
       "first checkup": ["none", "month 1", "month 2", "month 3", "month 4", "month 5-6", "month 7+", "?"], "fertility treatment": ["no", "drugs", "IVF", "?"], "boy": ["girl", "boy"], **{k: NYU for k in ("diabetes before", "diabetes in pregnancy", "blood pressure before", "blood pressure in pregnancy", "earlier early birth", "earlier caesarean", "food aid")}}
WEEK = lambda T: (T.oe >= 17) & (T.oe <= 47)
Y = {"pre37": (WEEK, lambda T: T.oe < 37), "pre32": (WEEK, lambda T: T.oe < 32), "light": (lambda T: T.bw.between(227, 8165), lambda T: T.bw < 2500), "heavy": (lambda T: T.bw.between(227, 8165), lambda T: T.bw > 4000), "breech": (lambda T: T.pres.between(1, 3), lambda T: T.pres == 2), "caesarean": (lambda T: T.rout.between(1, 4), lambda T: T.rout == 4),
     "apgar": (lambda T: T.ap5.between(0, 10), lambda T: T.ap5 < 7), "nicu": (lambda T: T.nicu.isin([YES, NO]), lambda T: T.nicu == YES), "boy": (lambda T: T.sex.isin([77, 70]), lambda T: T.sex == 77)}


OUTC = "oe bw pres rout ap5 nicu sex".split(); NEED = OUTC + "mm wk tt bfac mage ht bmi meduc feduc mar mbst pay cig0 cig1 cig3 fage lbo illb pterm pdead precare pdiab gdiab phyp ghyp ppterm cesar wic inftr art plur resid".split()


def rows(years):
    L = []
    for y in years: T = pd.read_parquet(D / f"b{y}.parquet", columns=NEED); T = T[(T.plur == 1) & (T.resid.between(1, 3))].reset_index(drop=True); L.append((T[OUTC].copy(), facts(T))); del T
    return L


def cells(F, y, p, n0=2000):
    """Every pair of facts: births, how many had the outcome, how many the additive model expected."""
    X = {k: F[k].values.astype(np.int32) for k in F}; m = {k: len(LAB[k]) for k in F}; R = []; v = y * 1.0; w = p * (1 - p)
    for a, b in combinations(X, 2):
        i = X[a] * m[b] + X[b]; n = np.bincount(i, minlength=m[a] * m[b]); o = np.bincount(i, v, m[a] * m[b]); e = np.bincount(i, p, m[a] * m[b]); s = np.bincount(i, w, m[a] * m[b])
        for j in np.flatnonzero(n > 0): R.append((a, LAB[a][j // m[b]], b, LAB[b][j % m[b]], int(n[j]), int(o[j]), float(e[j]), float((o[j] - e[j]) / max(s[j], 1e-9) ** .5)))
    return pd.DataFrame(R, columns=["fact1", "is1", "fact2", "is2", "births", "happened", "expected", "z"])


def additive(F, y, sweeps=40, tol=.002):
    """Every fact acts alone: one weight a level, fitted by turns until every level of every fact is met exactly (a plain logistic model with all facts as categories)."""
    X = [F[k].values for k in F]; n = [len(LAB[k]) for k in F]; r = float(y.mean()); eta = np.full(len(y), np.log(r / (1 - r)), np.float32); B = [np.zeros(m) for m in n]; yy = y.astype(np.float32); O = [np.bincount(x, yy, m) for x, m in zip(X, n)]; N = [np.bincount(x, minlength=m) for x, m in zip(X, n)]
    for t in range(sweeps):
        worst = 0.0
        for j, (x, m) in enumerate(zip(X, n)):
            p = 1 / (1 + np.exp(-eta)); e = np.bincount(x, p, m); v = np.bincount(x, p * (1 - p), m); d = np.where(N[j] > 0, (O[j] - e) / (v + 1), 0).clip(-1, 1); eta += d.astype(np.float32)[x]; B[j] += d
            big = N[j] > 50000; worst = max(worst, float(np.abs(O[j][big] / np.maximum(e[big], 1) - 1).max()))
        if worst < tol: break
    return 1 / (1 + np.exp(-eta)), {k: b.round(4).tolist() for k, b in zip(F, B)}, t + 1, worst


def fit(*names):
    L = rows(range(2016, 2021)); print("births", sum(len(t) for t, _ in L), flush=True)
    for k in names or Y:
        t0 = time.time(); ok, yes = Y[k]; F = pd.concat([f[ok(t).values] for t, f in L], ignore_index=True); y = np.concatenate([yes(t[ok(t)]).values for t, _ in L]).astype(np.uint8)
        if k == "boy": F = F.drop(columns="boy")
        if k in ("pre37", "pre32", "light"): F = F.drop(columns=["first checkup", "food aid", "diabetes in pregnancy"])      # a short pregnancy leaves less time for these
        p, B, n, worst = additive(F, y); (D / f"add_{k}.json").write_text(json.dumps(dict(rate=float(y.mean()), weights=B))); C = cells(F, y, p); C.insert(0, "outcome", k); C.to_parquet(D / f"cells_{k}.parquet"); q = np.random.default_rng(3).random(len(p)) < p; Z = cells(F, q.astype(np.uint8), p)
        hit = lambda c: int(((c.expected >= 2000) & (abs(c.happened / c.expected - 1) >= .15) & (abs(c.z) > 8)).sum()); print(f"{k}: births {len(y):,}, rate {y.mean():.4f}, cells {len(C):,}, candidates {hit(C)}, placebo {hit(Z)}, turns {n}, worst single fact {worst:.4f}, {time.time() - t0:.0f} s", flush=True)


def show(top=60):
    C = pd.concat([pd.read_parquet(p) for p in sorted(D.glob("cells_*.parquet"))]); C["ratio"] = C.happened / C.expected; H = C[(C.expected >= 2000) & (abs(C.ratio - 1) >= .15) & (abs(C.z) > 8)].sort_values("z", key=abs, ascending=False); print(len(C), "cells", len(H), "candidates"); H.to_csv(OUT / "births_candidates_all.csv", index=False)
    pd.set_option("display.width", 220, "display.max_colwidth", 30); print(H.head(int(top)).round(3).to_string(index=False)) if int(top) else None; return H


def pick(each=5):
    """The list for the confirmation: no timetable facts (hour, weekday, place), nothing "not written down", one of two cells that hold the same babies, the strongest few of each outcome."""
    C = show(0); C = C[~C.fact1.isin(["hour", "weekday", "place"]) & ~C.fact2.isin(["hour", "weekday", "place"]) & (C.is1 != "?") & (C.is2 != "?")]; L = []
    for k, g in C.groupby("outcome"):
        seen = set()
        for r in g.sort_values("z", key=abs, ascending=False).itertuples():
            if (r.births, r.happened) not in seen and len(seen) < int(each): seen.add((r.births, r.happened)); L.append({q: getattr(r, q) for q in ("outcome", "fact1", "is1", "fact2", "is2", "births", "happened", "expected", "z", "ratio")})
    P = pd.DataFrame(L); assert len(P) <= 40; P.to_csv(OUT / "births_candidates.csv", index=False); print(P.round(3).to_string(index=False))


def confirm():
    """2021 to 2025, once: a fresh additive model, then only the committed cells."""
    from math import erfc
    P = pd.read_csv(OUT / "births_candidates.csv"); L = rows(range(2021, 2026)); print("births", sum(len(t) for t, _ in L), flush=True); R = []
    for k, g in P.groupby("outcome"):
        ok, yes = Y[k]; F = pd.concat([f[ok(t).values] for t, f in L], ignore_index=True); y = np.concatenate([yes(t[ok(t)]).values for t, _ in L]).astype(np.uint8)
        if k == "boy": F = F.drop(columns="boy")
        if k in ("pre37", "pre32", "light"): F = F.drop(columns=["first checkup", "food aid", "diabetes in pregnancy"])
        q, _, n, worst = additive(F, y)
        for r in g.itertuples(): i = (F[r.fact1] == LAB[r.fact1].index(r.is1)).values & (F[r.fact2] == LAB[r.fact2].index(r.is2)).values; e, o = float(q[i].sum()), int(y[i].sum()); z = (o - e) / max(float((q[i] * (1 - q[i])).sum()), 1e-9) ** .5; d0, d1 = r.ratio - 1, o / e - 1; R.append(dict(outcome=k, fact1=r.fact1, is1=r.is1, fact2=r.fact2, is2=r.is2, births=int(i.sum()), happened=o, expected=round(e), before=round(100 * d0, 1), now=round(100 * d1, 1), z=round(z, 1), rate=round(100 * o / i.sum(), 2), confirmed=bool(d0 * d1 > 0 and abs(d1) >= abs(d0) / 2 and erfc(abs(z) / 2 ** .5) < .05 / len(P)))); print(json.dumps(R[-1]), flush=True)
        del F, y, q
    R = pd.DataFrame(R); R.to_csv(OUT / "births_confirmed.csv", index=False); print("confirmed", int(R.confirmed.sum()), "of", len(R))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
