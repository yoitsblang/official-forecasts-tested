"""F339: your flight leaves late, do you still make the connection?   python -m augur.connect load | pairs
Source: Bureau of Transportation Statistics, On-Time Performance of marketing carriers, monthly files."""
import sys, zipfile
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "fly"; DAY0 = pd.Timestamp("2022-12-31")
USE = {"FlightDate": "date", "Marketing_Airline_Network": "al", "Operating_Airline ": "op", "Origin": "o", "Dest": "x", "CRSDepTime": "cd", "DepDelay": "dd", "TaxiOut": "to", "ArrDelay": "ad", "CRSArrTime": "ca", "Cancelled": "can", "Diverted": "div", "CRSElapsedTime": "el", "AirTime": "air", "Distance": "dist", "Duplicate": "dup", "LateAircraftDelay": "la", "Tail_Number": "tail"}
hm = lambda v: (v // 100) * 60 + v % 100


def load(f):
    z = zipfile.ZipFile(f); n = next(i for i in z.namelist() if i.endswith(".csv")); t = pd.read_csv(z.open(n), usecols=list(USE), low_memory=False).rename(columns=USE); t = t[t.dup.fillna("N").eq("N") & t.el.notna()].drop(columns="dup"); d = (pd.to_datetime(t.date) - DAY0).dt.days
    dep, arr = hm(t.cd), hm(t.ca); t["dep"] = (d * 1440 + dep).astype("int32"); t["arr"] = (d * 1440 + arr + 1440 * ((dep + t.el - arr) / 1440).round()).astype("int32"); t["day"] = d.astype("int16")        # minutes since the end of 2022, each in the local time of its airport
    t = t.drop(columns=["date", "cd", "ca"]); t[["can", "div"]] = t[["can", "div"]].astype(bool)
    for c in ("dd", "to", "ad", "el", "air", "dist", "la"): t[c] = t[c].astype("float32")
    for c in ("al", "op", "o", "x", "tail"): t[c] = t[c].astype("category")
    g = D / "p"; g.mkdir(exist_ok=True); t.to_parquet(g / (Path(f).stem + ".parquet")); return len(t)


def month(i):
    """All flights of month i (0 = January 2023)."""
    return pd.read_parquet(D / f"p/m{2023 + i // 12}_{i % 12 + 1}.parquet").pipe(lambda t: t.astype({c: str for c in ("al", "op", "o", "x", "tail") if c in t}))


def pairs(i, seed=7, width=30):
    """For each flight and each half hour of layover one onward flight of the same airline, drawn at random."""
    t = month(i); r = np.random.default_rng(seed + i); q = t.groupby(["al", "o"]).size() / t.day.nunique(); hub = q[q >= 50].index; key = {k: j for j, k in enumerate(hub)}; K = lambda a, b: np.array([key.get(v, -1) for v in zip(a, b)], "int64")
    s = t.assign(k=K(t.al, t.o)); s = s[s.k >= 0]; s["v"] = s.k * 10**7 + s.dep; s = s.sort_values("v", ignore_index=True); s = inbound(s, t); f = t[~t.can].assign(k=lambda z: K(z.al, z.x)); f = f[(f.k >= 0) & f.dd.notna()].reset_index(drop=True); O = []; v = s.v.values
    for b in range(5):
        lo = np.searchsorted(v, f.k * 10**7 + f.arr + 30 + b * width); hi = np.searchsorted(v, f.k * 10**7 + f.arr + 30 + (b + 1) * width); ok = hi > lo; j = np.where(ok, lo + (r.random(len(f)) * np.maximum(hi - lo, 1)).astype(int), 0)
        back = s.x.values[j] == f.o.values; j2 = np.where(ok, lo + (r.random(len(f)) * np.maximum(hi - lo, 1)).astype(int), 0); j = np.where(back, j2, j); ok &= s.x.values[j] != f.o.values; a = f[ok].copy(); w = s.iloc[j[ok]]
        a["hub"] = a.x; a["next"] = w.x.values; a["lay"] = w.dep.values - a.arr.values; a["dd2"] = w.dd.values; a["can2"] = w.can.values; a["la2"] = w.la.values; a["dep2"] = w.dep.values; a["same"] = (w["tail"].values == a["tail"].values) & (a["tail"] != "nan").values if "tail" in a else False; a["parr"], a["pdd"], a["pad"], a["pel"] = (w[c].values for c in ("parr", "pdd", "pad", "pel")); a["n2"] = (hi - lo)[ok]; a["bin"] = b; O.append(a)
    a = pd.concat(O, ignore_index=True); a["gap"] = a.lay + a.dd2 - a.ad; bad = a["div"] | a.ad.isna(); a.loc[bad, "gap"] = -999; a.loc[a.can2, "gap"] = -999; a["made"] = a.gap >= 30; a["left"] = a.lay - a.dd; a["i"] = i
    a["now"] = a.arr - a.el + a.dd        # the moment flight 1 leaves the gate, in the hub's local time
    q = a.parr - a.pel; gone = q + a.pdd <= a.now; there = a.parr + a.pad <= a.now; a["ist"] = np.where(a.parr.isna() | a.same, -1, np.where(there, 3, np.where(gone, 2, np.where(q < a.now, 1, 0)))).astype("int8")      # the plane of flight 2: -1 not known, 0 not due out yet, 1 late at its gate, 2 on its way, 3 at the hub
    a["ilate"] = np.select([there, gone, q < a.now], [a.pad, a.pdd, a.now - q], 0.).astype("float32"); a["turn"] = (a.dep2 - a.parr).astype("float32"); a["board"], a["bcan"] = board(s, a); return a.drop(columns=["x", "can", "k", "la", "v"], errors="ignore")


def inbound(s, t):
    """For each departure from a hub: the last arrival there of the same plane, up to 10 hours before."""
    p = t[~t.can & t.ad.notna() & (t["tail"] != "nan")][["tail", "x", "arr", "dd", "ad", "el"]].rename(columns={"x": "o", "dd": "pdd", "ad": "pad", "el": "pel"}); p["parr"] = p.arr.astype("float32"); p["arr"] = p.arr.astype("int64"); u = s.assign(row=np.arange(len(s)), dep_=s.dep.astype("int64")).sort_values("dep_")
    u = pd.merge_asof(u, p.sort_values("arr").rename(columns={"arr": "arr_"}), left_on="dep_", right_on="arr_", by=["tail", "o"], tolerance=600); u.loc[u["tail"] == "nan", ["parr", "pdd", "pad", "pel"]] = np.nan; return u.sort_values("row", ignore_index=True)


def board(s, a, back=120):
    """What the hub's departure board shows at that moment: mean delay (0 to 180) of the airline's flights that were due out in the last two hours. A flight still at the gate counts with the delay it has by then. Also the share cancelled."""
    B = 10; z = s.assign(d=s.dd.clip(0, 180)); out = np.full(len(a), np.nan); can = np.full(len(a), np.nan)
    for k, w in z.groupby("k"):
        ix = np.flatnonzero(a.k.values == k)
        if not len(ix): continue
        dep, d, c = w.dep.values.astype(float), w.d.values.astype(float), w.can.values; now = np.floor(a.now.values[ix] / B) * B; u, inv = np.unique(now, return_inverse=True); L = np.searchsorted(dep, u - back); R = np.searchsorted(dep, u); m, q = np.full(len(u), np.nan), np.full(len(u), np.nan)
        for i, (l, r_) in enumerate(zip(L, R)):
            if r_ - l >= 5:
                live = ~c[l:r_]; e = np.minimum(np.where(np.isnan(d[l:r_]), 0, d[l:r_]), u[i] - dep[l:r_]); q[i] = 1 - live.mean()
                if live.any(): m[i] = e[live].mean()
        out[ix] = m[inv]; can[ix] = q[inv]
    return out.astype("float32"), can.astype("float32")


COLS = ["al", "op", "o", "hub", "next", "day", "lay", "dd", "ad", "dd2", "can2", "la2", "el", "dist", "arr", "dep2", "gap", "made", "bin", "board", "bcan", "div", "n2", "i", "same", "ist", "ilate", "turn"]


def build(i):
    g = D / "q"; g.mkdir(exist_ok=True); f = g / f"q{i:02d}.parquet"
    if not f.exists(): pairs(i)[COLS].to_parquet(f)
    return f



LATE = 15; YEARS = {"2023": range(0, 12), "2024": range(12, 24), "2025": range(24, 36), "2026": range(36, 46)}


def get(months, late=True, cols=None):
    """Pairs of these months, only those whose first flight left 15+ minutes late (and under 5 hours) unless late=False."""
    O = []
    for i in months:
        t = pd.read_parquet(D / f"q/q{i:02d}.parquet", columns=cols and list(set(cols) | {"dd"}))
        for c in ("al", "op", "o", "hub", "next"):
            if c in t: t[c] = pd.Categorical(t[c], categories=CATS.get(c)) if c in CATS else t[c].astype("category")
        O.append(t[(t.dd >= LATE) & (t.dd < 300)] if late else t)
    return pd.concat(O, ignore_index=True)


def feats(t):
    x = pd.DataFrame({"left": t.lay - t.dd, "lay": t.lay, "dd": t.dd, "el": t.el, "dist": t.dist, "slack": t.el - t.dist / 7.5, "hour": (t.arr // 60) % 24, "dow": t.day % 7, "season": t.i % 12, "board": t.board}).astype("float32")
    if "ist" in t: x["ist"], x["ilate"], x["turn"], x["free"] = t.ist.astype("float32"), t.ilate.where(t.ist > 0), t.turn.where(t.ist >= 0), (t.turn - t.ilate).where(t.ist >= 0)
    for c in ("al", "hub"): x[c] = pd.Categorical(t[c], categories=CATS[c])
    return x


NEED = ["al", "hub", "day", "lay", "dd", "el", "dist", "arr", "board", "made", "i"]
NEED2 = NEED + ["same", "ist", "ilate", "turn"]
CATS = {"al": ["AA", "AS", "B6", "DL", "F9", "G4", "HA", "NK", "UA", "WN", "MQ"], "hub": sorted("ATL AUS BDL BNA BOS BUR BWI CLE CLT CMH DAL DCA DEN DFW DTW EWR FLL HNL HOU IAD IAH IND JFK LAS LAX LGA MCI MCO MDW MIA MKE MSP MSY OAK OGG ORD PDX PHL PHX PIT RDU RSW SAN SAT SEA SFB SFO SJC SJU SLC SMF SNA STL TPA PIE AZA KOA LIH ANC".split())}
PAR = {"objective": "binary", "learning_rate": .08, "num_leaves": 63, "min_data_in_leaf": 2000, "feature_fraction": .8, "num_threads": 2, "verbose": -1, "monotone_constraints": None}


def fit(t, seed=1, rounds=250, most=3_000_000, drop=()):
    import lightgbm as lgb
    if len(t) > most: t = t.sample(most, random_state=seed)
    x = feats(t).drop(columns=list(drop)); p = PAR | {"seed": seed, "monotone_constraints": [1 if c in ("left", "lay") else -1 if c == "dd" else 0 for c in x.columns]}
    return lgb.train(p, lgb.Dataset(x, t.made.astype(int)), rounds)


def rulers(tr, te):
    """(a) the sum with the share that each side had, (b) a table by layover minus delay in steps of 10 minutes."""
    f = lambda t: (t.lay - t.dd >= 30).astype(int); g = lambda t: ((t.lay - t.dd) // 10).clip(-20, 17); a = tr.made.groupby(f(tr)).mean(); b = tr.made.groupby(g(tr)).agg(["sum", "size"]); b = (b["sum"] + 1) / (b["size"] + 2)
    return f(te).map(a).values, g(te).map(b).fillna(b.iloc[0]).values


ll = lambda y, p: -np.where(y, np.log(np.clip(p, 1e-5, 1)), np.log(np.clip(1 - p, 1e-5, 1)))


def judge(te, P, B=2000, seed=3):
    """Log loss of each forecast; gain of ours against each other one, whole days resampled."""
    y = te.made.values; L = {k: ll(y, p) for k, p in P.items()}; r = np.random.default_rng(seed); d = te.day.values; u, inv = np.unique(d, return_inverse=True); S = {k: np.bincount(inv, v) for k, v in L.items()}; W = r.multinomial(len(u), np.ones(len(u)) / len(u), B); out = {"n": len(te), "logloss": {k: round(float(v.mean()), 4) for k, v in L.items()}}
    for k in L:
        if k != "ours": g = 1 - (W @ S["ours"]) / (W @ S[k]); out["gain against " + k] = [round(100 * float(1 - S["ours"].sum() / S[k].sum()), 1), *(round(100 * float(q), 1) for q in np.percentile(g, [2.5, 97.5]))]
    q = pd.cut(P["ours"], np.arange(0, 1.01, .1), include_lowest=True); out["calibration"] = [[round(float(a), 3), round(float(b), 3), int(n)] for a, b, n in zip(pd.Series(P["ours"]).groupby(q).mean(), pd.Series(y).groupby(q).mean(), pd.Series(y).groupby(q).size())]
    return out


def facts(months):
    """Questions A to E, one month at a time."""
    A, B, C, E, H, X = [], [], [], [], [], []; db = [-90, 0, 15, 30, 45, 60, 90, 120, 180, 300]; gb = list(range(-60, 181, 10)); s = lambda g, **k: g.agg(**k).reset_index()
    for i in months:
        t = pd.read_parquet(D / f"q/q{i:02d}.parquet"); t["late2"] = t.dd2 >= 15; t["m20"] = t.gap >= 20; t["m45"] = t.gap >= 45; t["h"] = (t.arr // 60) % 24; t["gain"] = t.dd - t.ad
        f = t.drop_duplicates(["al", "o", "hub", "day", "arr", "dd", "ad"]); l = f[(f.dd >= 15) & (f.dd < 300) & f.ad.notna()]
        A += [s(l.assign(what=n, v=k.astype(str)).groupby(["what", "v"]), n=("gain", "size"), gain=("gain", "sum"), all10=("gain", lambda x: (x >= 10).sum()), worse=("gain", lambda x: (x < 0).sum())) for n, k in {"all": pd.Series("all", l.index), "delay": pd.cut(l.dd, db, right=False), "miles": pd.cut(l.dist, [0, 300, 500, 800, 1200, 1800, 6000]), "airline": l.al, "hub": l.hub, "hour": l.h // 3 * 3}.items()]
        lt = t[(t.dd >= 15) & (t.dd < 300)].copy(); lt["left"] = lt.lay - lt.dd; lt["lb"] = (lt.left // 10 * 10).clip(-60, 150)
        B.append(s(lt.groupby("lb"), n=("made", "size"), made=("made", "sum"), m20=("m20", "sum"), m45=("m45", "sum"), can2=("can2", "sum"), late2=("late2", "sum"))); B[-1]["i"] = i
        C.append({"i": i, "n": len(t), "late2": t.late2.sum(), "can2": t.can2.sum(), "late1": len(lt), "late1late2": lt.late2.sum(), "saved": ((lt.left < 30) & lt.made).sum(), "sumno": (lt.left < 30).sum(), "lost": ((lt.left >= 30) & ~lt.made).sum(), "sumyes": (lt.left >= 30).sum(), "saved_by_air": ((lt.left < 30) & lt.made & (lt.lay - lt.ad >= 30)).sum(), "saved_by_wait": ((lt.left < 30) & lt.made & (lt.lay - lt.ad < 30)).sum()})
        t["q"] = t.lay // 15 * 15; X.append(s(t.groupby(["i", "al", "hub", "q", "h"]), n=("made", "size"), made=("made", "sum"), can2=("can2", "sum")))
        H.append(s(lt[lt.left.between(0, 60)].assign(lb=lambda z: z.left // 10 * 10).groupby(["i", "al", "hub", "lb"]), n=("made", "size"), made=("made", "sum")))
    g = lambda L, by: pd.concat(L).groupby(by, as_index=False).sum(numeric_only=True)
    return {"A": g(A, ["what", "v"]), "B": g(B, "lb").drop(columns="i"), "C": pd.DataFrame(C), "E": pd.concat(X), "D": pd.concat(H)}


def summary(F, H=None):
    """Numbers of questions A to E for the months in F."""
    A = F["A"].copy(); A["gain_min"] = (A.gain / A.n).round(1); A["made_up_10"] = (100 * A.all10 / A.n).round(1); A["worse"] = (100 * A.worse / A.n).round(1); B = F["B"].copy()
    for c in ("made", "m20", "m45", "can2", "late2"): B[c] = (100 * B[c] / B.n).round(1)
    C = F["C"].sum(); o = {"A": {w: {r.v: [int(r.n), r.gain_min, r.made_up_10, r.worse] for r in g.itertuples()} for w, g in A.groupby("what")}, "B": {int(r.lb): [int(r.n), r.made, r.m20, r.m45, r.can2, r.late2] for r in B.itertuples()}}
    o["C"] = {"late2_all": C.late2 / C.n, "can2_all": C.can2 / C.n, "late2_if_late1": C.late1late2 / C.late1, "sum_says_no_but_made": C.saved / C.sumno, "sum_says_yes_but_missed": C.lost / C.sumyes, "saved_by_air": C.saved_by_air / C.saved, "saved_by_wait": C.saved_by_wait / C.saved, "by_month_no_but_made": (F["C"].saved / F["C"].sumno).round(3).tolist()}
    E = F["E"]; E = E.assign(ok=E.n - E.can2); g = lambda by: (lambda z: (z.made / z.n).round(4))(E.groupby(by)[["made", "n"]].sum()); o["E"] = {"by_layover": g("q").to_dict(), "by_layover_hour": {f"{h}": v.droplevel(0).to_dict() for h, v in g([E.h // 3 * 3, "q"]).groupby(level=0)}, "by_layover_airline": {h: v.droplevel(0).to_dict() for h, v in g(["al", "q"]).groupby(level=0)}, "by_month_60": g([E.i, "q"]).xs(60, level=1).round(3).tolist()}
    D_ = F["D"]; w = D_.groupby("lb")[["made", "n"]].sum(); w = (w.made / w.n); D_ = D_.assign(e=D_.n * D_.lb.map(w)); k = D_.groupby(["al", "hub"])[["made", "e", "n"]].sum(); k = k[k.n >= 1000]; k["edge"] = 100 * (k.made - k.e) / k.n; o["D"] = {f"{a} {h}": [int(r.n), round(r.edge, 1)] for (a, h), r in k.sort_values("edge").iterrows()}
    k2 = D_.groupby("al")[["made", "e", "n"]].sum(); o["D_airline"] = {a: [int(r.n), round(100 * (r.made - r.e) / r.n, 1)] for a, r in k2.iterrows()}
    return o


def practice():
    import json
    out = {}
    for y in ("2023", "2024"): out[y] = summary(facts(YEARS[y])); print(y, json.dumps(out[y]["C"], default=float), flush=True)
    from scipy.stats import spearmanr
    a, b = out["2023"]["D"], out["2024"]["D"]; k = sorted(set(a) & set(b)); out["hub_rank"] = [len(k), round(float(spearmanr([a[x][1] for x in k], [b[x][1] for x in k])[0]), 2)]
    tr, te = get(YEARS["2023"], cols=NEED), get(YEARS["2024"], cols=NEED); ours = fit(tr); P = dict(zip(("sum", "table"), rulers(tr, te))); P["noboard"] = fit(tr, drop=["board"]).predict(feats(te).drop(columns="board")); P["ours"] = ours.predict(feats(te)); out["forecast"] = judge(te, P); near = (te.lay - te.dd).between(-30, 60).values
    out["forecast_near"] = judge(te[near], {k: v[near] for k, v in P.items()}); out["importance"] = dict(zip(ours.feature_name(), ours.feature_importance("gain").round().tolist()))
    f = Path("research/connect/practice.json"); f.write_text(json.dumps(out, indent=1, default=float), encoding="utf8"); print(json.dumps({k: v for k, v in out.items() if k not in YEARS}, default=float))


# The small forecast for the page: a sum of effects, so that it runs in a browser.
KN = {"left": [-120, -60, -30, -15, 0, 10, 20, 30, 40, 50, 65, 90, 130, 165], "dd": [15, 30, 60, 120, 240], "board": [0, 5, 10, 20, 35, 60], "el": [60, 100, 150, 220, 330], "free": [-90, -30, 0, 20, 35, 50, 70, 120, 240]}; HB = [0, 9, 12, 15, 18, 21]


def hat(v, k):
    """Weights of the two neighbouring knots."""
    v = np.clip(np.asarray(v, float), k[0], k[-1]); j = np.clip(np.searchsorted(k, v, "right") - 1, 0, len(k) - 2); k = np.asarray(k, float); w = (v - k[j]) / (k[j + 1] - k[j]); return j, w


def design(t, names, plane=False):
    from scipy.sparse import coo_matrix
    n = len(t); R, C, V = [], [], []; o = 0; r = np.arange(n)
    def put(c, v): R.append(r); C.append(o + c); V.append(v)
    L, lw = hat(t.lay - t.dd, KN["left"]); ist = t.ist.values.astype(int) if plane else None; bd = t.board.astype(float); no = bd.isna().values; Bj, bw = hat(bd.fillna(0), KN["board"])
    put(L, 1 - lw); put(L + 1, lw); o = len(KN["left"])
    m = 14
    for a_, wa in ((L, 1 - lw), (L + 1, lw)):
        for c_, wc in ((Bj, 1 - bw), (Bj + 1, bw)): put(a_ * 6 + c_, np.where(no, 0, wa * wc))
    o += m * 6; j, w = hat(t.dd, KN["dd"]); put(j, 1 - w); put(j + 1, w); o += 5; j, w = hat(t.el, KN["el"]); put(j, 1 - w); put(j + 1, w); o += 5
    put(np.searchsorted(HB, (t.arr.values // 60) % 24, "right") - 1, np.ones(n)); o += len(HB); put(t.i.values % 12, np.ones(n)); o += 12
    k = pd.Series(t.al.astype(str).values + " " + t.hub.astype(str).values).map({x: i for i, x in enumerate(names)}); put(k.fillna(0).astype(int).values, k.notna().astype(float).values); o += len(names)
    if plane:      # minutes between the expected arrival of flight 2's plane and its departure, by minutes left; only where the plane is known and late, on its way or there
        ok = ist > 0; Fj, fw = hat(np.where(ok, np.nan_to_num((t.turn - t.ilate).values), 0), KN["free"]); m = len(KN["free"])
        for a_, wa in ((L, 1 - lw), (L + 1, lw)):
            for c_, wc in ((Fj, 1 - fw), (Fj + 1, fw)): put(a_ * m + c_, np.where(ok, wa * wc, 0))
        o += 14 * m; put(np.where(ist < 0, 0, ist), np.ones(n)); o += 4
    return coo_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), (n, o)).tocsr()


def small(t, most=1_500_000, plane=False):
    from sklearn.linear_model import LogisticRegression
    if len(t) > most: t = t.sample(most, random_state=2)
    names = sorted((t.al.astype(str) + " " + t.hub.astype(str)).unique()); X = design(t, names, plane); m = LogisticRegression(C=3, max_iter=300).fit(X, t.made); return {"plane": plane, "names": names, "w": m.coef_[0], "b": float(m.intercept_[0])}


def small_p(m, t): return 1 / (1 + np.exp(-(design(t, m["names"], m.get("plane", False)) @ m["w"] + m["b"])))


def exam():
    """Once: January 2025 to October 2026. Forecasts fitted on 2023 and 2024 only."""
    import json
    from scipy.stats import spearmanr
    old = json.load(open("research/connect/practice.json", encoding="utf8")); out = {}; tr = get(list(YEARS["2023"]) + list(YEARS["2024"]), cols=NEED); big, nob, sm = fit(tr), fit(tr, drop=["board"]), small(tr)
    json.dump({"names": sm["names"], "w": [round(float(v), 4) for v in sm["w"]], "b": sm["b"], "KN": KN, "HB": HB}, open("research/connect/small.json", "w"))
    for y in ("2025", "2026"):
        o = out[y] = summary(facts(YEARS[y])); te = get(YEARS[y], cols=NEED); P = dict(zip(("sum", "table"), rulers(tr, te))); P["noboard"] = nob.predict(feats(te).drop(columns="board")); P["small"] = small_p(sm, te); P["ours"] = big.predict(feats(te)); o["forecast"] = judge(te, P); o["small"] = judge(te, {"sum": P["sum"], "table": P["table"], "ours": P["small"]})
        ref = old["2024"]["D"]; k = sorted(set(ref) & set(o["D"])); o["hub_rank"] = [len(k), round(float(spearmanr([ref[x][1] for x in k], [o["D"][x][1] for x in k])[0]), 2)]
    e = lambda y: out[y]; C = {}; Y = ("2025", "2026"); inr = lambda f, lo, hi: all(lo <= f(e(y)) <= hi for y in Y); lay = lambda o, q: o["E"]["by_layover"][q]; H = lambda o, h, q: o["E"]["by_layover_hour"][str(h)][q]; B = lambda o, l: o["B"][l][1]
    C[1] = inr(lambda o: o["C"]["sum_says_no_but_made"], .29, .40); C[2] = inr(lambda o: o["C"]["sum_says_yes_but_missed"], .03, .07); C[3] = inr(lambda o: o["C"]["saved_by_wait"], .55, .75)
    C[4] = inr(lambda o: o["A"]["all"]["all"][1], 2.5, 7) and inr(lambda o: o["A"]["all"]["all"][2], 35, 48); C[5] = inr(lambda o: o["C"]["late2_if_late1"] - o["C"]["late2_all"], .08, 1); C[6] = inr(lambda o: B(o, 0), 31, 45) and inr(lambda o: B(o, 30), 79, 90) and inr(lambda o: B(o, 50), 92, 99)
    C[7] = inr(lambda o: lay(o, 30), .72, .83) and inr(lambda o: lay(o, 60), .88, .94) and inr(lambda o: lay(o, 90), .92, .97); C[8] = inr(lambda o: H(o, 9, 60) - H(o, 18, 60), .04, 1); C[9] = inr(lambda o: o["hub_rank"][1], .8, 1); C[10] = inr(lambda o: o["D_airline"]["WN"][1] - o["D_airline"]["AA"][1], 6, 99)
    C[11] = inr(lambda o: o["forecast"]["gain against sum"][0], 14, 99) and inr(lambda o: o["forecast"]["gain against table"][0], 4.5, 99) and inr(lambda o: o["forecast"]["gain against table"][1], .001, 99); C[12] = inr(lambda o: o["forecast"]["gain against noboard"][0], 1.5, 99) and inr(lambda o: o["forecast"]["gain against noboard"][1], .001, 99)
    C[13] = inr(lambda o: o["small"]["gain against table"][0], 3.5, 99) and all(abs(x[0] - x[1]) <= .05 for y in Y for x in e(y)["small"]["calibration"]); out["claims"] = {k: bool(v) for k, v in C.items()}
    Path("research/connect/exam.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf8"); print(json.dumps(out["claims"]))
    for y in Y: print(y, json.dumps({"C": e(y)["C"], "A": e(y)["A"]["all"], "f": e(y)["forecast"], "s": e(y)["small"], "rank": e(y)["hub_rank"], "Dal": e(y)["D_airline"], "lay": e(y)["E"]["by_layover"]}, default=float))


def where(months):
    """Part 2: the chance by minutes left and by where flight 2's plane is. Without pairs on the same plane."""
    O = []
    for i in months:
        t = get([i], cols=NEED2 + ["dd2"]); t = t[~t.same]; free = t.turn - t.ilate; w = np.where(t.ist < 0, "not known", np.where(t.ist == 0, "not due out yet", np.where(free < 0, "lands after the departure", np.where(free < 20, "lands 0-19 min before", np.where(free < 35, "lands 20-34 min before", np.where(free < 50, "lands 35-49 min before", np.where(t.ist == 3, "at the hub", "lands 50+ min before"))))))); L = t.lay - t.dd
        O.append(pd.DataFrame({"plane": w, "left": np.select([L < -30, L < 0, L < 10, L < 20, L < 30, L < 45, L < 60], ["under -30", "-30 to -1", "0-9", "10-19", "20-29", "30-44", "45-59"], "60+"), "made": t.made}).groupby(["plane", "left"]).made.agg(["sum", "size"]))
    z = pd.concat(O).groupby(level=[0, 1]).sum(); z["share"] = (z["sum"] / z["size"]).round(4); return {p: {l: [float(r.share), int(r["size"])] for l, r in z.loc[p].iterrows()} for p in z.index.levels[0]}


def part2(tr_m, te_ms):
    f = lambda t: t[~t.same].reset_index(drop=True); tr = f(get(tr_m, cols=NEED2)); without = fit(tr[NEED]); big = fit(tr); s0, s1 = small(tr), small(tr, plane=True); out = {}
    for y, ms in te_ms.items():
        te = f(get(ms, cols=NEED2)); P = dict(zip(("sum", "table"), rulers(tr, te))); P["without"] = without.predict(feats(te[NEED])); P["ours"] = big.predict(feats(te)); o = out[y] = {"big": judge(te, P)}; o["small"] = judge(te, {"sum": P["sum"], "table": P["table"], "without": small_p(s0, te), "ours": small_p(s1, te)}); near = (te.lay - te.dd).between(-30, 44).values; o["near"] = judge(te[near], {k: v[near] for k, v in P.items()}); o["where"] = where(ms)
    return out, s1


def exam2():
    """Part 2, once: fitted on 2023 and 2024."""
    import json
    o, m = part2(list(YEARS["2023"]) + list(YEARS["2024"]), {y: YEARS[y] for y in ("2025", "2026")}); C = {}
    def sh(w, bins): return sum(w[b][0] * w[b][1] for b in bins) / sum(w[b][1] for b in bins)
    N = ["0-9", "10-19", "20-29"]; late, early = "lands after the departure", "lands 50+ min before"; al = lambda f: bool(all(f(o[y]) for y in o))
    C[14] = al(lambda q: sh(q["where"][late], N) >= .90); C[15] = al(lambda q: .33 <= sh(q["where"][early], N) <= .47); C[16] = al(lambda q: q["where"][late]["-30 to -1"][0] >= .80 and .05 <= q["where"][early]["-30 to -1"][0] <= .17)
    C[17] = al(lambda q: q["big"]["gain against without"][0] >= 8 and q["big"]["gain against table"][0] >= 13.5); C[18] = al(lambda q: q["small"]["gain against table"][0] >= 10.5 and all(abs(x[0] - x[1]) <= .05 for x in q["small"]["calibration"])); o["claims"] = C; o["shares 0-29"] = {y: {k: round(sh(o[y]["where"][k], N), 4) for k in o[y]["where"]} for y in ("2025", "2026")}
    Path("research/connect/exam2.json").write_text(json.dumps(o, indent=1), encoding="utf8"); print(json.dumps(C)); print(json.dumps(o["shares 0-29"], indent=0)); [print(y, k, {a: b for a, b in o[y][k].items() if a != "calibration"}) for y in ("2025", "2026") for k in ("big", "small", "near")]

if __name__ == "__main__":
    if sys.argv[1] == "practice": practice()
    if sys.argv[1] == "exam": exam()
    if sys.argv[1] == "exam2": exam2()
    if sys.argv[1] == "practice2":
        import json
        o, m = part2(YEARS["2023"], {"2024": YEARS["2024"]}); Path("research/connect/practice2.json").write_text(json.dumps(o, indent=1), encoding="utf8"); print(json.dumps(o))
    if sys.argv[1] == "build":
        for i in range(int(sys.argv[2]), int(sys.argv[3])):
            if (D / f"p/m{2023 + i // 12}_{i % 12 + 1}.parquet").exists(): print(build(i), flush=True)
    if sys.argv[1] == "load":
        for f in sorted((D / "raw").glob("m*.zip")):
            if not (D / "p" / (f.stem + ".parquet")).exists(): print(f.stem, load(f), flush=True)
