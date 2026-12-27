"""Who pays more after the next revaluation, told a year ahead from home sales (F368)   python -m augur.reval27 build 2022 2023 | practice | exam | stamford
Plan: research/reval27/PLAN.md. Files and town names come from augur/cthouse.py (no owner, address or map place is loaded)."""
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from .cthouse import D, KEY, towns, year

R = Path("research/reval27"); Q = DATA / "reval27"


def sold(Y, C):
    """sales in the twelve months before October 1 of Y, each beside the value the home had then (the old one)"""
    a, b = pd.Timestamp(f"{Y - 1}-10-01"), pd.Timestamp(f"{Y}-10-01"); old = year(Y); old = old[old.code.isin(C)]; k = old[~old.duplicated(KEY, keep=False) & old[KEY].notna().all(axis=1)].set_index(KEY)[["v", "hood"]]; P = [old[(old.date >= a) & (old.date < b)]]
    n = year(Y + 1) if (D / f"homes_{Y + 1}.parquet").exists() else None
    if n is not None:      # sales the old file did not have yet; the home's OLD value is looked up, the new one is thrown away
        n = n[n.code.isin(C) & (n.date >= a) & (n.date < b)].drop(columns=["v", "hood", "a"]).join(k, on=KEY); P.append(n[n.v.notna() & ~n.duplicated(KEY, keep=False)])
    s = pd.concat(P); s = s[(s.price >= 40000) & s.q.isin(["Q", "QUALIFIED", "Y", "YES", "TRUE", "1"])].drop_duplicates(KEY + ["date", "price"]); s["m"] = (s.date - b).dt.days / 30.4; s["g"] = np.log(s.price / s.v); return s[s.g.abs() < 2].reset_index(drop=True)


def build(Y):
    T = towns(); C = [c for c, (_, n) in T.items() if n == (Y + 5 if Y == 2022 else Y)]; old, new = year(Y), year(Y + 1); m0, m1 = old.groupby("code").v.median(), new.groupby("code").v.median(); C = [c for c in C if c in m0 and c in m1 and m1[c] / m0[c] > 1.08]
    u = lambda d: d[d.code.isin(C) & ~d.duplicated(KEY, keep=False) & d[KEY].notna().all(axis=1)]; h = u(old).drop(columns=["price", "date", "pprice", "pdate", "q", "a"], errors="ignore").merge(u(new)[KEY + ["v"]].rename(columns=dict(v="v1")), on=KEY); h["r"] = np.log(h.v1 / h.v); h["rise"] = h.groupby("code").r.transform("median"); h["r"] = (h.r - h.rise).clip(-.7, .7); s = sold(Y, C); h["Y"] = s["Y"] = Y
    h["sold"] = pd.MultiIndex.from_frame(h[KEY]).isin(pd.MultiIndex.from_frame(s[KEY])); Q.mkdir(parents=True, exist_ok=True); h.to_parquet(Q / f"homes_{Y}.parquet"); s.to_parquet(Q / f"sold_{Y}.parquet"); print(Y, "towns", h.code.nunique(), "homes followed", len(h), "sales before", len(s), flush=True)


def cols(h, med): return np.c_[np.log(h.v) - med[0], np.log(h.area) - med[1], (h.ayb.where(h.ayb > 1600).fillna(med[2]) - med[2]).clip(-120, 80) / 50]


def local(s, h, k_type=10., k_hood=8., ridge=20., parts=False):
    """what the town's own sales say: type, then neighborhood, held back when few, and straight lines for value, size, age. Returned for every home, middle = 0"""
    if len(s) < 15: return ({}, {}, [0, 0, 0], [0, 0, 0], 0.) if parts else np.zeros(len(h))
    med = [np.log(h.v).median(), np.log(h.area).median(), h.ayb[h.ayb > 1600].median()]; X, H = cols(s, med), cols(h, med); g = s.g.values - np.median(s.g); g = np.clip(g, -.8, .8); keep = np.abs(g - np.median(g)) < 3 * 1.4826 * np.median(np.abs(g - np.median(g))) + 1e-9; s, X, g = s[keep], X[keep], g[keep]
    t, hd = s.type.values, (s.type + "|" + s.hood).values; f = np.zeros(len(g)); A, B, w = {}, {}, np.zeros(3)
    for _ in range(12):
        e = pd.Series(g - f + np.array([A.get(x, 0) for x in t])); A = (e.groupby(t).sum() / (e.groupby(t).size() + k_type)).to_dict(); f = np.array([A[x] for x in t]) + np.array([B.get(x, 0) for x in hd]) + X @ w
        e = pd.Series(g - f + np.array([B.get(x, 0) for x in hd])); B = (e.groupby(hd).sum() / (e.groupby(hd).size() + k_hood)).to_dict(); f = np.array([A[x] for x in t]) + np.array([B[x] for x in hd]) + X @ w
        w = np.linalg.solve(X.T @ X + ridge * np.eye(3) * .3, X.T @ (g - f + X @ w)); f = np.array([A[x] for x in t]) + np.array([B[x] for x in hd]) + X @ w
    p = h.type.map(A).fillna(0).values + (h.type + "|" + h.hood).map(B).fillna(0).values + H @ w
    if parts: return A, B, list(w), med, float(np.median(p))
    return p - np.median(p)


def frame(years):
    h = pd.concat([pd.read_parquet(Q / f"homes_{y}.parquet") for y in years], ignore_index=True); s = pd.concat([pd.read_parquet(Q / f"sold_{y}.parquet") for y in years], ignore_index=True); s["g"] -= monthly() * s.m; h["hood"], s["hood"] = h.hood.fillna(""), s.hood.fillna(""); h = h[h.groupby("code").r.transform("size") >= 300].reset_index(drop=True)      # a town with fewer homes followed says little
    h["loc"], h["ns"] = 0., 0
    for c, x in h.groupby("code"): t = s[s.code == c]; h.loc[x.index, "loc"] = local(t, x); h.loc[x.index, "ns"] = len(t)
    g = h.groupby("code"); h["lv"], h["la"], h["ag"] = np.log(h.v) - g.v.transform(lambda z: np.log(z).median()), np.log(h.area) - g.area.transform(lambda z: np.log(z).median()), (h.ayb.where(h.ayb > 1600) - g.ayb.transform("median")).fillna(0).clip(-150, 100) / 50
    h["condo"], h["multi"] = (h.type == "condo") * 1., (h.type == "multi") * 1.; h["w"] = 1 / g.r.transform("size"); return h, s


def monthly(): return 0.006      # common rise of prices a month, only used to line up sales of one year; set in the practice


PAT = ["lv", "la", "ag", "condo", "multi"]


def fit(h, use):
    X, w = design(h, use), h.w.values; return np.linalg.solve((X * w[:, None]).T @ X + 1e-4 * np.eye(X.shape[1]), (X * w[:, None]).T @ h.r.values)


def design(h, use):
    p = np.c_[h[PAT], h.lv ** 2, h.lv * h.condo]; l = np.c_[h["loc"]]; return np.c_[p, l] if use == "both" else p if use == "pattern" else l


def pred(h, use, b): p = pd.Series(design(h, use) @ b, h.index); return p - p.groupby(h.code).transform("median")


def ev(r, p, code, n=4000):
    t = pd.DataFrame(dict(a=(r - p) ** 2, b=r ** 2, c=code)).groupby("c").mean(); i = np.random.default_rng(0).integers(0, len(t), (n, len(t))); q = 1 - t.a.values[i].sum(1) / t.b.values[i].sum(1); return [round(100 * float(x), 1) for x in (1 - t.a.sum() / t.b.sum(), *np.quantile(q, [.025, .975]))] + [int((t.a < t.b).sum()), len(t)]


def fifths(h, p):
    k = p.groupby(h.code).rank(pct=True); o = {}
    for n, m in (("most", k > .8), ("middle", (k > .4) & (k <= .6)), ("least", k <= .2)): x = h[m]; o[n] = dict(up5=round(100 * float((x.r > np.log(1.05)).groupby(x.code).mean().mean()), 1), down5=round(100 * float((x.r < np.log(.95)).groupby(x.code).mean().mean()), 1), typical=round(100 * float(np.exp(x.r.groupby(x.code).median().mean()) - 1), 1))
    return o


def report(h, P):
    o = dict(towns=int(h.code.nunique()), homes=len(h), sales=int(h.groupby("code").ns.first().sum()), spread=round(100 * float(h.r.groupby(h.code).apply(lambda x: x.abs().median()).mean()), 1), up5=round(100 * float((h.r > np.log(1.05)).groupby(h.code).mean().mean()), 1))
    for u, p in P.items(): o[u] = dict(explained=ev(h.r, p, h.code), fifths=fifths(h, p), not_sold=ev(h.r[~h.sold], p[~h.sold], h.code[~h.sold]), big=ev(h.r[h.ns >= 100], p[h.ns >= 100], h.code[h.ns >= 100]))
    return o


def practice():
    h, s = frame((2022, 2023)); P = {}
    for u in ("pattern", "local", "both"):
        P[u] = pd.Series(0., h.index)
        for c in h.code.unique(): i = h.code == c; P[u][i] = pred(h[i], u, fit(h[~i], u))
    o = report(h, P); o["weights"] = {u: [round(float(x), 3) for x in fit(h, u)] for u in P}; (R / "practice.json").write_text(json.dumps(o, indent=1)); return o


def thirds(h):
    """cheapest third of homes against the dearest third, by the OLD value; share of towns where the cheap ones rose more"""
    k = h.lv.groupby(h.code).rank(pct=True); a, b = (h.r[m].groupby(h.code[m]).median() for m in (k <= 1 / 3, k > 2 / 3)); return dict(cheap=round(100 * float(np.exp(a.mean()) - 1), 1), dear=round(100 * float(np.exp(b.mean()) - 1), 1), towns=round(100 * float((a > b).mean())))


def exam():
    """opened once: the weights come from the practice towns only"""
    a, _ = frame((2022, 2023)); h, _ = frame((2024, 2025)); h = h[~h.code.isin(a.code.unique())].reset_index(drop=True); P = {u: pred(h, u, fit(a, u)) for u in ("pattern", "local", "both")}; o = report(h, P); o["thirds"] = thirds(h); o["years"] = {int(y): ev(h.r[h.Y == y], P["both"][h.Y == y], h.code[h.Y == y]) for y in (2024, 2025)}
    d = pd.DataFrame(dict(a=(h.r - P["both"]) ** 2, b=(h.r - P["pattern"]) ** 2, c=h.code)).groupby("c").mean(); i = np.random.default_rng(1).integers(0, len(d), (4000, len(d))); o["local_adds"] = [round(100 * float(x), 1) for x in (1 - d.a.sum() / d.b.sum(), *np.quantile(1 - d.a.values[i].sum(1) / d.b.values[i].sum(1), [.025, .975]))]; (R / "exam.json").write_text(json.dumps(o, indent=1)); return o


def page():
    """what the page needs to give the same forecast as the sealed files: per town the middle home and what its sales say"""
    T = towns(); a, _ = frame((2022, 2023, 2024, 2025)); b = fit(a, "both"); out = {}
    for Y in (2026, 2027):
        h, s, L = ahead(Y)
        for c, x in h.groupby("code"):
            t = s[s.code == c]; A, B, w, med, m0 = local(t, x, parts=True); X = design(x, "both") @ b; ok = x.ayb > 1600; big = {k: v for k, v in B.items() if abs(v) > .002 and not k.endswith("|")}
            out[T[c][0]] = dict(y=Y, n=len(t), m=[round(float(np.log(x.v).median()), 4), round(float(np.log(x.area).median()), 4), float(x.ayb[ok].median())], ay=float(x.ayb.median()), d=[round(float(z), 4) for z in med], w=[round(float(z), 4) for z in w], A={k: round(float(v), 4) for k, v in A.items()}, B={k: round(float(v), 4) for k, v in big.items()}, l0=round(m0, 4), p0=round(float(np.median(X)), 4), g=round(float(np.exp(t.g.median())), 2) if len(t) >= 15 else None, t={k: [int(len(z)), round(float(z.p.median()), 3), int(z.v.median())] for k, z in x.groupby("type") if len(z) >= 30})
    return dict(b=[round(float(z), 4) for z in b], towns=out)


def ahead(Y):
    """the towns revalued next (as of October 1 of Y, new values not public in the state's file yet): one forecast per home, sealed; scored when the file of Y+1 is out"""
    import hashlib
    T = towns(); a, _ = frame((2022, 2023, 2024, 2025)); b = fit(a, "both"); d = year(2026); end = d.date[(d.date < "2026-12-01") & (d.price >= 40000)].quantile(.999).normalize(); C = [c for c, (_, n) in T.items() if n == Y]; h = d[d.code.isin(C)].drop(columns=["price", "date", "pprice", "pdate", "q", "a"]).reset_index(drop=True); h["hood"] = h.hood.fillna("")
    s = d[d.code.isin(C) & (d.date > end - pd.DateOffset(months=12)) & (d.date <= end) & (d.price >= 40000) & d.q.isin(["Q", "QUALIFIED", "Y", "YES", "TRUE", "1"])].copy(); s["hood"] = s.hood.fillna(""); s["m"] = (s.date - end).dt.days / 30.4; s["g"] = np.log(s.price / s.v) - monthly() * s.m; s = s[s.g.abs() < 2]; h["loc"], h["ns"], h["rise"] = 0., 0, np.nan
    for c, x in h.groupby("code"): t = s[s.code == c]; h.loc[x.index, "loc"] = local(t, x); h.loc[x.index, "ns"] = len(t); h.loc[x.index, "rise"] = t.g.median()
    g = h.groupby("code"); h["lv"], h["la"], h["ag"] = np.log(h.v) - g.v.transform(lambda z: np.log(z).median()), np.log(h.area) - g.area.transform(lambda z: np.log(z).median()), (h.ayb.where(h.ayb > 1600) - g.ayb.transform("median")).fillna(0).clip(-150, 100) / 50; h["condo"], h["multi"] = (h.type == "condo") * 1., (h.type == "multi") * 1.; h["p"] = pred(h, "both", b)
    out = Path("ledger/reval27"); out.mkdir(exist_ok=True); f = out / f"homes_{Y}.csv"; h[KEY + ["hood", "v", "p", "ns"]].round(4).to_csv(f, index=False); k = hashlib.sha256(f.read_bytes()).hexdigest(); L = dict(town=int(h.code.nunique()), homes=len(h), sales=len(s), sales_until=str(end.date()), sha256=k, claims=["explains at least 6% of the differences", "top fifth rises 5% or more against the town's middle at least twice as often as the lowest fifth", "beats 'all alike' in at least 65% of the towns"], score="when the state's file of " + str(Y + 1) + " is out: python -m augur.reval27 later " + str(Y)); (out / f"seal_{Y}.json").write_text(json.dumps(L, indent=1)); return h, s, L


def later(Y, new=None):
    """scores the sealed forecast of Y once the state's file of Y+1 is out. The sealed file is checked first and never changed"""
    import hashlib
    f = Path(f"ledger/reval27/homes_{Y}.csv"); L = json.loads(Path(f"ledger/reval27/seal_{Y}.json").read_text()); assert hashlib.sha256(f.read_bytes()).hexdigest() == L["sha256"], "sealed file was changed"
    a = pd.read_csv(f, dtype=dict(hood=str, type=str)); b = year(Y + 1) if new is None else new; num = [k for k in KEY if pd.api.types.is_numeric_dtype(a[k])]; b = b[b.code.isin(a.code.unique())].copy(); b[num] = b[num].astype(float).round(4); a[num] = a[num].astype(float).round(4)
    u = lambda d: d[~d.duplicated(KEY, keep=False) & d[KEY].notna().all(axis=1)]; h = u(a).merge(u(b)[KEY + ["v"]].rename(columns=dict(v="v1")), on=KEY); h["r"] = np.log(h.v1 / h.v); m = h.groupby("code").r.transform("median"); up = h.code.map(b.groupby("code").v.median() / a.groupby("code").v.median()); h["r"] = (h.r - m).clip(-.7, .7)
    out = [c for c, x in h.groupby("code") if len(x) < 300 or up[x.index[0]] < 1.08]; h = h[~h.code.isin(out)].reset_index(drop=True); h["w"] = 1 / h.groupby("code").r.transform("size"); h["sold"] = False
    p = h.p - h.p.groupby(h.code).transform("median"); e = ev(h.r, p, h.code); g = fifths(h, p); o = dict(towns=e[4], not_revalued_or_small=[int(c) for c in out], homes=len(h), explained=e, fifths=g, claims=[bool(e[0] >= 6), bool(g["most"]["up5"] >= 2 * g["least"]["up5"]), bool(e[3] >= .65 * e[4])])
    if new is None: (R / f"later_{Y}.json").write_text(json.dumps(o, indent=1))
    return o


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build": [build(int(y)) for y in a[1:]]
    elif a[0] == "exam": print(json.dumps(exam(), indent=1))
    elif a[0] == "ahead": print(json.dumps(ahead(int(a[1]))[2], indent=1))
    elif a[0] == "later": print(json.dumps(later(int(a[1])), indent=1))
    elif a[0] == "practice": print(json.dumps(practice(), indent=1))
