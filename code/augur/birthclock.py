"""Does the hour after the nurses change (7:00 and 19:00) go worse for babies and mothers? (Claude, 2026-12-22; plan: plans/patterns.md, H1b)

python -m augur.birthclock look | confirm | step 2021 2025 (H7: the seven o'clock step)      2016 to 2020, then 2021 to 2025 only for what passed. One-baby hospital births through the birth canal that were not induced."""
from __future__ import annotations
import json, sys
import numpy as np, pandas as pd
from .births import D
from .birthscan import additive, facts, NEED, OUT, YES, NO

EXTRA = "indl vent lacer".split(); WHAT = {"apgar under 7": ("ap5", lambda T: T.ap5.between(0, 10), lambda T: T.ap5 < 7), "help with breathing": ("vent", lambda T: T.vent.isin([YES, NO]), lambda T: T.vent == YES), "intensive care": ("nicu", lambda T: T.nicu.isin([YES, NO]), lambda T: T.nicu == YES), "severe tearing": ("lacer", lambda T: T.lacer.isin([YES, NO]), lambda T: T.lacer == YES)}
SIDES = ((-120, -30), (90, 180))


def read(years):
    L = []
    for y in years:
        T = pd.read_parquet(D / f"b{y}.parquet", columns=NEED + EXTRA); T = T[(T.plur == 1) & T.resid.between(1, 3) & (T.bfac == 1) & T.rout.between(1, 3) & (T.indl == NO) & T.tt.between(0, 2359) & (T.tt % 100 < 60)].reset_index(drop=True)
        F = facts(T).drop(columns=["hour", "place"]); F["week"] = np.where(T.oe.between(20, 45), T.oe - 19, 0).astype(np.uint8); L.append((T[["tt", "ap5", "vent", "nicu", "lacer"]].copy(), F)); del T
    return pd.concat([a for a, _ in L], ignore_index=True), pd.concat([b for _, b in L], ignore_index=True)


def bump(m, y, p, t):
    """Observed over expected in the hour from t, against the hours on both sides."""
    d = (m - 60 * t) % 1440; c = d < 60; s = ((d >= 1440 - 120) & (d < 1440 - 30)) | ((d >= 90) & (d < 180)); v = p * (1 - p); return [float(q) for q in (y[c].sum(), p[c].sum(), v[c].sum(), y[s].sum(), p[s].sum(), v[s].sum())]


def ratio(B):
    o, e, v, os_, es, vs = np.sum(B, 0); r = (o / e) / (os_ / es); se = r * np.sqrt(v / o ** 2 + vs / os_ ** 2); return round(float(r - 1), 4), round(float((r - 1) / se), 2), int(o)


def run(years, name, only=None):
    from . import birthscan as S
    T, F = read(years); S.LAB["week"] = [str(i) for i in range(28)]; m = (T.tt // 100 * 60 + T.tt % 100).values.astype(np.int32); R = dict(births=len(T)); print("births", len(T), flush=True); rng = np.random.default_rng(1)
    for k, (c, ok, yes) in WHAT.items():
        if only and k not in only: continue
        o = ok(T).values; y = yes(T).values[o].astype(np.float32); G = F[o].reset_index(drop=True); i = rng.choice(len(G), min(2500000, len(G)), replace=False); _, w, n, worst = additive(G.iloc[i].reset_index(drop=True), y[i].astype(np.uint8)); r0 = y[i].mean(); eta = np.full(len(G), np.log(r0 / (1 - r0)), np.float32)
        for a, b in w.items(): eta += np.asarray(b, np.float32)[G[a].values]
        p = 1 / (1 + np.exp(-eta)); mm = m[o]; H = {t: bump(mm, y, p, t) for t in range(24)}; both = ratio([H[7], H[19]]); pl = [ratio([H[t]]) for t in range(24) if t not in (7, 19)]; two = [ratio([H[t], H[(t + 12) % 24]])[0] for t in range(12) if t != 7]
        R[k] = dict(rate=round(float(y.mean()), 5), both=both, seven=ratio([H[7]]), nineteen=ratio([H[19]]), other_hours={t: ratio([H[t]])[:2] for t in range(24) if t not in (7, 19)}, spread_of_other_pairs=round(float(np.std(two)), 4), beaten_by_other_pairs=int(sum(abs(q) >= abs(both[0]) for q in two)), by_hour=[round(float(y[mm // 60 == h].sum() / p[mm // 60 == h].sum()), 4) for h in range(24)], candidate=bool(both[0] >= .03 and both[1] > 3.29)); print(k, json.dumps(R[k]), flush=True)
    (OUT / f"{name}.json").write_text(json.dumps(R, indent=1)); return R


def look(): run(range(2016, 2021), "clock")


def confirm():
    k = [a for a, r in json.loads((OUT / "clock.json").read_text()).items() if isinstance(r, dict) and r["candidate"]]; print("candidates", k); return run(range(2021, 2026), "clock_confirm", k) if k else None


def step(a=2021, b=2025):
    """H7: rate in the hour from a quarter past against the hour that ends a quarter before, at every hour of the day."""
    C = "plur resid bfac rout indl tt ap5 oe nicu vent vent6 seiz wk".split(); S = {}
    OUTS = {"apgar under 7": lambda T: (T.ap5.between(0, 10), T.ap5 < 7), "apgar under 4": lambda T: (T.ap5.between(0, 10), T.ap5 < 4), "help with breathing": lambda T: (T.vent.isin([YES, NO]), T.vent == YES), "breathing machine over 6 hours": lambda T: (T.vent6.isin([YES, NO]), T.vent6 == YES), "seizures": lambda T: (T.seiz.isin([YES, NO]), T.seiz == YES), "intensive care": lambda T: (T.nicu.isin([YES, NO]), T.nicu == YES)}
    for y in range(int(a), int(b) + 1):
        T = pd.read_parquet(D / f"b{y}.parquet", columns=C); T = T[(T.plur == 1) & T.resid.between(1, 3) & (T.bfac == 1) & T.rout.between(1, 3) & T.tt.between(0, 2359) & (T.tt % 100 < 60)]; T["m"] = T.tt // 100 * 60 + T.tt % 100; G = {"all": T.indl == NO, "at term": (T.indl == NO) & T.oe.between(37, 45), "induced": T.indl == YES, "Monday to Friday": (T.indl == NO) & T.wk.between(2, 6), "Saturday and Sunday": (T.indl == NO) & T.wk.isin([1, 7])}
        for k, f in OUTS.items():
            ok, yes = f(T)
            for g, w in G.items():
                if k != "apgar under 7" and g not in ("all", "at term"): continue
                q = T[ok & w]; n = np.bincount(q.m, minlength=1440); o = np.bincount(q.m[yes[q.index]], minlength=1440); S[k, g, y] = np.stack([n, o])
    ring = lambda v, i, j: float(np.take(v, np.arange(i, j) % 1440).sum()); R = dict(years=[int(a), int(b)])
    def one(Z, h):
        n, o = Z; n1, o1, n0, o0 = ring(n, 60 * h + 15, 60 * h + 75), ring(o, 60 * h + 15, 60 * h + 75), ring(n, 60 * h - 75, 60 * h - 15), ring(o, 60 * h - 75, 60 * h - 15); r = o1 / n1 / (o0 / n0); se = (1 / o1 + 1 / o0 - 1 / n1 - 1 / n0) ** .5; return [round(r - 1, 4), round(float(np.exp(np.log(r) - 1.96 * se)) - 1, 4), round(float(np.exp(np.log(r) + 1.96 * se)) - 1, 4), round(float(np.log(r) / se), 2), round(100 * o0 / n0, 3), round(100 * o1 / n1, 3), int(n0 + n1)]
    for k in OUTS:
        for g in ("all", "at term", "induced", "Monday to Friday", "Saturday and Sunday"):
            Y = [S[k, g, y] for y in range(int(a), int(b) + 1) if (k, g, y) in S]
            if not Y: continue
            Z = np.sum(Y, 0); r = dict(seven=one(Z, 7), nineteen=one(Z, 19)); r["other hours"] = {h: one(Z, h)[0] for h in range(24) if h != 7}; r["by year"] = [one(v, 7)[0] for v in Y]; r["quarter hours 5:00 to 9:00"] = [round(100 * ring(Z[1], i, i + 15) / ring(Z[0], i, i + 15), 3) for i in range(300, 540, 15)]; R[f"{k}, {g}"] = r; print(k, "|", g, json.dumps({q: v for q, v in r.items() if q != "other hours"}), "largest other fall", min(r["other hours"].values()), flush=True)
    m = R["apgar under 7, all"]; R["confirmed"] = bool(m["seven"][0] <= -.09 and m["seven"][3] < -4.9 and m["seven"][0] < min(m["other hours"].values())); print("confirmed", R["confirmed"]); (OUT / f"step_{a}_{b}.json").write_text(json.dumps(R, indent=1))


def attack():
    """Is the seven o'clock step only a change of route (hard births going to caesarean once the day team is there), a change in who gives birth, or rounding of the clock? Counts, not shares; all ten years."""
    C = "plur resid bfac rout tt ap5 oe mage lbo attend".split(); Z = {}
    for y in range(2016, 2026):
        T = pd.read_parquet(D / f"b{y}.parquet", columns=C); T = T[(T.plur == 1) & T.resid.between(1, 3) & (T.bfac == 1) & T.tt.between(0, 2359) & (T.tt % 100 < 60) & T.ap5.between(0, 10) & T.rout.between(1, 4)]; m = (T.tt // 100 * 60 + T.tt % 100).values
        W = {"through the birth canal": T.rout < 4, "caesarean": T.rout == 4, "all births": T.rout > 0, "canal, not on a round minute": (T.rout < 4) & (T.tt % 5 != 0), "canal, forceps or vacuum": T.rout.between(2, 3), "canal, mother 20 to 34, term, second or later child": (T.rout < 4) & T.mage.between(20, 34) & T.oe.between(37, 41) & (T.lbo >= 2), "canal, midwife": (T.rout < 4) & T.attend.between(3, 4), "canal, doctor": (T.rout < 4) & T.attend.between(1, 2)}
        for k, w in W.items():
            w = w.values; c = [w, w & (T.ap5 < 7).values, w & (T.ap5 == 7).values, w & (T.ap5 == 8).values, w & (T.ap5 == 9).values, w & (T.ap5 == 10).values]; v = np.stack([np.bincount(m[q], minlength=1440) for q in c]); Z[k] = Z.get(k, 0) + v
    ring = lambda v, i, j: float(v[np.arange(i, j) % 1440].sum()); R = {}
    for k, v in Z.items():
        b, a_ = [[ring(q, i, i + 60) for q in v] for i in (345, 435)]; r = dict(births=[int(b[0]), int(a_[0])], low=[int(b[1]), int(a_[1])], change_in_births=round(a_[0] / b[0] - 1, 4), change_in_low_births=round(a_[1] / b[1] - 1, 4), change_in_share=round(a_[1] / a_[0] / (b[1] / b[0]) - 1, 4), z=round(float(np.log(a_[1] / a_[0] / (b[1] / b[0])) / (1 / a_[1] + 1 / b[1]) ** .5), 1), share_of_score={str(s): [round(100 * b[i] / b[0], 2), round(100 * a_[i] / a_[0], 2)] for i, s in ((2, 7), (3, 8), (4, 9), (5, 10))}, low_births_each_quarter_from_5=[int(ring(v[1], i, i + 15)) for i in range(300, 600, 15)], births_each_quarter_from_5=[int(ring(v[0], i, i + 15)) for i in range(300, 600, 15)]); R[k] = r; print(k, json.dumps(r), flush=True)
    (OUT / "step_attack.json").write_text(json.dumps(R, indent=1))


def scores(a=2014, b=2015, sample="not induced"):
    """H8: do ordinary scores (tens and eights) reset at both shift changes, 7:00 and 19:00, and wear down in between? Share of a score in the hour after (h:15 to h+1:14) against the hour before (h-1:45 to h:44 less an hour), at each of the 24 hours."""
    Z = 0
    for y in range(int(a), int(b) + 1):
        T = pd.read_parquet(D / f"b{y}.parquet", columns="plur resid bfac rout indl tt ap5".split()); T = T[(T.plur == 1) & T.resid.between(1, 3) & (T.bfac == 1) & T.rout.between(1, 3) & (T.indl == (NO if sample == "not induced" else YES)) & T.tt.between(0, 2359) & (T.tt % 100 < 60) & T.ap5.between(0, 10)]; m = (T.tt // 100 * 60 + T.tt % 100).values; print(y, len(T), flush=True); Z = Z + np.stack([np.bincount(m[(T.ap5 == k).values], minlength=1440) for k in range(11)])

    def cmp(k, I, J):
        """Share of score k in minutes J against minutes I, percent, and z."""
        I, J = np.asarray(I) % 1440, np.asarray(J) % 1440; x, n, u, w = Z[k, I].sum(), Z[:, I].sum(), Z[k, J].sum(), Z[:, J].sum(); r = np.log(u / w / (x / n)); se = (1 / x + 1 / u) ** .5; return [round(float(100 * (np.exp(r + q * se) - 1)), 1) for q in (0, -1.96, 1.96)] + [round(float(r / se), 1)]
    hour = lambda k, h: cmp(k, range(h * 60 - 75, h * 60 - 15), range(h * 60 + 15, h * 60 + 75)); R = dict(sample=f"{sample}, {a} to {b}", births=int(Z.sum()))
    for k, up in ((10, 1), (8, -1), (9, 1), (7, -1)):
        H = {h: hour(k, h) for h in range(24)}; o = sorted(H, key=lambda h: -up * H[h][0]); R[f"score {k}"] = dict(share=round(100 * float(Z[k].sum() / Z.sum()), 2), seven=H[7], nineteen=H[19], first_two=o[:2], next_largest=H[next(h for h in o if h not in (7, 19))][0], half_hours=[round(100 * float(Z[k, i:i + 30].sum() / Z[:, i:i + 30].sum()), 3) for i in range(0, 1440, 30)])
        R[f"score {k}"]["wear, day"] = cmp(k, range(435, 600), range(960, 1125)); R[f"score {k}"]["wear, night"] = cmp(k, range(1155, 1320), range(240, 405))
    t, e = R["score 10"], R["score 8"]; R["S1 tens rise at both, the two largest of 24"] = bool(t["seven"][3] > 3 and t["nineteen"][3] > 3 and set(t["first_two"]) == {7, 19}); R["S2 eights fall at both, the two largest of 24"] = bool(e["seven"][3] < -3 and e["nineteen"][3] < -3 and set(e["first_two"]) == {7, 19}); R["S3 tens wear down in both shifts"] = bool(t["wear, day"][3] < -4 and t["wear, night"][3] < -4)
    (OUT / f"scores_{sample.replace(' ', '_')}_{a}_{b}.json").write_text(json.dumps(R, indent=1)); [print(k, json.dumps(v)) for k, v in R.items()]


def placebo(a=2014, b=2025):
    """H9: the same jumps among births at home and in birth centers, where no shift changes."""
    W = {}
    for y in range(int(a), int(b) + 1):
        T = pd.read_parquet(D / f"b{y}.parquet", columns="plur resid bfac rout tt ap5 attend".split()); T = T[(T.plur == 1) & T.resid.between(1, 3) & T.rout.between(1, 3) & T.tt.between(0, 2359) & (T.tt % 100 < 60) & T.ap5.between(0, 10)]; m = (T.tt // 100 * 60 + T.tt % 100).values
        for k, w in {"home, planned": T.bfac == 3, "birth center": T.bfac == 2, "both": T.bfac.isin([2, 3]), "hospital, midwife": (T.bfac == 1) & T.attend.between(3, 4)}.items(): w = w.values; W[k] = W.get(k, 0) + np.stack([np.bincount(m[w & q], minlength=1440) for q in (np.ones(len(T), bool), (T.ap5 == 10).values, (T.ap5 == 8).values, (T.ap5 < 7).values)])
    R = {}
    for k, v in W.items():
        for j, n in ((1, "tens"), (2, "eights"), (3, "under 7")):
            def f(h): I, J = np.arange(h * 60 - 75, h * 60 - 15) % 1440, np.arange(h * 60 + 15, h * 60 + 75) % 1440; x, n0, u, n1 = v[j, I].sum(), v[0, I].sum(), v[j, J].sum(), v[0, J].sum(); r = np.log(u / n1 / (x / n0)); se = ((1 - x / n0) / x + (1 - u / n1) / u) ** .5; return [round(float(100 * (np.exp(r + q * se) - 1)), 1) for q in (0, -1.96, 1.96)] + [round(float(r / se), 1)]
            H = {h: f(h) for h in range(24)}; R[f"{k}, {n}"] = dict(births=int(v[0].sum()), share=round(100 * float(v[j].sum() / v[0].sum()), 2), seven=H[7], nineteen=H[19], all_hours=[H[h][0] for h in range(24)]); print(k, n, json.dumps(R[f"{k}, {n}"]))
    (OUT / "scores_placebo.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
