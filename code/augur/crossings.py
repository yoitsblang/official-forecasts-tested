"""Rail crossings: the government's own danger formula (FRA 2020) against ours, on the crossing records exactly as they stood each January 1. Rules: research/crossings/PLAN.md
python -m augur.crossings build | explore | closed"""
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
R, OUT = DATA / "rail", Path("research/crossings")
NUM = "passcnt daythru nghtthru totalswt maxttspd maintrk sidingtrk yardtrk industrytrk gates flashpost flashov traficln hwyndist hwyspeed aadt aadtyear pcttruk schlbscnt latitude longitude milepost".split()
CODE = "posxing crossingclosed reasonid develtypid whistban lt1mov sgnleqp low_grndsigns hwynrsig intrprmp wdcode hwypved downst illumina hwynear xangle hwysys hwyclasscd hwyclassrdtpid nearest".split()


def build():
    """one table of every version of every public crossing with the time it was in force: (start, end]"""
    T = []
    for p in sorted((R / "raw").glob("*.csv")):
        d = pd.read_csv(p, dtype=str); n = p.name.split("_")[0]
        if not len(d): continue
        q = pd.DataFrame(dict(id=d.crossingid.str.strip().str.upper(), rev=pd.to_datetime(d.revisiondate, errors="coerce"), end=pd.to_datetime(d.lastupdated, errors="coerce") if n == "hist" else pd.Timestamp("2100-01-01"), rr=d.railroad.str.strip(), cty=d.statecd.str.zfill(2) + d.cntycd.fillna("").str[-3:].str.zfill(3), city=d.citycd, surf=d.xsurfaceids))
        for c in NUM: q[c] = pd.to_numeric(d[c], errors="coerce").astype("float32")
        for c in CODE: q[c] = pd.to_numeric(d[c], errors="coerce").fillna(-1).astype("int16")
        q["dev"] = pd.to_datetime(d.awdidate, errors="coerce", format="mixed").dt.year.astype("float32"); T.append(q)
    T = pd.concat(T, ignore_index=True); T = T[T.rev.notna() & T.end.notna()].sort_values(["id", "end", "rev"]); s = T.surf.fillna("").str.findall(r"\d+"); f = s.map(set); T["s_timber"], T["s_asph"], T["s_conc"], T["s_rub"] = [f.map(lambda v, k=k: k in v) for k in ("11", "12", "14", "16")]; T["s_at"], T["s_cr"], T["s_loose"] = f.map(lambda v: "13" in v), f.map(lambda v: "15" in v), f.map(lambda v: "18" in v); T = T.drop(columns="surf")
    T.to_parquet(R / "versions.parquet"); print("versions", len(T), "crossings", T.id.nunique())
    f = pd.read_csv("AUGUR_DATA/failures/raw/rail_form57.csv", dtype=str, encoding_errors="replace", usecols=["gradecrossingid", "date", "incidentnumber", "totalkilledform57", "totalinjuredform57", "highwayuser", "railroadcode"]).drop_duplicates(["gradecrossingid", "date", "incidentnumber"])
    C = pd.DataFrame(dict(id=f.gradecrossingid.str.strip().str.upper(), day=pd.to_datetime(f.date, errors="coerce"), dead=pd.to_numeric(f.totalkilledform57, errors="coerce").fillna(0), hurt=pd.to_numeric(f.totalinjuredform57, errors="coerce").fillna(0), ped=f.highwayuser.eq("Pedestrian"), rr=f.railroadcode)).dropna(subset=["day"]).drop_duplicates(["id", "day", "rr", "dead", "hurt"]); C.to_parquet(R / "crashes.parquet"); print("crashes", len(C), C.day.max())


def asof(T, t):
    """the version in force on day t: the first to be replaced after t, if it was already dated then; open public crossings at road level"""
    t = pd.Timestamp(t); q = T[(T.end > t)].drop_duplicates("id", keep="first"); return q[(q.rev <= t) & (q.posxing == 1) & (q.crossingclosed != 1) & (q.reasonid != 16)].reset_index(drop=True)


def official(D, n5):
    """FRA 2020 (DOT/FRA/ORD-20/40), table 4-1 and equations 3 to 7: crashes expected in five years, with the crossing's own last five years"""
    tr = D.daythru.fillna(0) + D.nghtthru.fillna(0) + D.totalswt.fillna(0); a = D.aadt; ok = ((a > 0) & (tr > 0) & (D.traficln > 0) & ((D.maintrk.fillna(0) + D.sidingtrk.fillna(0) + D.yardtrk.fillna(0) + D.industrytrk.fillna(0)) > 0)).values
    def lx(x):
        m = float(np.median(x[ok])); return np.log1p((m - 1) / m * x)
    a, tr2, sp = a.where(ok).fillna(a[ok].median()).values, tr.where(ok).fillna(tr[ok].median()).values, D.maxttspd.fillna(0).clip(0, 99).values; w = D.wdcode.values; gate, light = np.isin(w, [8, 9]), np.isin(w, [5, 6, 7])
    urb = np.where(D.hwyclasscd >= 0, D.hwyclasscd == 1, np.isin(D.develtypid, [12, 13, 14, 15, 18])).astype(float); s = np.select([D.s_cr | (D.s_conc & D.s_rub), D.s_at | D.s_conc | D.s_rub | (D.s_asph & D.s_timber), D.s_asph, D.s_timber], [4, 3, 2, 1], 1)
    mu = np.exp(-8.35922 + .19023 * lx(a * tr2 * 1500) - .28478 * light - .85770 * gate + .39346 * urb + .13182 * s + .68760 * lx(sp) + .10626 * lx(a)); p0 = 1 / (1 + np.exp(-(1.17084 - 1.01088 * lx(tr2)))); n = mu * (1 - p0); over = mu * (p0 + 1 / .7716)  # exposure runs over 5 years of 300 days (equation 1)
    wt = 1 / (2 + over); fix = 1 / (1 + over)  # as the agency uses it: the variance of the COUNT, chance included (equation 8 with its bracket repaired; read literally it gives a third weight that does not fit the report's own figures); and as in Hauer: the variance of the danger alone
    return n, wt * n + (1 - wt) * n5, ok, fix * n + (1 - fix) * n5


def feats(T, C, t, lag=None):
    """everything known on day t (crash records up to day `lag`, default t)"""
    from scipy.spatial import cKDTree
    t = pd.Timestamp(t); cut = pd.Timestamp(lag) if lag else t; D = asof(T, t); ix = pd.Series(np.arange(len(D)), D.id); c = C[C.day < cut]; j = ix.reindex(c.id).values; c = c[np.isfinite(j)]; j = j[np.isfinite(j)].astype(int); age = (cut - c.day).dt.days.values / 365.25; N = len(D); cnt = lambda m, w=None: np.bincount(j[m], None if w is None else w[m], N).astype("float32")
    for y in (1, 2, 3, 5, 10, 20): D[f"n{y}"] = cnt(age <= y)
    D["n50"] = cnt(age < 99); D["old"] = D.n20 - D.n10; D["dec"] = cnt(age < 99, np.exp(-age / 6)); D["d10"] = cnt(age <= 10, c.dead.values); D["h10"] = cnt(age <= 10, c.hurt.values); D["ped10"] = cnt(age <= 10, c.ped.values.astype(float)); last = np.full(N, 60.); np.minimum.at(last, j, age); D["last"] = last.astype("float32")
    base, full, ok, fix = official(D, D.n5.values); D["base"], D["fra"], D["fra_ok"], D["fix"] = base, full, ok, fix
    # what is known about the neighbours, the line and the owner: their crashes in ten years against what the formula expects of them
    ex = 2 * base; n10 = D.n10.values
    for g, name in ((D.rr, "rr"), (D.cty, "cty"), (D.rr + D.cty, "rrcty"), (D.city, "city"), (D.id.str[:3], "block")):
        k = pd.factorize(g.fillna("?"))[0]; o, e = np.bincount(k, n10), np.bincount(k, ex); D["r_" + name] = ((o[k] - n10 + 3) / (e[k] - ex + 3)).astype("float32")
    xy = np.radians(D[["latitude", "longitude"]].astype(float).where(D.latitude.between(18, 72) & D.longitude.between(-170, -60)).values); g = np.isfinite(xy).all(1); P = np.c_[np.cos(xy[g, 0]) * np.cos(xy[g, 1]), np.cos(xy[g, 0]) * np.sin(xy[g, 1]), np.sin(xy[g, 0])] * 6371; tree = cKDTree(P); K = 12; dd, ii = tree.query(P, K); o, e = n10[g], ex[g]
    for r in (1, 5):
        m = (dd <= r); m[:, 0] = False; a = np.full(N, np.nan, "float32"); a[g] = ((o[ii] * m).sum(1) + 1) / ((e[ii] * m).sum(1) + 1); D[f"nb{r}"] = a; a = np.full(N, np.nan, "float32"); a[g] = m.sum(1); D[f"nn{r}"] = a
    a = np.full(N, np.nan, "float32"); a[g] = dd[:, 1]; D["dnext"] = a; D["trains"] = D.daythru.fillna(0) + D.nghtthru.fillna(0) + D.totalswt.fillna(0); D["expo"] = np.log1p(D.trains * D.aadt.fillna(0)); D["aage"] = t.year - D.aadtyear.where(D.aadtyear > 1960); D["rage"] = ((t - D.rev).dt.days / 365).astype("float32"); D["devage"] = t.year - D.dev.where(D.dev > 1950); D["night"] = D.nghtthru / D.trains.clip(lower=1); D["st"] = pd.to_numeric(D.cty.str[:2], errors="coerce").astype("float32")
    before = asof(T, t - pd.Timedelta(days=5 * 365)).set_index("id"); D["wd5"] = before.wdcode.reindex(D.id).values.astype("float32"); D["newdev"] = (D.wd5.notna() & (D.wd5 != D.wdcode)).astype("int8"); D["aadt5"] = (D.aadt / before.aadt.reindex(D.id).values.clip(1)).clip(.1, 10).astype("float32"); return D


def label(D, C, t, years=1):
    t = pd.Timestamp(t); c = C[(C.day >= t) & (C.day < t + pd.DateOffset(years=years))]; k = c.groupby("id"); return k.size().reindex(D.id).fillna(0).values, k.dead.sum().reindex(D.id).fillna(0).values


X = NUM[:-1] + [c for c in CODE if c not in ("posxing", "crossingclosed", "reasonid")] + "s_timber s_asph s_conc s_rub s_at s_cr s_loose n1 n2 n3 n5 n10 n20 n50 old dec d10 h10 ped10 last base r_rr r_cty r_rrcty r_city r_block nb1 nb5 nn1 nn5 dnext trains expo aage rage devage night st wd5 newdev aadt5".split()


def table(lo, hi, years=1, lag=None):
    """rows for every January 1 from lo to hi, kept on disk"""
    p = R / f"rows_{years}.parquet"; old = pd.read_parquet(p) if p.exists() else None; need = [y for y in range(lo, hi + 1) if old is None or y not in set(old.y)]
    if need:
        from concurrent.futures import ProcessPoolExecutor as E
        with E(2) as ex: new = list(ex.map(_rows, [(y, years) for y in need]))
        old = pd.concat(([old] if old is not None else []) + new, ignore_index=True); old.to_parquet(p)
    return old[old.y.between(lo, hi)].reset_index(drop=True)


def _rows(a):
    y, years = a; T, C = pd.read_parquet(R / "versions.parquet", filters=[("end", ">", pd.Timestamp(f"{y - 5}-01-01")), ("rev", "<=", pd.Timestamp(f"{y}-01-01"))]), pd.read_parquet(R / "crashes.parquet"); D = feats(T, C, f"{y}-01-01"); D["hit"], D["killed"] = label(D, C, f"{y}-01-01", years); D["y"] = y; print(y, len(D), "crossings, formula applies to", round(D.fra_ok.mean(), 3), "crashes", int(D.hit.sum()), flush=True); D[X] = D[X].astype("float32"); return D[["id", "y", "cty", "rr", "fra", "fix", "fra_ok", "hit", "killed"] + X]


PAR = dict(objective="poisson", learning_rate=.03, num_leaves=24, min_data_in_leaf=400, feature_fraction=.5, bagging_fraction=.8, bagging_freq=1, lambda_l2=20, verbose=-1, num_threads=6, seed=1)


def ours(tr, te, rounds=350, seeds=3, par=PAR, x=None):
    """start from the government's number for the crossing and learn, on earlier years only, where it errs"""
    import lightgbm as lgb
    x = x or X; s = tr.groupby("y").hit.sum() / tr.groupby("y").fix.sum(); b = np.log(tr.fix.clip(1e-6) * tr.y.map(s)); d = lgb.Dataset(tr[x].astype("float32"), tr.hit, init_score=b, free_raw_data=False); p = 0
    for q in range(seeds): m = lgb.train(par | dict(seed=q + 1), d, rounds); p = p + m.predict(te[x].astype("float32"), raw_score=True) / seeds
    return te.fix.clip(1e-6).values * float(s.iloc[-3:].mean()) * np.exp(p), m


def top(p, h, share):
    k = max(int(round(len(p) * share)), 1); i = np.argsort(-p, kind="stable")[:k]; return h[i].sum()


def score(te, cols):
    """per year: share of all crashes at the riskiest crossings, and the information gained on 'every crossing the same'"""
    R_ = []
    for y, d in te.groupby("y"):
        h, z = d.hit.values.astype(float), d.killed.values.astype(float)
        for c in cols:
            p = d[c].values; q = np.clip(p / p.sum() * h.sum(), 1e-7, None); f = np.full(len(d), h.mean()); ll = lambda v: (h * np.log(v) - v).sum()
            R_.append(dict(y=y, who=c, n=len(d), crashes=int(h.sum()), top1=top(p, h, .01), top5=top(p, h, .05), top10=top(p, h, .1), k1000=top(p, h, 1000 / len(d)), dead1=top(p, z, .01), dead10=top(p, z, .1), dead=int(z.sum()), info=(ll(q) - ll(f)) / h.sum()))
    return pd.DataFrame(R_)


def livetool(te):
    """the numbers of FRA's public tool (GXAPS, read 2026-12-23): the report's formula with its part from traits times 0.3254 and the count-variance weight; 0.3254 is 365 to the power -0.19023, as if exposure were divided by the days of a year; reproduces 158 of its numbers in Maryland, Ohio and Delaware within 4%"""
    ok = te.fra_ok.values; m = float(np.median(te.trains[ok])); tr = te.trains.where(te.fra_ok, m); p0 = 1 / (1 + np.exp(-(1.17084 - 1.01088 * np.log1p((m - 1) / m * tr)))); mu = te.base / (1 - p0) * .3254; w = 1 / (2 + mu * (p0 + 1 / .7716)); return (w * mu * (1 - p0) + (1 - w) * te.n5).values


def boot(te, a, b, what="hit", share=.01, n=1000, seed=3):
    """crashes caught at the top share by a minus by b, over all years, with counties redrawn (the lists stay fixed)"""
    g = pd.factorize(te.cty)[0]; G = np.random.default_rng(seed); D = np.zeros(g.max() + 1); A = D.copy(); B = D.copy(); H = D.copy(); ix = np.arange(len(te))
    for y, d in te.assign(_i=ix).groupby("y"):
        k = max(int(round(len(d) * share)), 1); h = d[what].values.astype(float); i = d._i.values
        for c, S in ((a, A), (b, B)): t = np.argsort(-d[c].values, kind="stable")[:k]; np.add.at(S, g[i[t]], h[t])
        np.add.at(H, g[i], h)
    w = G.multinomial(len(D), np.full(len(D), 1 / len(D)), n); r = w @ (A - B) / np.maximum(w @ H, 1); m = w @ A / np.maximum(w @ B, 1); q = lambda v: [round(float(x), 4) for x in np.quantile(v, [.025, .975])]
    return dict(a=int(A.sum()), b=int(B.sum()), all=int(H.sum()), more=round(float(A.sum() / B.sum() - 1), 4), more_range=[round(x - 1, 4) for x in q(m)], share_gain=round(float((A - B).sum() / H.sum()), 4), share_gain_range=q(r))


def contest(first, last, years=1, back=12, lo=2003, par=PAR, rounds=350, seeds=3):
    T = table(lo, last, years); out = []
    for y in range(first, last + 1):
        te = T[T.y == y].copy(); tr = T[(T.y <= y - years) & (T.y >= max(lo, y - years - back + 1))]; te["ours"], m = ours(tr, te, rounds, seeds, par); te["count"] = te.n5 + te.base * 1e-3; te["traits"] = te.base; te["live"] = livetool(te); out.append(te[["id", "y", "cty", "rr", "st", "hit", "killed", "fra_ok", "ours", "fix", "fra", "live", "count", "traits", "n5", "n1", "wdcode", "aadt", "trains"]]); print(y, "learned from", len(tr), flush=True)
    return pd.concat(out, ignore_index=True), m


def show(te, w):
    e = te[te.fra_ok]; cols = ["ours", "fix", "fra", "live", "count", "traits"]; Q = score(e, cols); P = Q.groupby("who").agg(top1=("top1", "sum"), top5=("top5", "sum"), top10=("top10", "sum"), k1000=("k1000", "sum"), crashes=("crashes", "sum"), dead1=("dead1", "sum"), dead10=("dead10", "sum"), dead=("dead", "sum"), info=("info", "mean")).loc[cols]
    print(P.round(4).to_string()); print((P[["top1", "top5", "top10", "k1000"]].div(P.crashes, axis=0) * 100).round(1).to_string()); print(Q.pivot(index="y", columns="who", values="top1")[cols].astype(int).to_string())
    b = {f"{a} against {c}, {k}, top {s}": boot(e, a, c, k, s) for a, c in (("ours", "live"), ("fix", "live"), ("ours", "fra"), ("fix", "fra"), ("ours", "fix")) for k, s in (("hit", .01), ("hit", .05), ("hit", .1), ("killed", .1))}
    for k, v in b.items(): print(k, v)
    A = te[~te.fra_ok]; print("crossings the formula cannot be used on:", len(A), "crashes", int(A.hit.sum()), "of", int(te.hit.sum()))
    OUT.mkdir(exist_ok=True); (OUT / f"{w}.json").write_text(json.dumps(dict(years=sorted(int(v) for v in te.y.unique()), pooled=P.round(5).to_dict("index"), by_year=Q.round(5).to_dict("records"), against=b), indent=1)); return Q, b


def flaw(te, w):
    """by crashes in the last five years: expected in the next year by the formula as printed, with the weight corrected, by ours, and what happened"""
    e = te[te.fra_ok].copy(); k = e.n5.clip(upper=5).astype(int); T = e.groupby(k).agg(crossings=("hit", "size"), printed=("fra", lambda v: v.mean() / 5), live=("live", lambda v: v.mean() / 5), corrected=("fix", lambda v: v.mean() / 5), ours=("ours", "mean"), happened=("hit", "mean")); T["printed_over"] = T.printed / T.happened; T["live_over"] = T.live / T.happened; T["corrected_over"] = T.corrected / T.happened; print(T.round(4).to_string()); (OUT / f"flaw_{w}.json").write_text(json.dumps(T.round(5).reset_index().to_dict("records"))); return T


def fresh():
    """January to September 2026 from January 1, 2026: the newest crashes there are"""
    T = table(2013, 2026); te = T[T.y == 2026].copy(); te["ours"], _ = ours(T[T.y < 2026], te); te["count"] = te.n5 + te.base * 1e-3; te["traits"] = te.base; te["live"] = livetool(te); te.to_parquet(R / "fresh.parquet"); show(te, "fresh"); e = te[te.fra_ok]; h = e.groupby(e.n5.clip(upper=3)).agg(n=("hit", "size"), crashes=("hit", "sum"), live=("live", "sum")); h["live"] *= .75 / 5; print(h.round(1).to_string())


def _lag(y): T, C = pd.read_parquet(R / "versions.parquet", filters=[("end", ">", pd.Timestamp(f"{y - 6}-12-01")), ("rev", "<=", pd.Timestamp(f"{y}-01-01"))]), pd.read_parquet(R / "crashes.parquet"); t = f"{y}-01-01" if y < 2027 else "2026-12-23"; D = feats(T, C, t, f"{y - 1}-10-01"); D["hit"], D["killed"] = label(D, C, f"{y}-01-01"); D["y"] = y; D[X] = D[X].astype("float32"); return D[["id", "y", "cty", "rr", "fra", "fix", "fra_ok", "hit", "killed"] + X]


def seal():
    """the list for 2027, made with crash records up to September 30, 2026, as they are in December; learned from years seen with the same three months missing"""
    from concurrent.futures import ProcessPoolExecutor as E
    with E(2) as ex: T = pd.concat(ex.map(_lag, list(range(2014, 2026)) + [2027]), ignore_index=True)
    te, tr = T[T.y == 2027].copy(), T[T.y < 2026]; te["ours"], _ = ours(tr, te); te["live"] = livetool(te) / 5; te["traits"] = te.base; b = tr[tr.y == 2025].copy(); b["ours"], _ = ours(tr[tr.y < 2025], b); b["live"] = livetool(b) / 5; b["traits"] = b.base; b["count"] = b.n5; print("same recipe one step back, for 2025:"); print(score(b[b.fra_ok], ["ours", "live", "fix"]).round(3).to_string()); te[["id", "y", "cty", "rr", "st", "fra_ok", "ours", "live", "fix", "n5", "trains", "aadt", "wdcode"]].to_parquet(R / "seal2027.parquet"); print("sealed rows", len(te), "expected crashes", te.ours.sum().round(0), "live tool", te.live[te.fra_ok].sum().round(0)); return te


def summary():
    """the numbers of the write-up in one file: expected and happened by past crashes, the two lists of 1,000, the check of the live tool"""
    c = pd.read_parquet(R / "closed.parquet"); c = c[(c.y >= 2020) & c.fra_ok].copy(); c["tool"], c["repaired"] = c.live / 5, c.fix / 5; c["g"] = c.n5.clip(upper=3).astype(int); rg = np.random.default_rng(3); K = ["tool", "repaired", "ours"]; O = {"by past crashes": {}, "lists": {}, "tool": {}}
    def ratio(d):
        q = d.groupby("cty")[K + ["hit"]].sum().values; w = rg.multinomial(len(q), np.ones(len(q)) / len(q), 1000) @ q; w = w[:, :3] / np.maximum(w[:, 3:], 1); return {k: [round(float(d[k].sum() / d.hit.sum()), 3), *[round(float(v), 3) for v in np.percentile(w[:, j], [2.5, 97.5])]] for j, k in enumerate(K)} | dict(crossing_years=len(d), crashes=int(d.hit.sum()), a_year={k: round(float(d[k].mean()), 5) for k in K + ["hit"]})
    for g, d in c.groupby("g"): O["by past crashes"][str(g) if g < 3 else "3 or more"] = ratio(d)
    O["by past crashes"]["all"] = ratio(c); O["share of crashes at crossings with none in five years"] = round(float(c.hit[c.n5 == 0].sum() / c.hit.sum()), 3)
    for n, m in (("quiet, 1,000 ours calls worst each January", c[c.n5 == 0].sort_values("ours", ascending=False).groupby("y").head(1000)), ("one crash, 1,000 ours calls safest each January", c[c.n5 == 1].sort_values("ours").groupby("y").head(1000))): O["lists"][n] = {k: round(float(m[k].sum()), 1) for k in K + ["hit"]} | {"years": m.groupby("y")[K + ["hit"]].sum().round(1).to_dict("index")}
    D = pd.read_parquet(R / "now.parquet"); k0 = 365 ** -.19023
    def live(q, x, k, extra): m = q.mu * k; w = 1 / (1 + extra + m * (q.p0 + 1 / .7716)); return ((w * m * (1 - q.p0) + (1 - w) * x) / 5).values
    for f in ("maryland", "ohio", "delaware"):
        G = pd.DataFrame([l.strip().split("|")[:3] for l in open(OUT / f"gxaps_{f}.txt") if l.strip()], columns=["live", "id", "yrs"]); G["live"], G["x"] = G.live.astype(float), G.yrs.str.split().map(lambda v: sum(map(int, v))); q = D.loc[G.id]; e = lambda k, x: np.abs(live(q, G.x.values, k, x) / G.live.values - 1); O["tool"][f] = dict(numbers=len(G), same_crash_counts=float((q.n5.values == G.x.values).mean()), typical_and_worst_error={n: [round(float(np.median(e(k, x))), 4), round(float(e(k, x).max()), 4)] for n, k, x in (("both slips", k0, 1), ("weight only", 1., 1), ("365 only", k0, 0), ("neither", 1., 0))})
    P = dict(maryland=(626, .008939, [17, 6, 11, 15, 10], None), four=(20197, .013359, [427, 459, 432, 419, 394], .018642)); O["tool"]["its own page, 2026-12-23"] = {"Maryland": dict(expected=round(626 * .008939, 1), seen=11.8), "Delaware, Ohio, Texas, California": dict(expected=round(20197 * .013359, 1), old_formula=round(20197 * .018642, 1), seen=float(np.mean(P["four"][2])))}
    (OUT / "summary.json").write_text(json.dumps(O, indent=1), encoding="utf-8"); print(json.dumps(O, indent=0)[:5000])


def gates():
    """would the money go further? crossings without gates, as many as really got gates that year, picked by the tool, by the repaired formula and by ours"""
    c = pd.read_parquet(R / "closed.parquet"); c = c[c.y >= 2020]; f = pd.read_parquet(R / "fresh.parquet", columns=["id", "wdcode"]); nxt = pd.concat([c[["id", "y", "wdcode"]], f.assign(y=2026)]); nxt["y"] -= 1; c = c.merge(nxt.rename(columns={"wdcode": "wnext"}), on=["id", "y"], how="left"); c["tool"], c["repaired"] = c.live / 5, c.fix / 5; q = c[c.wdcode.between(1, 7) & c.fra_ok].reset_index(drop=True); q["got"] = q.wnext.isin([8, 9]); q["eff"] = np.where(q.wdcode <= 4, .83, .69); N = q.groupby("y").got.sum().to_dict(); O = {"got gates": {str(k): int(v) for k, v in N.items()}, "crossings without gates": int(len(q)), "crashes there": int(q.hit.sum())}; W = ("tool", "repaired", "ours"); rg = np.random.default_rng(4)
    def pick(d, who, n, own=False, w=None):
        v = d[who] * (d.eff if w else 1); d = d.assign(v=v).sort_values("v", ascending=False)
        if own: k = d.groupby(["y", "st"]).cumcount(); m = d.groupby(["y", "st"]).got.transform("sum"); return d[k < m]
        return d[d.groupby("y").cumcount() < d.y.map(n)]
    def out(d, n, **k):
        L = {w: pick(d, w, n, **k) for w in W}; e = {w: (l.hit * (l.eff if k.get("w") else 1)).groupby(l.cty).sum() for w, l in L.items()}; ix = sorted(set().union(*[set(v.index) for v in e.values()])); A = np.c_[[e[w].reindex(ix).fillna(0).values for w in W]].T; B = rg.multinomial(len(ix), np.ones(len(ix)) / len(ix), 1000) @ A; r = lambda a, b: [round(float(A[:, a].sum() / A[:, b].sum() - 1), 3), *[round(float(x), 3) for x in np.percentile(B[:, a] / np.maximum(B[:, b], 1) - 1, [2.5, 97.5])]]
        return dict(picked=int(len(L["ours"])), crashes={w: round(float(A[:, i].sum()), 1) for i, w in enumerate(W)}, dead={w: int(l.killed.sum()) for w, l in L.items()}, expected={w: round(float(l[w].sum()), 1) for w, l in L.items()}, ours_over_tool=r(2, 0), repaired_over_tool=r(1, 0), no_crash_in_five_years={w: round(float((l.n5 == 0).mean()), 3) for w, l in L.items()}, by_year={w: l.groupby("y").hit.sum().astype(int).to_dict() for w, l in L.items()})
    O["one year ahead"] = out(q, N); g = q[q.got]; O["really got gates"] = dict(n=int(len(g)), ours_expected=round(float(g.ours.sum()), 1), tool_expected=round(float(g.tool.sum()), 1), ours_expected_on_its_own_list=O["one year ahead"]["expected"]["ours"], none_in_five_years=round(float((g.n5 == 0).mean()), 3), signs_only=round(float((g.wdcode <= 4).mean()), 3))
    O["effect sizes"] = out(q, N, w=True); O["each state its own"] = out(q, N, own=True)
    for n in (200, 500, 1000, 2000): O[f"top {n}"] = out(q, {y: n for y in N})
    d = pd.read_parquet(R / "closed5.parquet"); d["tool"], d["repaired"] = d.live / 5, d.fix / 5; d = d[d.wdcode.between(1, 7) & d.fra_ok].copy(); d["got"], d["eff"] = False, np.where(d.wdcode <= 4, .83, .69)
    for n in (N[2021], 500, 1000): O[f"five years ahead, {int(n)}"] = out(d, {2021: n})
    (OUT / "gates.json").write_text(json.dumps(O, indent=1, default=int), encoding="utf-8")
    for k, v in O.items(): print(k, {a: b for a, b in v.items() if a != "by_year"} if isinstance(v, dict) else v)
    print(O["one year ahead"]["by_year"])


def where():
    """do new gates go where the danger is? every state keeps its own number of new gates a year, each crossing is picked once"""
    a = pd.read_parquet(R / "closed.parquet"); f = pd.read_parquet(R / "fresh.parquet", columns=["id", "wdcode"]); nxt = pd.concat([a[["id", "y", "wdcode"]], f.assign(y=2026)]); nxt["y"] -= 1; a = a.merge(nxt.rename(columns={"wdcode": "wnext"}), on=["id", "y"], how="left"); a["tool"] = a.live / 5; q = a[(a.y >= 2020) & a.wdcode.between(1, 7) & a.fra_ok].reset_index(drop=True); q["got"] = q.wnext.isin([8, 9]); q.loc[q.got & q[q.got].duplicated("id").reindex(q.index, fill_value=False), "got"] = False; C = pd.read_parquet(R / "crashes.parquet"); rg = np.random.default_rng(6); end = pd.Timestamp("2026-10-01")
    def pick(who):
        used, out = set(), []
        for y in range(2020, 2026):
            d = q[(q.y == y) & ~q.id.isin(used)].sort_values(who, ascending=False); n = q[(q.y == y) & q.got].groupby("st").size(); d = d[d.groupby("st").cumcount() < d.st.map(n).fillna(0)]; used |= set(d.id); out.append(d)
        return pd.concat(out)
    g = q[q.got]; L = {"ours": pick("ours"), "tool": pick("tool"), "traffic": pick("expo_") if "expo_" in q else pick("traits")}; O = dict(got=dict(n=int(len(g)), crossings=int(g.id.nunique()), expected=round(float(g.ours.sum()), 1), tool_expected=round(float(g.tool.sum()), 1), none_in_five_years=round(float((g.n5 == 0).mean()), 3), signs_only=round(float((g.wdcode <= 4).mean()), 3)), average_ungated=round(float(q.ours.mean() * len(g)), 1))
    def ratio(l, b):
        A = pd.concat([l.groupby("cty").hit.sum(), b.groupby("cty").ours.sum()], axis=1).fillna(0).values; B = rg.multinomial(len(A), np.ones(len(A)) / len(A), 2000) @ A; r = B[:, 0] / np.maximum(B[:, 1], .1); return [round(float(A[:, 0].sum() / A[:, 1].sum()), 2), *[round(float(x), 2) for x in np.percentile(r, [2.5, 97.5])]]
    for k, l in L.items():
        m = C.merge(l[["id", "y"]], on="id"); later = int(((m.day >= pd.to_datetime(m.y.astype(int).astype(str) + "-01-01")) & (m.day < end)).sum()); O[k] = dict(n=int(len(l)), crossings=int(l.id.nunique()), happened=int(l.hit.sum()), expected=round(float(l.ours.sum()), 1), times=ratio(l, g), dead=int(l.killed.sum()), crashes_from_pick_to_sep_2026=later, none_in_five_years=round(float((l.n5 == 0).mean()), 3), also_really_got_gates=int(l.id.isin(g.id).sum()))
    T = pd.read_parquet(R / "versions.parquet", columns=["id", "rev", "end", "dev", "wdcode"]); T = T[T.wdcode.isin([8, 9]) & (T.dev > 1950)].sort_values("rev").drop_duplicates("id"); z = g.merge(T[["id", "dev"]], on="id"); z = z[(z.y - z.dev).between(0, 1)]; O["dated"] = dict(n=int(len(z)), expected=round(float(z.ours.sum()), 1), per_crossing_times=round(float(L["ours"].hit.mean() / z.ours.mean()), 2))
    for back in (1, 2): b = g[["id", "y"]].assign(y=g.y - back).merge(a, on=["id", "y"]); b = b[b.wdcode.between(1, 7) & b.fra_ok & b.ours.notna()]; O[f"{back} years before"] = dict(n=int(len(b)), happened=int(b.hit.sum()), expected=round(float(b.ours.sum()), 1), ratio=round(float(b.hit.sum() / b.ours.sum()), 2))
    O["both years before"] = round((O["1 years before"]["happened"] + O["2 years before"]["happened"]) / (O["1 years before"]["expected"] + O["2 years before"]["expected"]), 2)
    s = pd.concat([g.groupby("st").size().rename("n"), g.groupby("st").ours.sum().rename("got"), L["ours"].groupby("st").hit.sum().rename("could"), L["ours"].groupby("st").ours.sum().rename("could_expected")], axis=1).fillna(0); s["times"] = s.could_expected / s.got; O["states"] = {str(int(k)): [int(v.n), round(v.got, 1), int(v.could), round(v.could_expected, 1), round(v.times, 1)] for k, v in s.sort_values("n", ascending=False).iterrows()}; O["states where the picked list was riskier"] = [int((s.times > 1.0001).sum()), int(len(s))]
    (OUT / "where.json").write_text(json.dumps(O, indent=1), encoding="utf-8"); [print(k, v) for k, v in O.items()]


def gradedec(D, printed=True, days=1500):
    """crashes in five years by the agency's cost-benefit software (GradeDec manual of 2022, table 1): printed = as the manual has it (cars a day times trains a day; the variance of the count), else both repaired"""
    ok = D.fra_ok.values if "fra_ok" in D else np.ones(len(D), bool); tr, a, sp = D.daythru.fillna(0) + D.nghtthru.fillna(0) + D.totalswt.fillna(0), D.aadt, D.maxttspd.fillna(0).clip(0, 99); lx = lambda x: np.log1p((float(np.median(x[ok])) - 1) / float(np.median(x[ok])) * x); w = D.wdcode.values
    urb = np.where(D.hwyclasscd >= 0, D.hwyclasscd == 1, np.isin(D.develtypid, [12, 13, 14, 15, 18])).astype(float); b = lambda c: D[c].values > 0; s = np.select([b("s_cr") | (b("s_conc") & b("s_rub")), b("s_at") | b("s_conc") | b("s_rub") | (b("s_asph") & b("s_timber")), b("s_asph"), b("s_timber")], [4, 3, 2, 1], 1); e = lx(a * tr * (1 if printed else days)); d3, d4 = (e >= 14.54) & (e < 18.96), (e >= 18.96) & (e < 20.31)
    mu = np.exp(-8.01314 + .16952 * e - .09801 * d3 + .13392 * d4 - .2283 * np.isin(w, [5, 6, 7]) - .81117 * np.isin(w, [8, 9]) + .38484 * urb + .1352 * s + .67161 * lx(sp) + .11483 * lx(a)); p0 = 1 / (1 + np.exp(-(1.24505 - 1.05711 * lx(tr)))); n = mu * (1 - p0); wt = 1 / ((2 if printed else 1) + mu * (p0 + 1.2932)); return (wt * n + (1 - wt) * D.n5).values


def money(days=1500, out="money.json"):
    """does the slip change which gates are worth their money? Iowa's published method, four sets of numbers, and what happened"""
    a = pd.read_parquet(R / "closed.parquet", columns="id y cty hit killed fra_ok ours fix live n5 wdcode".split()); x = pd.read_parquet(R / "rows_1.parquet", columns="id y daythru nghtthru totalswt aadt maxttspd hwyclasscd develtypid s_timber s_asph s_conc s_rub s_at s_cr maintrk sidingtrk yardtrk industrytrk".split(), filters=[("y", ">=", 2020)]); a = a[a.y >= 2020].merge(x, on=["id", "y"]); a["software"] = np.nan
    a["repaired2"] = np.nan
    for y, d in a.groupby("y"): a.loc[d.index, "software"], a.loc[d.index, "repaired2"] = gradedec(d) / 5, gradedec(d, False, days) / 5
    a["tool"], a["repaired"] = a.live / 5, a.repaired2; q = a[a.wdcode.between(1, 7) & a.fra_ok].reset_index(drop=True); C = pd.read_parquet(R / "crashes.parquet"); ids = set(q.id); c = C[(C.day >= "2015-01-01") & (C.day < "2020-01-01") & C.id.isin(ids)]; cost1 = float(c.dead.mean() * 4.5e6 + c.hurt.mean() * .65e6 + .035e6); T = q[["maintrk", "sidingtrk", "yardtrk", "industrytrk"]].fillna(0).sum(axis=1).values > 1; busy = (q.daythru.fillna(0) + q.nghtthru.fillna(0) + q.totalswt.fillna(0)).values > 10; sign = q.wdcode.values <= 4
    eff = np.where(sign, np.select([~busy & ~T, ~busy & T], [.90, .85], .80), np.where(q.n5 > 0, np.select([~busy & ~T, busy & T], [.65, .45], .50), np.where(busy & T, .45, .40))); K = np.where(T, 280e3, 230e3) + np.where(sign, 137.5e3, 0); q["per"], q["cost"] = cost1 * eff * 25, K; W = ("software", "tool", "repaired", "ours"); rg = np.random.default_rng(8); O = dict(cost_of_a_crash=round(cost1), deaths_per_crash=round(float(c.dead.mean()), 3), injuries_per_crash=round(float(c.hurt.mean()), 3), crossing_years=int(len(q)))
    for w in W: q["v_" + w] = q[w] * q.per / q.cost
    q["real"] = q.hit * q.per
    def grp(d):
        k = d.groupby("cty")[["real", "cost"]].sum().values; B = rg.multinomial(len(k), np.ones(len(k)) / len(k), 2000) @ k; return dict(crossing_years=int(len(d)), a_year=int(round(len(d) / 6)), crashes=int(d.hit.sum()), dead=int(d.killed.sum()), really=round(float(d.real.sum() / d.cost.sum()), 2), range=[round(float(v), 2) for v in np.percentile(B[:, 0] / B[:, 1], [2.5, 97.5])], **{w: round(float((d[w] * d.per).sum() / d.cost.sum()), 2) for w in W}, none_in_five_years=round(float((d.n5 == 0).mean()), 3))
    for t in ("software", "tool"):
        for r in ("repaired", "ours"): O[f"A {t} says no, {r} says yes"], O[f"B {t} says yes, {r} says no"] = grp(q[(q["v_" + t] < 1) & (q["v_" + r] >= 1)]), grp(q[(q["v_" + t] >= 1) & (q["v_" + r] < 1)])
    for w in W: d = q[q["v_" + w] >= 1]; O[f"{w} says yes"] = grp(d)
    O["expected over happened"] = {w: {("none", "one", "two or more")[k]: round(float(q[w][m].sum() / q.hit[m].sum()), 2) for k, m in enumerate((q.n5 == 0, q.n5 == 1, q.n5 > 1))} for w in W}; O["share of all real benefit at crossings with none"] = round(float(q.real[q.n5 == 0].sum() / q.real.sum()), 3); O["share of quiet crossings called worth it"] = {w: round(float((q["v_" + w][q.n5 == 0] >= 1).mean()), 4) for w in W}; O["share of one-crash crossings called worth it"] = {w: round(float((q["v_" + w][q.n5 == 1] >= 1).mean()), 4) for w in W}
    (OUT / out).write_text(json.dumps(O, indent=1), encoding="utf-8"); [print(k, v) for k, v in O.items()]


LIVE86 = (.4506, .4984, .5838)  # solved on the tool's own numbers for Delaware, 2026-12-23


def old86(D, adj=(.5086, .3106, .4846)):
    """crashes a year by the formula of the 1980s (GradeDec manual, equation 5 of its old part; constants of 2013), with the crossing's last five years"""
    w = D.wdcode.values; g, l = np.isin(w, [8, 9]), np.isin(w, [5, 6, 7]); f = lambda c: D[c].fillna(0).values.astype(float); tr = f("daythru") + f("nghtthru") + f("totalswt"); e, d, mt, hl = (D.aadt.fillna(0).values.astype(float) * tr + .2) / .2, (f("daythru") + .2) / .2, f("maintrk"), np.maximum(f("traficln"), 1); pick = lambda a, b, c: np.where(g, c, np.where(l, b, a))
    a = pick(.0006938 * e ** .37 * d ** .1781 * np.exp(.0077 * f("maxttspd").clip(0, 99)) * np.exp(-.5966 * (f("hwypved") == 2)), .0003351 * e ** .4106 * d ** .1131 * np.exp(.1917 * mt + .1826 * (hl - 1)), .0005745 * e ** .2942 * d ** .1781 * np.exp(.1512 * mt + .1420 * (hl - 1))); t0 = 1 / (.05 + a); return pick(*adj) * (t0 * a + D.n5.values) / (t0 + 5)


def replaced():
    """was the replacement of 2020 a step back? the formula of the 1980s, the tool as it runs, and the report's formula with both slips repaired, against the next year's crashes"""
    T, C = pd.read_parquet(R / "versions.parquet"), pd.read_parquet(R / "crashes.parquet"); chk = {}
    for day, a, b in (("2019-01-01", "2014-01-01", "2019-01-01"), ("2026-12-23", "2021-01-01", "2026-01-01")):
        d = pd.Timestamp(day); D = asof(T[(T.end > d) & (T.rev <= d)], day).reset_index(drop=True); D["n5"] = D.id.map(C[(C.day >= a) & (C.day < b)].groupby("id").size()).fillna(0).astype(float); ok = official(D, D.n5.values)[2]; v = old86(D, LIVE86)
        if day < "2020": k = ok & (D.n5.values > 0); chk["share at crossings with crashes, report .302"] = round(float(5 * v[k].sum() / D.n5.values[k].sum()), 3)
        else: f = pd.to_numeric(D.cty, errors="coerce").fillna(0).values // 1000; k = (D.aadt > 0).values & np.isin(f, [10, 39, 48, 6]); chk["four states a year, page 377"] = round(float(v[k].sum()), 1); chk["crossings there, page 20197"] = int(k.sum())
    print(chk); assert abs(chk["four states a year, page 377"] / 377 - 1) < .03; del T
    a = pd.read_parquet(R / "closed.parquet", columns="id y cty hit killed fra_ok ours fix live n5 wdcode aadt".split()); x = pd.read_parquet(R / "rows_1.parquet", columns="id y daythru nghtthru totalswt maxttspd maintrk traficln hwypved".split(), filters=[("y", ">=", 2020)]); a = a[(a.y >= 2020) & a.fra_ok].merge(x, on=["id", "y"]).reset_index(drop=True); a["old"], a["old2013"], a["new"], a["repaired"] = old86(a, LIVE86), old86(a), a.live / 5, a.fix / 5; W = ["old", "old2013", "new", "repaired", "ours"]
    O = dict(check=chk, crossing_years=int(len(a)), crashes=int(a.hit.sum()), dead=int(a.killed.sum())); g = pd.factorize(a.cty)[0]; n = g.max() + 1; rg = np.random.default_rng(12); B = rg.multinomial(n, np.full(n, 1 / n), 2000).astype(float); S = lambda v: np.bincount(g, weights=np.asarray(v, float), minlength=n); q = lambda v: [round(float(z), 3) for z in np.percentile(v, [2.5, 97.5])]
    for nm, m in (("none", a.n5 == 0), ("one", a.n5 == 1), ("two", a.n5 == 2), ("three or more", a.n5 > 2), ("all", a.n5 > -1)):
        O[f"counts, {nm}"] = dict(crossing_years=int(m.sum()), happened=int(a.hit[m].sum()), **{w: round(float(a[w][m].sum())) for w in W}); h = B @ S(a.hit * m); O[f"expected over happened, {nm}"] = {w: [round(float(a[w][m].sum() / a.hit[m].sum()), 3), *q((B @ S(a[w] * m)) / h)] for w in W}
    L = {w: S(2 * (np.where(a.hit > 0, a.hit * np.log(np.maximum(a.hit, 1) / a[w]), 0) - (a.hit - a[w]))) for w in W}; O["deviance"] = {w: round(float(L[w].sum()), 1) for w in W}; O["deviance, first minus second"] = {f"{u} - {v}": [round(float((L[u] - L[v]).sum()), 1), *q(B @ (L[u] - L[v]))] for u, v in (("old", "new"), ("old2013", "new"), ("old", "repaired"), ("old2013", "repaired"), ("new", "repaired"), ("old", "ours"))}
    O["lead"] = {f"{u} against {v}, {k}, top {s}": boot(a, u, v, k, s) for u, v in (("new", "old"), ("repaired", "old"), ("ours", "old")) for k, s in (("hit", .01), ("hit", .05), ("killed", .01), ("killed", .1))}
    (OUT / "replaced.json").write_text(json.dumps(O, indent=1), encoding="utf-8"); [print(k, v) for k, v in O.items() if k != "lead"]; [print(k, {z: v[z] for z in ("a", "b", "more", "more_range")}) for k, v in O["lead"].items()]


def replaced26():
    """old formula against new on January to September 2026, a year the old one had not been held against"""
    F, C = pd.read_parquet(R / "fresh.parquet"), pd.read_parquet(R / "crashes.parquet"); F = F[F.fra_ok].copy(); F["h"] = F.id.map(C[(C.day >= "2026-01-01") & (C.day < "2026-10-01")].groupby("id").size()).fillna(0); z = 273 / 365; H = F.h.values
    V = dict(old2013=old86(F) * z, old=old86(F, LIVE86) * z, new=F.live.values / 5 * z, repaired=F.fix.values / 5 * z, ours=F.ours.values * z); O = {f"counts, {nm}": dict(happened=int(H[m].sum()), **{k: round(float(v[m].sum())) for k, v in V.items()}) for nm, m in (("none", F.n5.values == 0), ("one", F.n5.values == 1), ("two", F.n5.values == 2), ("three or more", F.n5.values > 2), ("all", F.n5.values > -1))}
    g = pd.factorize(F.cty)[0]; n = g.max() + 1; L = {k: np.bincount(g, weights=2 * (np.where(H > 0, H * np.log(np.maximum(H, 1) / v), 0) - (H - v)), minlength=n) for k, v in V.items()}; B = np.random.default_rng(5).multinomial(n, np.full(n, 1 / n), 2000)
    O["deviance"] = {k: round(float(v.sum())) for k, v in L.items()}; O["deviance, first minus second"] = {f"{a} - {b}": [round(float((L[a] - L[b]).sum())), *[round(float(q)) for q in np.percentile(B @ (L[a] - L[b]), [2.5, 97.5])]] for a, b in (("old2013", "new"), ("old", "new"), ("repaired", "old2013"), ("ours", "old2013"))}; (OUT / "replaced_2026.json").write_text(json.dumps(O, indent=1), encoding="utf-8"); [print(k, v) for k, v in O.items()]


def tool(D, n):
    """the public tool's own numbers, a year: the software manual's formula with ONE day of cars times trains, its time-of-day factor 1.35, the medians of 2019 and the variance of the count; n: crashes in the five calendar years before"""
    f = lambda c: D[c].fillna(0).values.astype(float); b = lambda c: D[c].values > 0; lx = lambda x, m: np.log1p((m - 1) / m * x); tr, a, w = f("daythru") + f("nghtthru") + f("totalswt"), f("aadt"), D.wdcode.values
    urb = np.where(D.hwyclasscd >= 0, D.hwyclasscd == 1, np.isin(D.develtypid, [12, 13, 14, 15, 18])).astype(float); s = np.select([b("s_cr") | (b("s_conc") & b("s_rub")), b("s_at") | b("s_conc") | b("s_rub") | (b("s_asph") & b("s_timber")), b("s_asph"), b("s_timber")], [4, 3, 2, 1], 1)
    mu = np.exp(-8.01314 + .16952 * lx(a * tr * 1.35, 2700) - .2283 * np.isin(w, [5, 6, 7]) - .81117 * np.isin(w, [8, 9]) + .38484 * urb + .1352 * s + .67161 * lx(f("maxttspd").clip(0, 99), 35) + .11483 * lx(a, 462)); p0 = 1 / (1 + np.exp(-(1.24505 - 1.05711 * lx(tr, 6)))); W = 1 / (2 + mu * (p0 + 1.2932)); return (W * mu * (1 - p0) + (1 - W) * n) / 5


def exact():
    """our copy against the tool's printed numbers in four states; and the agency's check on the same years against the next five"""
    def at(day): d = pd.Timestamp(day); return asof(pd.read_parquet(R / "versions.parquet", filters=[("end", ">", d), ("rev", "<=", d)]), day).reset_index(drop=True)
    O, Q, now = {}, [], at("2026-12-23")
    for f, D in (("delaware", now), ("maryland", now), ("ohio", now), ("massachusetts_2025", at("2025-08-15"))):
        G = pd.DataFrame([l.strip().split("|")[:3] for l in open(OUT / f"gxaps_{f}.txt") if l.strip()], columns=["v", "id", "y"]); G["v"], G["n"] = G.v.astype(float), G.y.str.split().map(lambda v: sum(map(int, v))); d = D.merge(G, on="id"); d = d[(d.aadt > 0) & (d.daythru.fillna(0) + d.nghtthru.fillna(0) + d.totalswt.fillna(0) > 0)]; r = tool(d, d.n.values) / d.v.values; Q.append(r); O[f] = dict(crossings=int(len(r)), middle=round(float(np.median(r)), 4), within_half_percent=int((abs(r - 1) < .005).sum()), within_2_percent=int((abs(r - 1) < .02).sum()))
    r = np.concatenate(Q); O["all"] = dict(crossings=int(len(r)), middle=round(float(np.median(r)), 4), within_half_percent=int((abs(r - 1) < .005).sum()), within_2_percent=int((abs(r - 1) < .02).sum())); C = pd.read_parquet(R / "crashes.parquet"); D = at("2019-01-01"); c = lambda a, b: D.id.map(C[(C.day >= a) & (C.day < b)].groupby("id").size()).fillna(0).values.astype(float); n, x = c("2014-01-01", "2019-01-01"), c("2019-01-01", "2024-01-01"); D["n5"] = n; _, rep, ok, fix = official(D, n); k = ok & (n > 0)
    O["the agency's check"] = dict(crossings=int(k.sum()), same_years=int(n[k].sum()), next_five=int(x[k].sum()), **{w: [round(float(v[k].sum() / n[k].sum()), 3), round(float(v[k].sum() / x[k].sum()), 3)] for w, v in dict(repeat_the_count=n, old=5 * old86(D, LIVE86), new_as_in_the_report=rep, new_repaired=fix, tool=5 * tool(D, n)).items()}); (OUT / "exact.json").write_text(json.dumps(O, indent=1), encoding="utf-8"); [print(a, b) for a, b in O.items()]


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "build": build()
    if k == "explore": te, _ = contest(2012, 2018); te.to_parquet(R / "explore.parquet"); show(te, "explore"); flaw(te, "explore")
    if k == "explore5": te, _ = contest(2014, 2014, 5); te.to_parquet(R / "explore5.parquet"); show(te, "explore5")
    if k == "closed": te, _ = contest(2020, 2025); te.to_parquet(R / "closed.parquet"); show(te, "closed"); flaw(te, "closed")
    if k == "closed5": te, _ = contest(2021, 2021, 5); te.to_parquet(R / "closed5.parquet"); show(te, "closed5")
    if k == "fresh": fresh()
    if k == "seal": seal()
    if k == "summary": summary()
    if k == "gates": gates()
    if k == "where": where()
    if k == "money": money()
    if k == "replaced": replaced()
    if k == "replaced26": replaced26()
    if k == "exact": exact()
