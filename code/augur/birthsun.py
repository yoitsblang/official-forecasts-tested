"""Do natural births follow the sun or the clock? Rules: research/birthsun/PLAN.md
python -m augur.birthsun table | look explore | look closed"""
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
B, OUT = DATA / "births_br", Path("research/birthsun")
CH = {"2014-02-16": -1, "2014-10-19": 1, "2015-02-22": -1, "2015-10-18": 1, "2016-02-21": -1, "2016-10-16": 1, "2017-02-19": -1, "2017-10-15": 1, "2018-02-18": -1, "2018-11-04": 1, "2019-02-17": -1}
FAKE = [f"{y}-{m}" for y in range(2019, 2024) for m in ("10-20", "02-18") if not (y == 2019 and m == "02-18")]
DST = [31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]


def table():
    """one row a birth within 28 days of a change or a pretended one: minute, days from the change, kind"""
    R = []
    for y in range(2014, 2025):
        T = pd.read_parquet(B / f"rb{y}.parquet", columns=["date", "tt", "route", "indl", "before", "plur", "weeks", "place", "town", "kids", "attend", "robson"]); d = pd.to_datetime(T.date.astype(str).str.zfill(8), format="%d%m%Y", errors="coerce"); h, m = T.tt // 100, T.tt % 100; T = T.assign(day=d, min=h * 60 + m)[d.notna() & h.between(0, 23) & m.between(0, 59) & (T.plur == 1) & T.weeks.between(37, 41)]
        for c in list(CH) + FAKE:
            n = (T.day - pd.Timestamp(c)).dt.days
            if (k := n.between(-28, 27)).any(): Q = T[k]; R.append(pd.DataFrame(dict(ch=c, sign=CH.get(c, 1 if "-10-" in c else -1), real=c in CH, off=n[k].astype("int8"), min=Q["min"].astype("int16"), st=(Q.town // 10000).astype("int8"), town=Q.town.astype("int32"), kind=np.select([(Q.route == 1) & (Q.indl == 2), (Q.route == 1) & (Q.indl == 1), (Q.route == 2) & (Q.before == 1), Q.route == 2], [0, 1, 2, 3], 9).astype("int8"), kids=Q.kids.astype("int8"), place=Q.place.astype("int8"))))
        print(y, len(T), flush=True)
    R = pd.concat(R, ignore_index=True); R["moved"] = R.st.isin(DST); R.to_parquet(B / "birthsun.parquet"); print(len(R), R.groupby(["real", "moved", "kind"]).size().unstack().to_string())


def harm(T, k=1): z = np.exp(-2j * np.pi * k * (T["min"].values + .5) / 1440); return z


def part(T, w=21, k=1, lo=0):
    """R, and the rhythm's size and peak hour before the change; the sum over changes, each day equal weight inside its side"""
    T = T[(T.off >= -w) & (T.off < w) & ((T.off < 0) | (T.off >= lo))]; z = harm(T, k); a = (T.off >= 0).values; up = (T.sign == 1).values; q = np.exp(-2j * np.pi * k / 24)
    # clock forward (sign 1): a body tied to the sun is born an hour LATER by the clock; back: an hour earlier
    m = lambda s: z[s].mean() if s.any() else 0; S = [(m(a & up) - m(~a & up), m(~a & up), q), (m(a & ~up) - m(~a & ~up), m(~a & ~up), 1 / q)]; S = [x for x, u in zip(S, (up, ~up)) if u.any()]; num = sum(np.conj(b * (e - 1)) * d for d, b, e in S); den = sum(abs(b * (e - 1)) ** 2 for d, b, e in S); return float(num.real / den), float(2 * abs(z[~a].mean())), float((-np.angle(z[~a].mean()) / 2 / np.pi / k * 24) % (24 / k)), len(T)


def boot(T, n=200, **k):
    g = T.groupby("town").indices; F = np.array(list(g)); G = np.random.default_rng(1); return np.quantile([part(T.iloc[np.concatenate([g[i] for i in G.choice(F, len(F))])], **k)[0] for _ in range(n)], [.025, .975])


def look(w):
    T = pd.read_parquet(B / "birthsun.parquet"); y = T.ch.str[:4].astype(int); real = T.real & ((y <= 2016) if w == "explore" else (y >= 2017)); N = ["natural", "induced", "cesarean before labor", "cesarean after labor began"]; O = {}
    def show(nm, q, b=True, **k): D = T[q]; r = part(D, **k); c = boot(D, 100, **k) if b else (np.nan, np.nan); O[nm] = [*r, *map(float, c)]; print(f"{nm:52s} R {r[0]:5.2f} ({c[0]:.2f} to {c[1]:.2f})  rhythm {100 * r[1]:.1f}%, peak {r[2]:.1f} h, births {r[3]}", flush=True)
    s = real & T.moved
    for i, nm in enumerate(N): show(nm + ", states that moved the clock", s & (T.kind == i), i < 2)
    show("natural, states that did not", real & ~T.moved & (T.kind == 0)); show("natural, same states, years without a change", ~T.real & T.moved & (T.kind == 0) & (T.off >= -28))
    n = s & (T.kind == 0); show("natural, clock forward (Oct/Nov)", n & (T.sign == 1)); show("natural, clock back (Feb)", n & (T.sign == -1)); show("natural, first child", n & (T.kids == 0), False); show("natural, has children", n & (T.kids > 0), False); show("natural, 12-hour rhythm", n, False, k=2)
    for a, b in ((0, 3), (3, 7), (7, 14), (14, 21), (21, 28)): D = T[n & ((T.off < 0) | T.off.between(a, b - 1))]; r = part(D, w=28); print(f"   days {a} to {b - 1} after: R {r[0]:.2f}  births after {int((D.off >= 0).sum())}")
    (OUT / f"look_{w}.json").write_text(json.dumps(O, indent=0), encoding="utf8")

MXCH = {"2021-04-04": 1, "2021-10-31": -1, "2022-04-03": 1, "2022-10-30": -1}
MXFAKE = {"2023-04-02": 1, "2023-10-29": -1, "2024-04-07": 1, "2024-10-27": -1, "2025-04-06": 1, "2025-10-26": -1}


def tablemx():
    """Mexico: the same table. No note of induced labor, so natural = every vaginal birth. Border states out (their border towns keep US dates)"""
    R = []
    for y in range(2021, 2026):
        T = pd.read_parquet(f"AUGUR_DATA/births_mx/mb{y}.parquet", columns=["date", "tt", "route", "plur", "weeks", "place", "kids", "town"]); d = pd.to_datetime(T.date.astype(str), format="%Y%m%d", errors="coerce"); h, m = T.tt // 100, T.tt % 100; T = T.assign(day=d, min=h * 60 + m)[d.notna() & h.between(0, 23) & m.between(0, 59) & (T.plur <= 1) & T.weeks.between(37, 41)]
        for c, sg in {**MXCH, **MXFAKE}.items():
            n = (T.day - pd.Timestamp(c)).dt.days
            if (k := n.between(-28, 27)).any(): Q = T[k]; R.append(pd.DataFrame(dict(ch=c, sign=sg, real=c in MXCH, off=n[k].astype("int8"), min=Q["min"].astype("int16"), st=(Q.town // 1000).astype("int8"), town=Q.town.astype("int32"), kind=np.select([Q.route == 1, Q.route == 3], [0, 3], 9).astype("int8"), kids=Q.kids.astype("int8"), place=Q.place.astype("int8"))))
    R = pd.concat(R, ignore_index=True); R = R[~R.st.isin([2, 5, 8, 19, 28])]; R["moved"] = ~R.st.isin([23, 26]); R.to_parquet(B / "birthsun_mx.parquet"); print(len(R), R.groupby(["real", "moved", "kind"]).size().unstack().to_string())


def mexico():
    T = pd.read_parquet(B / "birthsun_mx.parquet"); O = {}
    for nm, q in (("vaginal, states that moved the clock", T.real & T.moved & (T.kind == 0)), ("cesarean, states that moved the clock", T.real & T.moved & (T.kind == 3)), ("vaginal, Sonora and Quintana Roo", T.real & ~T.moved & (T.kind == 0)), ("vaginal, same states, 2023 to 2025", ~T.real & T.moved & (T.kind == 0)), ("cesarean, same states, 2023 to 2025", ~T.real & T.moved & (T.kind == 3))):
        D = T[q]; r = part(D); c = boot(D, 100); O[nm] = [*r, *map(float, c)]; print(f"{nm:45s} R {r[0]:5.2f} ({c[0]:.2f} to {c[1]:.2f})  rhythm {100 * r[1]:.1f}%, peak {r[2]:.1f} h, births {r[3]}", flush=True)
    (OUT / "look_mexico.json").write_text(json.dumps(O, indent=0), encoding="utf8")


def split(T, w=21, k=1, wt=None):
    """complex harmonics (2 x mean): the part tied to the sun S and the part tied to the wall clock C, least squares over forward and back changes"""
    T = T if wt is None else T; q = (T.off >= -w) & (T.off < w); z = harm(T, k)[q.values]; a = (T.off[q] >= 0).values; up = (T.sign[q] == 1).values; v = np.ones(len(z)) if wt is None else wt[q.values]; g = np.exp(-2j * np.pi * k / 24); m = lambda s: (z[s] * v[s]).sum() / v[s].sum(); A, D = [], []
    for u, e in ((up, g), (~up, 1 / g)):
        if u.any(): W = 1 / (1 / v[a & u].sum() + 1 / v[~a & u].sum()); A.append(W * abs(e - 1) ** 2); D.append(W * np.conj(e - 1) * (m(a & u) - m(~a & u)))
    S = sum(D) / sum(A); return 2 * S, 2 * (m(~a) - S)


def two():
    hr = lambda z: float(-np.angle(z) / 2 / np.pi * 24 % 24); O = {}
    X, Y = pd.read_parquet(B / "birthsun.parquet"), pd.read_parquet(B / "birthsun_mx.parquet")
    for nm, T, q in (("Brazil natural", X, X.real & X.moved & (X.kind == 0)), ("Brazil natural 2014-16", X, X.real & X.moved & (X.kind == 0) & (X.ch < "2017")), ("Brazil natural 2017-19", X, X.real & X.moved & (X.kind == 0) & (X.ch >= "2017")), ("Mexico vaginal", Y, Y.real & Y.moved & (Y.kind == 0)), ("Brazil induced", X, X.real & X.moved & (X.kind == 1)), ("Brazil cesarean before labor", X, X.real & X.moved & (X.kind == 2)), ("Brazil cesarean after labor began", X, X.real & X.moved & (X.kind == 3)), ("Mexico cesarean", Y, Y.real & Y.moved & (Y.kind == 3)),
                     ("no change: Brazil north", X, X.real & ~X.moved & (X.kind == 0)), ("no change: Brazil later years", X, ~X.real & X.moved & (X.kind == 0)), ("no change: Sonora, Quintana Roo", Y, Y.real & ~Y.moved & (Y.kind == 0)), ("no change: Mexico later years", Y, ~Y.real & Y.moved & (Y.kind == 0))):
        D = T[q].reset_index(drop=True); S, C = split(D); G = np.random.default_rng(2); K = [split(D, wt=G.poisson(1, len(D)).astype(float)) for _ in range(100)]; s = np.array([x[0] for x in K]); c = np.array([x[1] for x in K]); turn = np.sort((np.array([hr(x) for x in s]) - hr(S) + 12) % 24 - 12); r = (s / (s + c)).real
        O[nm] = dict(sun=abs(S), sun_lo=float(np.quantile(abs(s), .025)), sun_hi=float(np.quantile(abs(s), .975)), noise=float(np.sqrt((abs(s - S) ** 2).mean())), sun_hour=hr(S), h_lo=float(turn[2]), h_hi=float(turn[-3]), clock=abs(C), clock_hour=hr(C), R=float((S / (S + C)).real), R_lo=float(np.quantile(r, .025)), R_hi=float(np.quantile(r, .975)), n=len(D)); o = O[nm]
        print(f"{nm:34s} sun part {100 * o['sun']:4.1f}% (noise {100 * o['noise']:.1f}), peak {o['sun_hour']:4.1f} h ({o['h_lo']:+.1f} to {o['h_hi']:+.1f}) | clock part {100 * o['clock']:4.1f}%, peak {o['clock_hour']:4.1f} h | R {o['R']:.2f} ({o['R_lo']:.2f} to {o['R_hi']:.2f}) n {len(D)}", flush=True)
    (OUT / "two_clocks.json").write_text(json.dumps(O, indent=0), encoding="utf8")


if __name__ == "__main__": dict(table=table, look=lambda: look(sys.argv[2]), tablemx=tablemx, mexico=mexico, two=two)[sys.argv[1]]()
