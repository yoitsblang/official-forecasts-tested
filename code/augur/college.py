"""Which colleges close. python -m augur.college table | parta | dev | look   (plan: research/college/PLAN.md)"""
import sys, re, glob, json, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from augur.collegetab import R, OUT, closures
RES = "research/college/"
LAST = pd.Timestamp("2023-10-31")
CPI = {1996: 156.9, 1997: 160.5, 1998: 163.0, 1999: 166.6, 2000: 172.2, 2001: 177.1, 2002: 179.9, 2003: 184.0, 2004: 188.9, 2005: 195.3, 2006: 201.6, 2007: 207.3, 2008: 215.3, 2009: 214.5, 2010: 218.1, 2011: 224.9,
       2012: 229.6, 2013: 233.0, 2014: 236.7, 2015: 237.0, 2016: 240.0, 2017: 245.1, 2018: 251.1, 2019: 255.7, 2020: 258.8, 2021: 271.0, 2022: 292.7, 2023: 304.7, 2024: 313.7, 2025: 322.0}


def _hcm():
    P = []
    for f in sorted(glob.glob(R + "hcm/hcm_*")):
        ym = re.search(r"hcm_(\d{4}-\d\d)", f).group(1); x = pd.ExcelFile(f)
        d = pd.read_excel(x, x.sheet_names[0], header=None, dtype=str)
        i = [k for k in range(8) if d.iloc[k].astype(str).str.upper().str.replace(" ", "").str.startswith("OPEID").any()][0]
        h = d.iloc[i].astype(str).str.upper().str.replace(" ", ""); jo = [j for j in d if h[j].startswith("OPEID")][0]
        jm = [j for j in d if "METHOD" in h[j] and "REASON" not in h[j]][0]
        y = d.iloc[i + 1:]; r = y[jo].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(8).str[:6]; m = y[jm].astype(str)
        P.append(pd.DataFrame({"ym": ym, "root": r, "hcm": np.where(m.str.contains("2|Reimb", regex=True), 2, 1)}))
    d = pd.concat(P); d = d[d.root.str.fullmatch(r"\d{6}")]
    return d.groupby(["ym", "root"]).hcm.max().reset_index()


def _comp():
    u = pd.read_csv(R + "ipeds/colleges_fsa_composite_scores.csv", usecols=["year", "opeid", "financial_resp_score"], dtype={"opeid": str})
    u["root"] = u.opeid.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(8).str[:6]
    P = [u[u.year <= 2016].groupby(["root", "year"]).financial_resp_score.min().rename("score").reset_index()]
    for y in range(2017, 2023):
        d = pd.read_excel(R + f"comp/{y}.xls", sheet_name=0, header=None, dtype=object)
        i = [k for k in range(12) if d.iloc[k].astype(str).str.upper().str.replace(" ", "").str.startswith("OPE").any()][0]
        h = d.iloc[i].astype(str).str.upper(); jo = [j for j in d if h[j].replace(" ", "").startswith("OPE")][0]; js = [j for j in d if "SCORE" in h[j]][-1]
        x = d.iloc[i + 1:]; r = x[jo].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(8).str[:6]
        o = pd.DataFrame({"root": r, "year": y, "score": pd.to_numeric(x[js], errors="coerce")}).dropna(); P.append(o[o.root.str.fullmatch(r"\d{6}")].groupby(["root", "year"]).score.min().reset_index())
        print("score", y, len(P[-1]), round(P[-1].score.mean(), 2))
    d = pd.concat(P); return d[d.score.between(-1, 3)]


def owners(b):
    """owner key by root and year: IPEDS system name, else a shared name used by 3+ colleges that year, else itself"""
    n = b.name.astype(str).str.upper().str.replace(r"[^A-Z0-9 \-]", "", regex=True)
    key = n.str.split("-").str[0].str.strip().str.replace(r"\s+", " ", regex=True)
    s = b.system.astype(str).str.upper().str.strip().where(lambda v: ~v.isin(["-2", "-1", "-3", "NAN", "NONE", "", "NOT APPLICABLE"]))
    cnt = key.groupby([b.year, key]).transform("size")
    return s.fillna(key.where(cnt >= 3)).fillna(b.root)


def table(noise=0.0, dest="x.parquet"):
    d = pd.read_parquet(OUT + "b_dir.parquet"); d["owner"] = owners(d)
    y = d[["root", "year"]].drop_duplicates()
    for n in ("fte", "head", "staff", "adm", "ret", "fin"): y = y.merge(pd.read_parquet(OUT + f"b_{n}.parquet"), on=["root", "year"], how="left")
    cp = y.year.map(CPI).astype(float) / CPI[2023]
    rev = y.rev_total_current; exp = y.exp_total_current; tui = y.rev_tuition_fees_net.fillna(y.rev_tuition_fees_gross); aux = y.rev_auxiliary_enterprises_net.fillna(y.rev_auxiliary_enterprises_gross)
    fte = y.fte_ug.fillna(0) + y.fte_gr.fillna(0); fte = fte.where(fte > 0)
    debt = y.longterm_debt.fillna(y.plant_prop_equip_debt); net = y.assets_net.fillna(y.equity_total).fillna(y.equity_end)
    f = pd.DataFrame({"root": y.root, "year": y.year})
    lg = lambda v: np.log(v.where(v > 0)); rat = lambda a, b: (a / b.where(b > 0)).clip(-5, 5)
    f["l_fte"], f["l_heads"], f["ug_share"], f["load"] = lg(fte), lg(y.heads), rat(y.fte_ug, fte), rat(fte, y.heads)
    f["l_fac"], f["stu_fac"], f["fac_pay"] = lg(y.fac_n), rat(fte, y.fac_n * 20), lg(y.fac_pay / y.fac_n.where(y.fac_n > 0) / cp)
    f["l_rev"], f["l_exp"], f["s_tui"], f["s_aux"], f["s_inv"], f["s_gift"] = lg(rev / cp), lg(exp / cp), rat(tui, rev), rat(aux, rev), rat(y.rev_investment_return, rev), rat(y.rev_gifts_grants_contracts, rev)
    f["e_ins"], f["e_sal"], f["e_int"], f["e_dep"], f["e_sch"] = rat(y.exp_instruc_total, exp), rat(y.exp_total_salaries, exp), rat(y.exp_total_interest, exp), rat(y.exp_total_depr, exp), rat(y.sch_total_student_aid, rev)
    f["l_ass"], f["l_debt"], f["l_endow"], f["net_exp"] = lg(y.assets / cp), lg(debt / cp), lg(y.endowment_end.fillna(y.own_endowment_assets) / cp), rat(net, exp)
    f["margin"] = rat(rev - exp, rev); f["liq"] = rat(net - y.plant_prop_equip_net.fillna(0) + debt.fillna(0), exp)
    eb = rev - exp + y.exp_total_interest.fillna(0) + y.exp_total_depr.fillna(0); f["ebida"] = rat(eb, rev); f["debt_ebida"] = (debt / eb.where(eb > 0)).clip(0, 50); f["lev"] = rat(y.liabilities, y.assets)
    f["l_ap"], f["admit"], f["yield_"], f["ret"], f["cohort"] = lg(y.ap), rat(y.ad, y.ap), rat(y.en, y.ad), y.ret, lg(y.cohort); f["l_ftepay"] = lg(tui / cp / fte)
    f = f.sort_values(["root", "year"]).reset_index(drop=True)
    # changes over one year (only when the previous row is the previous year)
    g = f.groupby("root"); prev = g.shift(1); ok = (f.year - prev.year) == 1
    for c in ("l_fte", "l_heads", "l_fac", "l_rev", "l_exp", "margin", "liq", "lev", "l_ap"): f["d_" + c] = (f[c] - prev[c]).where(ok).clip(-3, 3)
    roll = lambda c, w: g[c].transform(lambda s: s.rolling(w, min_periods=2).max())
    f["dn_rev"] = ((f.l_rev - roll("l_rev", 6)) < np.log(.9)).where(f.l_rev.notna()).astype(float); f["dn_fte"] = ((f.l_fte - roll("l_fte", 6)) < np.log(.9)).where(f.l_fte.notna()).astype(float)
    f["gap_rev"], f["gap_fte"] = f.l_rev - roll("l_rev", 6), f.l_fte - roll("l_fte", 6)
    f["neg"] = (f.margin < 0).where(f.margin.notna()).astype(float); f["neg5"] = f.groupby("root").neg.transform(lambda s: s.rolling(5, min_periods=1).sum())
    f["fall5"] = (f.d_l_fte < np.log(.95)).astype(float); f["fall3"] = f.groupby("root").fall5.transform(lambda s: s.rolling(3, min_periods=3).sum())
    f = f.drop(columns=["fall5"]); cols = [c for c in f if c not in ("root", "year")]
    # rows
    c = closures(); m = c[c.main].sort_values("d").drop_duplicates("root").set_index("root").d
    st = d[["root", "year", "owner", "control", "level4", "lev", "t4", "sector", "state", "name", "hbcu", "locale", "units", "degree"]].copy()
    P = []
    for t in range(2002, 2028):
        a = st[(st.year == t - 2) & (st.t4 == 1) & st.control.isin([2, 3])].drop(columns=["year", "t4"]).copy(); a["t"] = t
        a["close"] = a.root.map(m); a = a[~(a.close < pd.Timestamp(t, 1, 1))]; P.append(a)
    x = pd.concat(P, ignore_index=True)
    x["y3"] = (x.close.dt.year <= x.t + 2).astype(float); x["k"] = (x.close.dt.year - x.t)                       # k = years until closing
    F = f.rename(columns={c: c for c in cols})
    for L in (2, 3, 4, 5):
        z = F.copy(); z["t"] = z.year + L; z = z.drop(columns="year").rename(columns={c: f"{c}_{L}" for c in cols}); x = x.merge(z, on=["root", "t"], how="left")
    s = _comp(); s = s.sort_values("year")
    for L in (2, 3, 4): x = x.merge(s.assign(t=s.year + L).drop(columns="year").rename(columns={"score": f"score_{L}"}), on=["root", "t"], how="left")
    h = _hcm(); h["yy"] = h.ym.str[:4].astype(int); h["mm"] = h.ym.str[5:].astype(int)
    lag = h[h.mm <= 3].groupby(["yy", "root"]).hcm.max().reset_index(); x = x.merge(lag.assign(t=lag.yy + 2)[["root", "t", "hcm"]].rename(columns={"hcm": "hcm_lag2"}), on=["root", "t"], how="left")
    now = h[h.mm == 9]; x = x.merge(now.assign(t=now.yy + 1)[["root", "t", "hcm"]].rename(columns={"hcm": "hcm_now"}), on=["root", "t"], how="left")
    pr = h[h.mm == 9]; x = x.merge(pr.assign(t=pr.yy + 2)[["root", "t", "hcm"]].rename(columns={"hcm": "hcm_prev"}), on=["root", "t"], how="left")
    for c_, y0 in (("hcm_lag2", 2017), ("hcm_now", 2016), ("hcm_prev", 2017)): x[c_] = np.where(x.t >= y0, x[c_].fillna(0), np.nan)
    # fresh aid volume: quarters up to Jul-Sep of t-1 (index 4*(t-1)+2)
    q = pd.read_parquet(OUT + "quarters.parquet"); q["usd"] = q.loan_usd + q.pell_usd
    if noise:
        r = np.random.default_rng(5)
        for v in ("loan_usd", "pell_usd", "pell_rec", "loan_rec"): q[v] = q[v] * np.exp(r.normal(0, noise, len(q)))
        q["usd"] = q.loan_usd + q.pell_usd
    Q = {v: q.pivot(index="root", columns="q", values=v) for v in ("usd", "loan_usd", "pell_usd", "pell_rec", "loan_rec")}
    own = x[["root", "t", "owner"]]
    def yr(v, e): cs = [k for k in range(e - 3, e + 1) if k in Q[v]]; return Q[v][cs].fillna(0).sum(axis=1) if len(cs) == 4 else None
    P = []
    for t in range(2008, 2028):
        e = 4 * (t - 1) + 2; o = pd.DataFrame(index=Q["usd"].index); o["t"] = t
        A = {j: yr("usd", e - 4 * j) for j in range(4)}; Pe = {j: yr("pell_usd", e - 4 * j) for j in range(4)}
        lgv = lambda s: np.log(s.where(s > 1000))
        o["a_l"] = lgv(A[0]); o["p_l"] = lgv(Pe[0]) if Pe[0] is not None else np.nan; o["p_share"] = (Pe[0] / A[0].where(A[0] > 0)).clip(0, 1)
        for j in (1, 2, 3):
            if A[j] is not None: o[f"a_d{j}"] = (lgv(A[0]) - lgv(A[j])).clip(-4, 4).where(A[0] > 1000, np.where(A[j] > 1000, -5, np.nan)); o[f"p_d{j}"] = (lgv(Pe[0]) - lgv(Pe[j])).clip(-4, 4)
        for nm, v in (("q", "usd"), ("r", "pell_rec"), ("s", "loan_rec")):                  # last quarter and last two quarters against the same a year before
            Z = Q[v]; w = lambda k: Z[k].fillna(0) if k in Z else None
            if w(e - 4) is not None:
                o[f"{nm}_y1"] = (np.log1p(w(e)) - np.log1p(w(e - 4))).clip(-12, 12)
            if w(e - 5) is not None: o[f"{nm}_h1"] = (np.log1p(w(e) + w(e - 1)) - np.log1p(w(e - 4) + w(e - 5))).clip(-12, 12)
            if w(e - 8) is not None: o[f"{nm}_y2"] = (np.log1p(w(e)) - np.log1p(w(e - 8))).clip(-12, 12)
        o["zeros"] = sum((Q["usd"][k].fillna(0) < 1000).astype(int) for k in range(e - 3, e + 1)); o["last0"] = (Q["usd"][e].fillna(0) < 1000).astype(float)
        P.append(o.reset_index())
    x = x.merge(pd.concat(P), on=["root", "t"], how="left"); x["noaid"] = np.where(x.t >= 2008, x.a_l.isna().astype(float), np.nan)
    # own branches and the owner's other colleges closing (dates up to 30 September t-1)
    br = c[~c.main]; mains = c[c.main].sort_values("d").drop_duplicates("root")
    ownyear = d[["root", "year", "owner"]]
    lo = ownyear.sort_values("year").drop_duplicates("root", keep="last").set_index("root").owner
    mains = mains.assign(owner=mains.root.map(lo)); br = br.assign(owner=br.root.map(lo))
    P = []
    for t in range(2002, 2028):
        e = pd.Timestamp(t - 1, 9, 30); a = x[x.t == t][["root", "t", "owner"]].copy()
        for w, nm in ((365, "1"), (1095, "3")):
            b = br[(br.d <= e) & (br.d > e - pd.Timedelta(days=w))]; a["br" + nm] = a.root.map(b.groupby("root").size()).fillna(0)
            mm = mains[(mains.d <= e) & (mains.d > e - pd.Timedelta(days=w))]; a["ow_cl" + nm] = a.owner.map(mm.groupby("owner").size()).fillna(0); a["ow_br" + nm] = a.owner.map(b.groupby("owner").size()).fillna(0)
        a["ow_n"] = a.groupby("owner").root.transform("size"); P.append(a.drop(columns="owner"))
    x = x.merge(pd.concat(P), on=["root", "t"], how="left")
    for v in ("a_d1", "q_y1", "r_y1", "a_d2"): x["ow_" + v] = x.groupby(["t", "owner"])[v].transform("median")
    x["ow_hcm"] = x.groupby(["t", "owner"]).hcm_now.transform("max")
    x.to_parquet(OUT + dest); print(x.shape); z = x[x.t <= 2021]
    print(z.groupby("t").agg(n=("root", "size"), closed=("y3", "sum"), owners=("owner", "nunique"), fin=("l_rev_2", lambda s: s.notna().mean()), aid=("a_d1", lambda s: s.notna().mean()), score=("score_2", lambda s: s.notna().mean())).round(2).to_string())


META = ["root", "t", "owner", "close", "y3", "k", "state", "name", "hbcu", "locale", "control", "units", "degree"]
def feats(x):
    lag = [c for c in x if re.search(r"_[2345]$", c) and not c.startswith("a_") and not c.startswith("q_") and not c.startswith("r_") and not c.startswith("s_y")]
    lag = [c for c in lag if c not in ("q_y2", "r_y2", "s_y2")]
    theirs = lag + ["hcm_lag2", "sector", "level4", "lev", "t"]
    fresh = [c for c in x if c not in META and c not in theirs]
    assert not {"y2", "y3", "close", "k"} & set(theirs + fresh), "an answer column is among the inputs"
    return theirs, fresh


def xgb(deep=True, seed=0, n=None):
    from xgboost import XGBClassifier
    k = dict(n_estimators=100) if deep else dict(n_estimators=400, max_depth=4, learning_rate=.05, subsample=.8, colsample_bytree=.5, min_child_weight=5)
    return XGBClassifier(**k, n_jobs=int(os.environ.get("OMP_NUM_THREADS", 3)), random_state=seed, tree_method="hist", eval_metric="logloss")


def score(p, y):
    from sklearn.metrics import roc_auc_score, average_precision_score
    o = np.argsort(-p, kind="stable"); y = np.asarray(y); n = len(y)
    return dict(top100=int(y[o[:100]].sum()), top500=int(y[o[:500]].sum()), auc=round(roc_auc_score(y, p), 4), ap=round(average_precision_score(y, p), 4), dec=round(y[o[:n // 10]].mean(), 4))


def parta(reps=20):
    from collections import defaultdict
    x = pd.read_parquet(OUT + "x.parquet"); x = x[x.t <= 2021].reset_index(drop=True); X, _ = feats(x)
    M = x[X].astype(np.float32); y = x.y3.values.astype(int); t = x.t.values; hz = (t >= 2006) & (t <= 2020)
    og = x.owner.values; cg = x.root.values
    print("rows", len(x), "closed", y.sum(), "in 2006-2020", hz.sum(), y[hz].sum(), "features", len(X), flush=True)
    out = {}
    for name, deep in (("default", True), ("small", False)):
        A4 = np.full(len(x), np.nan)
        for T in range(2006, 2021): tr = t <= T - 3; te = t == T; A4[te] = xgb(deep).fit(M[tr], y[tr]).predict_proba(M[te])[:, 1]
        S = defaultdict(list); keep = []
        for s in range(reps if deep else 8):
            r = np.random.default_rng(s); te = r.random(len(x)) < .25; ev = te & hz; P = {"A4": A4[ev]}
            P["A1"] = xgb(deep, s).fit(M[~te], y[~te]).predict_proba(M[ev])[:, 1]
            for nm, g in (("A2", cg), ("A3", og)):                                    # leave out every college (owner) of the test rows, in 5 folds of colleges so training stays large
                u = pd.unique(g); fold = dict(zip(u, r.integers(0, 4, len(u)))); fo = np.array([fold[v] for v in g]); p = np.full(len(x), np.nan)
                for k in range(4): a = fo != k; b = (fo == k) & ev; p[b] = xgb(deep, s).fit(M[a], y[a]).predict_proba(M[b])[:, 1]
                P[nm] = p[ev]
            p = np.full(len(x), np.nan)
            for T in range(2006, 2021):
                pool = np.where(~te)[0]; n = min((t <= T - 3).sum(), len(pool)); a = r.choice(pool, n, replace=False); b = ev & (t == T); p[b] = xgb(deep, s).fit(M.iloc[a], y[a]).predict_proba(M[b])[:, 1]
            P["A5"] = p[ev]
            for k, v in P.items(): S[k].append(score(v, y[ev]))
            idx = np.where(ev)[0]; keep.append({k: idx[np.argsort(-v, kind="stable")[:100]] for k, v in P.items()})
            twin = [np.isin(cg[i], cg[(~te) & (y == 1)]).mean() for i in [keep[-1]["A1"]]][0]
            S["_"].append(dict(twin=round(float(twin), 3), colleges=int(pd.unique(cg[keep[-1]["A1"]]).size), owners=int(pd.unique(og[keep[-1]["A1"]]).size), n=int(ev.sum()), closed=int(y[ev].sum())))
            print(name, s, {k: v[-1].get("top100", v[-1]) for k, v in S.items()}, flush=True)
        # owners resampled: A1 minus A4 hits per 100
        r = np.random.default_rng(1); uo, inv = np.unique(og, return_inverse=True); D = []
        for b in range(2000):
            w = np.bincount(r.integers(0, len(uo), len(uo)), minlength=len(uo))[inv]; K = keep[b % len(keep)]; f = lambda i: (w[i] * y[i]).sum() / max(w[i].sum(), 1); D.append(100 * (f(K["A1"]) - f(K["A4"])))
        out[name] = {k: {m: round(float(np.mean([z[m] for z in v])), 4) for m in v[0]} for k, v in S.items()}; out[name]["A1_minus_A4"] = [round(float(np.mean(D)), 1), *[round(float(v), 1) for v in np.percentile(D, [2.5, 97.5])]]
        print(name, json.dumps(out[name], indent=0), flush=True)
    json.dump(out, open(RES + "parta.json", "w"), indent=1)


# ---------- part B
def sets(x):
    A, F = feats(x)
    near = [c for c in A if c.endswith(("_2", "_3")) or c in ("hcm_lag2", "sector", "level4", "lev")]
    return {"theirs": A, "fresh": F, "all": [c for c in A if c != "t"] + F, "near": near + F, "one": ["a_d1"]}


def stack(x, cols, T, extra=None):
    """one line per college-year and year of the window that was already over on 1 January of T"""
    P, Y, S = [], [], []
    for k in (0, 1, 2):
        a = x[(x.t + k <= T - 1) & (x.t < T) & ~(x.k < k)]
        m = a[cols].astype(np.float32).copy(); m["kk"] = k; P.append(m); Y.append((a.k == k).astype(int).values); S.append(a.t.values)
    return pd.concat(P, ignore_index=True), np.concatenate(Y), np.concatenate(S)


def fit_stack(x, cols, T, seeds=3, half=None, cut=0, **kw):
    from lightgbm import LGBMClassifier
    M, y, s = stack(x, cols, T - cut); te = x[x.t == T]; q = []
    w = None if half is None else .5 ** ((T - 1 - s) / half)
    par = dict(n_estimators=500, learning_rate=.03, num_leaves=15, min_child_samples=40, subsample=.7, subsample_freq=1, colsample_bytree=.3, reg_lambda=5, verbose=-1, n_jobs=int(os.environ.get("OMP_NUM_THREADS", 3))); par.update(kw)
    ms = [LGBMClassifier(**par, random_state=i).fit(M, y, sample_weight=w) for i in range(seeds)]
    for k in (0, 1, 2):
        m = te[cols].astype(np.float32).copy(); m["kk"] = k; q.append(np.mean([z.predict_proba(m)[:, 1] for z in ms], axis=0))
    return te.index, 1 - (1 - q[0]) * (1 - q[1]) * (1 - q[2]), q


def fit_direct(x, cols, T, seeds=3, deep=False, cut=0):
    tr = x[x.t <= T - 3 - cut]; te = x[x.t == T]
    return te.index, np.mean([xgb(deep, i).fit(tr[cols].astype(np.float32), tr.y3.astype(int)).predict_proba(te[cols].astype(np.float32))[:, 1] for i in range(seeds)], axis=0)


def dev():
    from sklearn.metrics import average_precision_score as ap
    x = pd.read_parquet(OUT + "x.parquet"); x = x[x.t <= 2012].reset_index(drop=True); C = sets(x); Y = range(2009, 2013)
    O = {"rival: theirs, default": lambda T: fit_direct(x, C["theirs"], T, 1, True), "theirs, small trees": lambda T: fit_direct(x, C["theirs"], T, 2),
         "all, direct": lambda T: fit_direct(x, C["all"], T, 2), "all, yearly": lambda T: fit_stack(x, C["all"], T)[:2], "near, yearly": lambda T: fit_stack(x, C["near"], T)[:2],
         "theirs, yearly": lambda T: fit_stack(x, [c for c in C["theirs"] if c != "t"], T)[:2], "fresh only, yearly": lambda T: fit_stack(x, C["fresh"] + ["sector", "level4", "l_fte_2", "l_rev_2"], T)[:2],
         "near, yearly, half-life 4": lambda T: fit_stack(x, C["near"], T, half=4)[:2], "near, yearly, tiny trees": lambda T: fit_stack(x, C["near"], T, num_leaves=6, n_estimators=700)[:2],
         "near, yearly, fewer": lambda T: fit_stack(x, C["near"], T, n_estimators=250)[:2]}
    print("base", x[x.t.between(2009, 2012)].groupby("t").y3.mean().round(4).to_dict()); keep = {}
    for n, f in O.items():
        r = []; tot = [0, 0]; h = 0
        for T in Y:
            i, p = f(T); y = x.y3.values[i]; r.append(ap(y, p)); h += y[np.argsort(-p)[:27]].sum(); tot[0] += p.sum(); tot[1] += y.sum(); keep[(n, T)] = (i, p)
        print(f"{n:32s} AP {np.mean(r):.4f}  {np.round(r,3)}  top27x4 {int(h)}  expected {tot[0]:.0f} actual {tot[1]:.0f}", flush=True)
    for a, b in (("near, yearly", "theirs, yearly"), ("near, yearly", "all, direct"), ("all, yearly", "all, direct")):
        r = [ap(x.y3.values[keep[(a, T)][0]], (pd.Series(keep[(a, T)][1]).rank() + pd.Series(keep[(b, T)][1]).rank()).values) for T in Y]; print("blend", a, "+", b, round(np.mean(r), 4))
    one = []
    for T in Y: z = x[x.t == T]; one.append(ap(z.y3, (-z.a_d1).fillna((-z.a_d1).median())))
    print("one number (change in aid)", round(np.mean(one), 4))


OURS = dict(num_leaves=6, n_estimators=700)


def preds(x, years, seeds=5, which=None):
    """every method, trained only on the past, for the given years"""
    C = sets(x); P = pd.DataFrame(index=x.index)
    M = {"ours": lambda T: fit_stack(x, C["near"], T, seeds, **OURS)[:2], "study": lambda T: fit_direct(x, C["theirs"], T, seeds, True), "study_small": lambda T: fit_direct(x, C["theirs"], T, seeds),
         "ours_nofresh": lambda T: fit_stack(x, [c for c in C["near"] if c not in C["fresh"]], T, seeds, **OURS)[:2], "study_plus_fresh": lambda T: fit_direct(x, C["all"], T, seeds)}
    for n in (which or M):
        for T in years: i, p = M[n](T); P.loc[i, n] = p
        print(n, "done", flush=True)
    z = x.loc[P.index]
    P["one"] = (-z.a_d1).groupby(z.t).transform(lambda s: s.fillna(s.median()))
    P["flags"] = (z.hcm_now.fillna(0) == 2) * 3 + (1.5 - z.score_3.fillna(z.score_4).fillna(1.5)).clip(0, 2.5)
    return P


def judge(x, P, years, B=2000):
    from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
    z = x[x.t.isin(years)]; P = P.loc[z.index]; y = z.y3.values; g = pd.factorize(z.owner)[0]; t = z.t.values; n = {}
    r27 = {m: P[m].groupby(z.t).rank(ascending=False, method="first").values for m in P}; size = z.groupby("t").root.transform("size").values
    for m in P:
        p = P[m].values; pick = r27[m] <= 27; ten = r27[m] <= size * .1; o = np.argsort(-p, kind="stable")[:100]
        n[m] = dict(ap=round(ap(y, p), 4), ap_year=round(np.mean([ap(y[t == T], p[t == T]) for T in years]), 4), auc=round(auc(y, p), 4), top27=int(y[pick].sum()), of=int(pick.sum()), found10=round(y[ten].sum() / y.sum(), 4), pooled100=int(y[o].sum()))
        if m not in ("one", "flags"): n[m].update(expected=round(p.sum()), actual=int(y.sum()), brier=round(1 - ((p - y) ** 2).mean() / ((y - y.mean()) ** 2).mean(), 4))
    r = np.random.default_rng(2); D = {m: [] for m in P if m != "ours"}; OA = []
    for b in range(B):
        w = np.bincount(r.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g]; k = w > 0; a = ap(y[k], P.ours.values[k], sample_weight=w[k]); OA.append(a)
        for m in D: D[m].append(a - ap(y[k], P[m].values[k], sample_weight=w[k]))
    n["ours"]["ap_95"] = [round(float(v), 4) for v in np.percentile(OA, [2.5, 97.5])]
    for m in D: n[m]["ours_ahead"] = [round(float(v), 4) for v in (np.mean(D[m]), *np.percentile(D[m], [2.5, 97.5]))]
    return n


def look():
    x = pd.read_parquet(OUT + "x.parquet"); x = x[x.t <= 2021].reset_index(drop=True); Y = list(range(2013, 2022))
    P = preds(x, Y); P.to_parquet(OUT + "p_look.parquet"); n = judge(x, P, Y); json.dump(n, open(RES + "look.json", "w"), indent=1)
    for m, v in n.items(): print(f"{m:18s}", v)
    z = x[x.t.isin(Y)]
    for T in Y: k = z.index[z.t == T]; print(T, "closed", int(z.y3[k].sum()), "| hits in 27:", {m: int(z.y3[P.loc[k, m].sort_values(ascending=False).index[:27]].sum()) for m in ("ours", "study", "study_small", "one", "flags")}, "| expected ours", round(P.loc[k, "ours"].sum()))


def ipeds_closed():
    d = pd.read_csv(R + "ipeds/colleges_ipeds_directory.csv", usecols=["year", "opeid", "date_closed", "inst_control"], dtype={"opeid": str, "date_closed": str}, low_memory=False)
    d = d[(d.year >= 2017) & d.opeid.astype(str).str.zfill(8).str.endswith("00") & d.inst_control.isin([2, 3])]; d["root"] = d.opeid.str.zfill(8).str[:6]
    d["dc"] = pd.to_datetime(d.date_closed, format="%m/%d/%Y", errors="coerce"); return d.dropna(subset=["dc"]).sort_values("year").groupby("root").dc.last()


def exam2(T=2024, last=2025):
    from sklearn.metrics import average_precision_score as ap
    x = pd.read_parquet(OUT + "x.parquet"); x = x[(x.t <= T)].copy(); dc = ipeds_closed().reindex(x.root).values
    y2 = ((pd.Series(dc, index=x.index) >= pd.Timestamp(T, 1, 1)) & (pd.Series(dc, index=x.index) < pd.Timestamp(last + 1, 1, 1))).astype(int)
    ok = ~((x.t == T) & (pd.Series(dc, index=x.index) < pd.Timestamp(T, 1, 1))); x = x[ok].reset_index(drop=True); y2 = y2[ok].reset_index(drop=True)  # answers stay outside the table
    P = preds(x, [T], which=["ours", "study", "study_small", "ours_nofresh"]); P = P[x.t == T]; z = x.loc[P.index]; y = y2.loc[P.index].values; g = pd.factorize(z.owner)[0]; n = dict(rows=len(z), closed=int(y.sum()))
    four = ((z.control == 2) & (z.level4 == 1)).values; r = np.random.default_rng(2)
    W = [np.bincount(r.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g] for _ in range(1000)]
    for m in P:
        p = P[m].fillna(P[m].median()).values; o = np.argsort(-p, kind="stable"); ten = np.zeros(len(p), bool); ten[o[:len(p) // 10]] = True
        n[m] = dict(ap=round(ap(y, p), 4), top27=int(y[o[:27]].sum()), top50=int(y[o[:50]].sum()), top100=int(y[o[:100]].sum()), found10=round(y[ten].sum() / y.sum(), 3), four_year_nonprofit_found10=f"{int(y[ten & four].sum())} of {int(y[four].sum())}")
        if m != "ours": q = P.ours.values; D = [ap(y[w > 0], q[w > 0], sample_weight=w[w > 0]) - ap(y[w > 0], p[w > 0], sample_weight=w[w > 0]) for w in W]; n[m]["ours_ahead"] = [round(float(v), 4) for v in (np.mean(D), *np.percentile(D, [2.5, 97.5]))]
    json.dump(n, open(RES + f"exam_{T}.json", "w"), indent=1); [print(k, v) for k, v in n.items()]
    P.assign(name=z.name, state=z.state, y2=y).to_parquet(OUT + f"p_{T}.parquet")


SLOW = ("l_fte", "l_heads", "ug_share", "load", "l_fac", "stu_fac", "fac_pay", "l_ap", "admit", "yield_", "ret", "cohort", "d_l_fte", "d_l_heads", "d_l_fac", "d_l_ap", "gap_fte", "dn_fte", "fall3")


def todaycols(x):
    """only what is public on 1 January: enrollment facts 3+ years back, finances 4+ years back"""
    A, F = feats(x); st = lambda c: c.rsplit("_", 1)
    base = [c for c in A if c[-2:] in ("_3", "_4", "_5") and not c.startswith("score") and ((st(c)[0] in SLOW and c[-1] in "34") or (st(c)[0] not in SLOW and c[-1] in "45"))] + ["sector", "level4", "lev"]
    return base, [c for c in F if c not in ("br1", "br3", "ow_br1", "ow_br3")]


def todaycheck():
    from sklearn.metrics import average_precision_score as ap
    x = pd.read_parquet(OUT + "x.parquet"); x = x[x.t <= 2024].reset_index(drop=True); base, fr = todaycols(x); print(len(base), "yearly", len(fr), "fresh")
    M = {"today": lambda T: fit_stack(x, base + fr, T, 3, **OURS)[:2], "study_old_facts": lambda T: fit_direct(x, base + ["t"], T, 3), "today_nofresh": lambda T: fit_stack(x, base, T, 3, **OURS)[:2]}
    P = pd.DataFrame(index=x.index)
    for n, f in M.items():
        for T in list(range(2013, 2022)) + [2024]: i, p = f(T); P.loc[i, n] = p
    P = P.dropna(); P["ours"] = P.today; Y = list(range(2013, 2022)); z = x.loc[P.index]
    n = judge(x[x.t <= 2021], P[(z.t <= 2021).values], Y, 1000); dc = pd.Series(ipeds_closed().reindex(z.root).values, index=z.index)
    k = (z.t == 2024) & ~(dc < pd.Timestamp(2024, 1, 1)); y = ((dc >= pd.Timestamp(2024, 1, 1)) & (dc < pd.Timestamp(2026, 1, 1))).astype(int)[k]
    n["exam 2024"] = {m: dict(ap=round(ap(y, P[m][k]), 4), top50=int(y[P[m][k].sort_values(ascending=False).index[:50]].sum())) for m in M}
    json.dump(n, open(RES + "today_check.json", "w"), indent=1, default=float); [print(a, b) for a, b in n.items()]


def later_closures():
    """main campuses closed after the government list ends: college directory first, accreditors' records second"""
    import zipfile, io
    a = zipfile.ZipFile(R + "dapip/d.zip"); rd = lambda n: pd.read_csv(io.BytesIO(a.read(n)), dtype=str, encoding_errors="replace", low_memory=False)
    I, A = rd("InstitutionCampus.csv"), rd("AccreditationActions.csv"); q = A[A.ActionDescription == "Institution Closed"].merge(I[["DapipId", "OpeId", "LocationType"]], on="DapipId")
    q = q[q.OpeId.fillna("").str.zfill(8).str.endswith("00") & (q.LocationType == "Institution") & (q.OpeId.fillna("").str.len() > 4)]; q["root"] = q.OpeId.str.zfill(8).str[:6]
    q = pd.to_datetime(q.set_index("root").ActionDate, errors="coerce").dropna().groupby(level=0).min(); d = ipeds_closed().combine_first(q); return d[d > LAST]


def seal(T=2027):
    import hashlib, datetime
    x = pd.read_parquet(OUT + "x.parquet"); base, fr = todaycols(x); L = later_closures()
    old = closures(); old = old[old.main].sort_values("d").drop_duplicates("root").set_index("root").d; m = pd.concat([old, L[~L.index.isin(old.index)]])
    x = x[(x.t < 2024) | (x.t == T)]; x = x[~((x.t == T) & x.root.isin(m[m < pd.Timestamp(T, 1, 1)].index))].reset_index(drop=True)
    own = pd.read_parquet(OUT + "x.parquet", columns=["root", "t", "owner"]).sort_values("t").drop_duplicates("root", keep="last").set_index("root").owner; w = pd.DataFrame({"d": m, "owner": own.reindex(m.index)}); e = pd.Timestamp(T - 1, 9, 30); k = x.t == T
    for days, c in ((365, "ow_cl1"), (1095, "ow_cl3")): x.loc[k, c] = x.owner[k].map(w[(w.d <= e) & (w.d > e - pd.Timedelta(days=days))].groupby("owner").size()).fillna(0)
    # training windows end in 2023, so T is given as 2024 for the cut and the rows of T are forecast
    from lightgbm import LGBMClassifier
    cols = base + fr; M, y, _ = stack(x[x.t < 2024], cols, 2024); te = x[k]; q = []
    par = dict(learning_rate=.03, min_child_samples=40, subsample=.7, subsample_freq=1, colsample_bytree=.3, reg_lambda=5, verbose=-1, n_jobs=int(os.environ.get("OMP_NUM_THREADS", 3)), **OURS)
    ms = [LGBMClassifier(**par, random_state=i).fit(M, y) for i in range(5)]
    for kk in (0, 1, 2): z = te[cols].astype(np.float32).copy(); z["kk"] = kk; q.append(np.mean([v.predict_proba(z)[:, 1] for v in ms], axis=0))
    o = te[["root", "name", "state", "control", "level4", "owner", "zeros"]].copy(); o["p3"] = 1 - (1 - q[0]) * (1 - q[1]) * (1 - q[2]); o["p1"] = q[0]; o = o.sort_values("p3", ascending=False)
    o["paid_last_year"] = o.zeros.fillna(4) < 4; R_ = [dict(opeid6=r.root, name=r.name_, state=r.state, control=int(r.control), four_year=int(r.level4), aid_paid_last_4_quarters=bool(r.paid_last_year), closes_2027=round(float(r.p1), 4), closes_2027_to_2029=round(float(r.p3), 4)) for r in o.rename(columns={"name": "name_"}).itertuples()]
    J = dict(sealed=datetime.datetime.now().astimezone().isoformat(timespec="seconds"), private="names never go to the public repo or a public page", what="chance that the main campus of a private college in federal aid closes in 2027, 2028 or 2029", truth="government closed-school list, else the college directory's closing date",
             data="enrollment to 2024, finances to 2023, aid and cash-monitoring to September 2026", trained_on="closures 1996 to October 2023", colleges=len(R_), expected_2027=round(float(o.p1.sum()), 1), expected_2027_to_2029=round(float(o.p3.sum()), 1), calls=R_)
    f = "ledger/world2027/colleges_2027.json"; assert not os.path.exists(f), "already sealed"
    b = json.dumps(J, indent=0).encode(); open(f, "wb").write(b); print(f, "sha256", hashlib.sha256(b).hexdigest()); pp = o[o.paid_last_year]
    print("colleges", len(o), "| paid aid in the last year", len(pp), "| expected 2027 %.0f, 2027-2029 %.0f (paid only %.0f and %.0f)" % (o.p1.sum(), o.p3.sum(), pp.p1.sum(), pp.p3.sum())); print("above 30%%: %d, above 50%%: %d; four-year nonprofits: expected %.0f of %d" % ((pp.p3 > .3).sum(), (pp.p3 > .5).sum(), pp.p3[(pp.control == 2) & (pp.level4 == 1)].sum(), ((pp.control == 2) & (pp.level4 == 1)).sum()))
    print("later closures used", len(L), L.dt.year.value_counts().sort_index().to_dict())


def strict():
    x = pd.read_parquet(OUT + "x.parquet"); x = x[x.t <= 2021].reset_index(drop=True); base, fr = todaycols(x); fr = [c for c in fr if not c.startswith("ow_cl")]; Y = list(range(2013, 2022))
    M = {"ours": lambda T: fit_stack(x, base + fr, T, 5, cut=1, **OURS)[:2], "study_small": lambda T: fit_direct(x, base + ["t"], T, 5, cut=1), "study": lambda T: fit_direct(x, base + ["t"], T, 5, True, cut=1), "ours_nofresh": lambda T: fit_stack(x, base, T, 5, cut=1, **OURS)[:2]}
    P = pd.DataFrame(index=x.index)
    for n, f in M.items():
        for T in Y: i, p = f(T); P.loc[i, n] = p
        print(n, "done", flush=True)
    P = P.dropna(); z = x.loc[P.index]; P["one"] = (-z.a_d1).groupby(z.t).transform(lambda s: s.fillna(s.median())); P.to_parquet(OUT + "p_strict.parquet")
    j = (z.close >= pd.to_datetime(z.t.astype(str) + "-01-01")) & (z.close < pd.to_datetime(z.t.astype(str) + "-07-01"))
    top = z.assign(p=P.ours).sort_values("p", ascending=False).drop_duplicates(["t", "owner"]).index
    S = {"all": z.index, "no closings January to June": z.index[~j], "aid still paid last quarter": z.index[z.last0 == 0], "four-year nonprofit": z.index[(z.control == 2) & (z.level4 == 1)], "one per owner (ours' riskiest)": top}; R_ = {}
    for n, i in S.items():
        R_[n] = judge(x.loc[i], P.loc[i], Y, 1000); print("==", n, len(i), int(x.y3[i].sum())); [print("  ", a, {k: v for k, v in b.items() if k in ("ap", "auc", "top27", "of", "found10", "expected", "ours_ahead", "ap_95")}) for a, b in R_[n].items()]
    json.dump(R_, open(RES + "strict.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
