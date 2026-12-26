"""F329: which complained-about car part gets a recall within a year? (plan research/recalls/PLAN.md; Claude, 2026-12-25). python -m augur.recalls load | peek"""
from __future__ import annotations
import json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "recalls"; R = Path("research/recalls")


def lines(z, cols, names, chunk=400_000):
    with zipfile.ZipFile(D / z) as f, f.open(f.namelist()[0]) as h:
        for x in pd.read_csv(h, sep="\t", header=None, usecols=cols, dtype=str, quoting=3, encoding="latin-1", on_bad_lines="skip", chunksize=chunk): x = x[cols]; x.columns = names; yield x


def load():
    c = pd.concat(x[(x.kind.fillna("V") == "V") & x.yr.str.fullmatch(r"\d{4}", na=False)].drop(columns="kind") for x in lines("FLAT_CMPL.zip", [1, 3, 4, 5, 6, 8, 9, 10, 11, 16, 17, 45], "odi make model yr crash fire inj dead comp got miles kind".split())); c.to_parquet(D / "cmpl.parquet"); print("complaints", len(c))
    loadr()


def loadr():
    r = pd.concat(x for z in ("FLAT_RCL_PRE_2010.zip", "FLAT_RCL_POST_2010.zip") for x in lines(z, [1, 2, 3, 4, 6, 10, 11, 12, 13, 15, 19], "camp make model yr comp kind units told by got text".split())); r.to_parquet(D / "rcl.parquet"); print("recalls", len(r), r.got.min(), r.got.max())
    i = pd.concat(lines("FLAT_INV.zip", list(range(8)), "id make model yr comp mfr opened closed".split())); i.to_parquet(D / "inv.parquet"); print("investigations", len(i))


def peek():
    for f in ("cmpl", "rcl", "inv"): x = pd.read_parquet(D / f"{f}.parquet"); print(f, len(x)); print(x.tail(3).to_string()); print(x.comp.fillna("").str.split(":").str[0].value_counts().head(45).to_dict())
    c = pd.read_parquet(D / "cmpl.parquet"); print("rows with several parts:", c.comp.fillna("").str.contains(r"\||,(?! HYD| AIR| GAS| DIE| OTH| ELE)").mean(), "rows per complaint", len(c) / c.odi.nunique()); print(c.got.str[:4].value_counts().sort_index().tail(18).to_dict())


JOIN = {"ENGINE AND ENGINE COOLING": "ENGINE", "SERVICE BRAKES, HYDRAULIC": "SERVICE BRAKES", "SERVICE BRAKES, AIR": "SERVICE BRAKES", "SERVICE BRAKES, ELECTRIC": "SERVICE BRAKES", "FUEL SYSTEM, GASOLINE": "FUEL", "FUEL SYSTEM, OTHER": "FUEL", "FUEL SYSTEM, DIESEL": "FUEL",
        "FUEL/PROPULSION SYSTEM": "FUEL", "HYBRID PROPULSION SYSTEM": "FUEL", "VISIBILITY/WIPER": "VISIBILITY", "ELECTRONIC STABILITY CONTROL (ESC)": "STABILITY CONTROL", "ELECTRONIC STABILITY CONTROL": "STABILITY CONTROL", "TRACTION CONTROL SYSTEM": "STABILITY CONTROL"}
DROP = {"", "UNKNOWN OR OTHER", "EQUIPMENT", "CHILD SEAT", "COMMUNICATION", "OTHER", "NONE", "TRAILER HITCHES", "EQUIPMENT ADAPTIVE/MOBILITY", "TIRES", "FIRERELATED", "INTERIOR LIGHTING"}
KEY = ["make", "model", "yr", "part"]; EXAM = ("2023-01-01", "2024-01-01", "2025-01-01", "2025-12-19"); PRACT = ("2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01"); Y = pd.Timedelta(days=365)


def tidy(f):
    x = pd.read_parquet(D / f"{f}.parquet"); x["part"] = x.comp.fillna("").str.split(":").str[0].str.strip().replace(JOIN); x["yr"] = pd.to_numeric(x.yr, errors="coerce"); x = x[x.yr.between(1980, 2028) & ~x.part.isin(DROP) & x.make.notna() & x.model.notna()].copy(); x["yr"] = x.yr.astype(int)
    for c in ("got", "opened", "closed"):
        if c in x: x[c] = pd.to_datetime(x[c], format="%Y%m%d", errors="coerce")
    return x


def tables():
    c = tidy("cmpl"); c = c[c.got.notna()].drop_duplicates(["odi"] + KEY)
    for k in ("crash", "fire"): c[k] = (c[k] == "Y").astype(int)
    c["inj"] = pd.to_numeric(c.inj, errors="coerce").fillna(0).clip(0, 5) + pd.to_numeric(c.dead, errors="coerce").fillna(0).clip(0, 5); c["miles"] = pd.to_numeric(c.miles, errors="coerce").where(lambda v: v.between(1, 400000))
    r = tidy("rcl"); u = r.text.fillna("").str.upper(); tk = set(r.camp[u.str.contains("TAKATA") | (u.str.contains("INFLATOR") & u.str.contains("EXPLO|RUPTUR|HUMIDITY"))]); r = r[(r.kind == "V") & r.got.notna() & ~r.camp.isin(tk)].drop_duplicates(["camp"] + KEY); i = tidy("inv"); i = i[i.opened.notna()].drop_duplicates(["id"] + KEY); return c, r, i


def snap(c, r, i, S):
    """One row per cell as known on day S, and y = recalled in the 12 months after it."""
    S = pd.Timestamp(S); a = c[c.got < S]; w = a[a.got >= S - 2 * Y]; X = w.groupby(KEY).agg(n24=("odi", "size"), crash=("crash", "sum"), fire=("fire", "sum"), inj=("inj", "sum"), miles=("miles", "median")).reset_index(); X = X[(X.n24 >= 3) & (S.year - X.yr <= 20)]
    put = lambda q, k, n: X.join(q.rename(n), on=k)[n].fillna(0).values
    w1, w3 = w[w.got >= S - Y], w[w.got >= S - Y / 4]; X["n12"], X["n3"], X["nall"] = put(w1.groupby(KEY).size(), KEY, "a"), put(w3.groupby(KEY).size(), KEY, "a"), put(a.groupby(KEY).size(), KEY, "a"); K3, KM = ["make", "model", "yr"], ["make", "model", "part"]
    X["car12"], X["sib12"], X["make12"], X["mkpart12"] = put(w1.groupby(K3).size(), K3, "a"), put(w1.groupby(KM).size(), KM, "a"), put(w1.groupby("make").size(), "make", "a"), put(w1.groupby(["make", "part"]).size(), ["make", "part"], "a"); X["first"] = put((S - a.groupby(KEY).got.min()).dt.days, KEY, "a")
    o = i[(i.opened < S)]; op = o[o.closed.isna() | (o.closed >= S)]; op = op[op.opened >= S - 6 * Y]; X["inv"], X["invsib"], X["invold"] = put(op.groupby(KEY).id.nunique(), KEY, "a"), put(op.groupby(KM).id.nunique(), KM, "a"), put(o[o.closed < S].groupby(KEY).id.nunique(), KEY, "a")
    p = r[r.got < S]; q = p[p.got >= S - 2 * Y]; X["rec"], X["recsib"], X["recmk"], X["reccar"] = put(p.groupby(KEY).camp.nunique(), KEY, "a"), put(q.groupby(KM).camp.nunique(), KM, "a"), put(q.groupby(["make", "part"]).camp.nunique(), ["make", "part"], "a"), put(q.groupby(K3).camp.nunique(), K3, "a")
    X["since"] = X.join((S - p.groupby(KEY).got.max()).dt.days.rename("z"), on=KEY).z.values; X["age"] = S.year - X.yr; X["grow"] = np.log((X.n12 + 1) / (X.n24 - X.n12 + 1)); X["share"] = X.n12 / (X.car12 + 1); X["month"] = S.month
    f = r[(r.got >= S) & (r.got < S + Y)]; X["y"] = (put(f.groupby(KEY).camp.nunique(), KEY, "a") > 0).astype(int); X["S"] = S; return X.reset_index(drop=True)


FEAT = "n3 n12 n24 nall crash fire inj miles car12 sib12 make12 mkpart12 first inv invsib invold rec recsib recmk reccar since age grow share".split()


def panel():
    f = D / "panel.parquet"
    if not f.exists():
        from concurrent.futures import ThreadPoolExecutor
        t = tables(); pd.concat(ThreadPoolExecutor(5).map(lambda s: snap(*t, s), sorted([str(d.date()) for y in range(2008, 2026) for d in (pd.Timestamp(y, 1, 1), pd.Timestamp(y, 7, 1))] + ["2025-12-19"])), ignore_index=True).to_parquet(f)
    return pd.read_parquet(f)


def fit(P, S):
    import lightgbm as lgb
    from sklearn.linear_model import LogisticRegression
    S = pd.Timestamp(S); T = P[P.S + Y <= S]; parts = sorted(P.part.unique()); X = lambda q: q[FEAT].assign(part=pd.Categorical(q.part, parts)); mk = lambda q: lgb.LGBMClassifier(n_estimators=350, learning_rate=.03, num_leaves=24, min_child_samples=80, subsample=.8, subsample_freq=1, colsample_bytree=.6, reg_lambda=5, verbose=-1, random_state=7, n_jobs=6).fit(X(q), q.y)
    late = T.S >= T.S.max() - 3 * Y; lo = lambda m, q: np.log(np.clip(m.predict_proba(X(q))[:, 1], 1e-5, 1 - 1e-5) / (1 - np.clip(m.predict_proba(X(q))[:, 1], 1e-5, 1 - 1e-5))).reshape(-1, 1)
    # calibration on snapshots the first model has not seen: its training outcomes end before they begin
    m0 = mk(T[T.S + Y <= T.S[late].min()]); c = LogisticRegression(C=10).fit(lo(m0, T[late]), T.y[late]); m = mk(T); return lambda q: c.predict_proba(lo(m, q))[:, 1]


def look(Ss):
    from sklearn.metrics import roc_auc_score
    P = panel(); L = []
    for s in Ss: q = P[P.S == s].copy(); q["p"] = fit(P, s)(q); L.append(q)
    Z = pd.concat(L); top = lambda k: int(Z.sort_values(k, ascending=False).groupby("S").head(500).y.sum()); Z["r2"] = (Z.inv > 0) * 1e6 + Z.n12 + Z.n24 / 1e4; Z["r1"] = Z.n12 + Z.n24 / 1e4; hot = Z[Z.n12 >= 20]
    Z["band"] = pd.cut(Z.p, [0, .02, .05, .1, .2, 1]); B = Z.groupby("band").agg(n=("y", "size"), said=("p", "mean"), came=("y", "mean")); Z["t"] = Z.groupby("part").n12.transform(lambda v: v.rank(pct=True).mul(3).clip(upper=2.999).astype(int)); g = Z.groupby(["part", "t", Z.inv > 0]).y.agg(["mean", "size"]).unstack(); g = g[g["size"].notna().all(axis=1)]; w = g[("size", True)]
    O = dict(cells=len(Z), rate=round(Z.y.mean(), 4), hot=dict(n=len(hot), came=round(hot.y.mean(), 4)), top500=dict(ours=top("p"), most=top("r1"), inv_first=top("r2"), all=int(Z.y.sum())), auc=dict(ours=round(roc_auc_score(Z.y, Z.p), 4), most=round(roc_auc_score(Z.y, Z.r1), 4), inv=round(roc_auc_score(Z.y, Z.r2), 4)),
             bands={str(k): [int(v.n), round(v.said, 4), round(v.came, 4)] for k, v in B.iterrows()}, investigated=dict(n=int(w.sum()), came=round(float((g[("mean", True)] * w).sum() / w.sum()), 4), like=round(float((g[("mean", False)] * w).sum() / w.sum()), 4)),
             by={str(s.date()): dict(n=len(q), rate=round(q.y.mean(), 4), auc=round(roc_auc_score(q.y, q.p), 3), ours=int(q.nlargest(500, "p").y.sum()), most=int(q.nlargest(500, "r1").y.sum())) for s, q in Z.groupby("S")}); return O, Z


def practice(): O, _ = look(PRACT); (R / "practice.json").write_text(json.dumps(O, indent=1)); print(json.dumps(O, indent=1))
def exam(): O, Z = look(EXAM); Z.drop(columns="band").to_parquet(D / "exam_rows.parquet"); (R / "exam.json").write_text(json.dumps(O, indent=1)); print(json.dumps(O, indent=1))


def seal(S="2026-12-24"):
    """The coming twelve months: every cell with its chance, sealed; score after December 24, 2027 with `score`."""
    import hashlib
    out = Path("ledger/world2027/recalls_2026-12-25.json"); assert not out.exists(), "already sealed"
    q = snap(*tables(), S); P = panel(); q["p"] = fit(P, S)(q); q = q.sort_values("p", ascending=False); rows = [[a, b, int(c), d, round(float(e), 4), int(f), int(g), int(h)] for a, b, c, d, e, f, g, h in q[KEY + ["p", "n12", "inv", "rec"]].values]
    j = dict(sealed="2026-12-25", window=[S, str((pd.Timestamp(S) + Y).date())], fields=KEY + ["chance", "complaints_12m", "open_investigations", "earlier_recalls"], expected=round(float(q.p.sum()), 1), rows=rows); j["sha256"] = hashlib.sha256(json.dumps(rows).encode()).hexdigest(); out.write_text(json.dumps(j, separators=(",", ":")), encoding="utf8"); print(len(rows), "cells, expected", j["expected"], j["sha256"][:12]); print(q[KEY + ["p", "n12", "inv", "rec", "recsib"]].head(25).to_string(index=False))


def score():
    """After the window: download the recall files anew, `loadr`, then this."""
    j = json.loads(Path("ledger/world2027/recalls_2026-12-25.json").read_text(encoding="utf8")); _, r, _ = tables(); a, b = map(pd.Timestamp, j["window"]); f = r[(r.got >= a) & (r.got < b)]; have = set(map(tuple, f[KEY].values)); q = pd.DataFrame(j["rows"], columns=j["fields"]); q["y"] = [tuple(x) in have for x in q[KEY].values]
    print("top 500:", int(q.head(500).y.sum()), "expected", round(q.head(500).chance.sum(), 1), "| most complaints:", int(q.nlargest(500, "complaints_12m").y.sum()), "| all", int(q.y.sum()), "expected", j["expected"])


if __name__ == "__main__": globals()[sys.argv[1]]()
