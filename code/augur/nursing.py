"""Nursing homes: the holidays, and which homes will be cited for hurting someone. Plan: research/nursing/PLAN.md. python -m augur.nursing days | holidays"""
import json, sys, warnings
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

warnings.filterwarnings("ignore")
ROOT = DATA / "nursing"; RES = Path("research/nursing")
NUR = ["rndon", "rnadmin", "rn", "lpnadmin", "lpn", "cna", "natrn", "medaide"]


def load(q, cols=None):
    d = pd.read_parquet(ROOT / f"day/{q}.parquet", columns=cols); return d


def easter(y):
    a, b, c = y % 19, y // 100, y % 100; d = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30; e = (32 + 2 * (b % 4) + 2 * (c // 4) - d - c % 4) % 7; f = d + e - 7 * ((a + 11 * d + 22 * e) // 451) + 114
    return pd.Timestamp(y, f // 31, f % 31 + 1)


def nth(y, m, wd, n):
    d = pd.date_range(f"{y}-{m:02d}-01", periods=31); d = d[(d.month == m) & (d.weekday == wd)]; return d[n]


SB = {2017: "02-05", 2018: "02-04", 2019: "02-03", 2020: "02-02", 2021: "02-07", 2022: "02-13", 2023: "02-12", 2024: "02-11", 2025: "02-09", 2026: "02-08"}


def holidays(y):
    return {"New Year's Day": pd.Timestamp(y, 1, 1), "Super Bowl Sunday": pd.Timestamp(f"{y}-{SB[y]}"), "Easter Sunday": easter(y), "Mother's Day": nth(y, 5, 6, 1), "Memorial Day": nth(y, 5, 0, -1), "Father's Day": nth(y, 6, 6, 2), "4 July": pd.Timestamp(y, 7, 4),
            "Labor Day": nth(y, 9, 0, 0), "Halloween": pd.Timestamp(y, 10, 31), "Thanksgiving": nth(y, 11, 3, 3), "day after Thanksgiving": nth(y, 11, 3, 3) + pd.Timedelta(days=1), "Christmas Eve": pd.Timestamp(y, 12, 24), "Christmas Day": pd.Timestamp(y, 12, 25), "26 December": pd.Timestamp(y, 12, 26), "New Year's Eve": pd.Timestamp(y, 12, 31)}


def days():
    """country totals per day: hours per resident, homes without a registered nurse"""
    O = []
    for f in sorted((ROOT / "day").glob("*.parquet")):
        d = pd.read_parquet(f); d = d[d.census >= 10]; d["tot"] = d[NUR].sum(axis=1); d["rnall"] = d.rndon + d.rnadmin + d.rn; d["pr"] = d.tot / d.census; d = d[(d.pr > 0.5) & (d.pr < 12)]
        g = d.groupby("date"); O.append(pd.DataFrame(dict(homes=g.size(), residents=g.census.sum(), tot=g.tot.sum(), rn=g.rnall.sum(), rnfloor=g.rn.sum(), lpn=g.lpn.sum(), cna=g.cna.sum(), agency=g.agency.sum(), norn=g.rnall.apply(lambda s: (s <= 0).sum()), below3=g.pr.apply(lambda s: (s < 3).sum()), below2=g.pr.apply(lambda s: (s < 2).sum()))))
        print(f.stem, len(d), flush=True)
    o = pd.concat(O).sort_index(); o.to_parquet(ROOT / "days.parquet"); print(len(o), o.index.min(), o.index.max())


def quarters():
    """one row per home and quarter: how it is staffed, how steadily, and how full it is"""
    O, X = [], []
    for f in sorted((ROOT / "day").glob("*.parquet")):
        d = pd.read_parquet(f); d = d[d.census >= 5]; d["tot"] = d[NUR].sum(axis=1); d["pr"] = d.tot / d.census; d = d[(d.pr > 0.5) & (d.pr < 12)]; c = d.census
        d["rnall"] = d.rndon + d.rnadmin + d.rn; wd = d.date.dt.weekday; d["we"] = wd >= 5; d["cna_"] = (d.cna + d.natrn + d.medaide) / c; d["rn_"] = d.rn / c; d["lpn_"] = d.lpn / c; d["adm"] = (d.rndon + d.rnadmin + d.lpnadmin) / c; d["norn"] = d.rnall <= 0; d["b3"] = d.pr < 3; d["norn8"] = d.rnall < 8
        g = d.groupby("home"); a = g.agg(state=("state", "first"), n=("pr", "size"), census=("census", "mean"), census_sd=("census", "std"), pr=("pr", "mean"), med=("pr", "median"), sd=("pr", "std"), rn=("rn_", "mean"), lpn=("lpn_", "mean"), cna=("cna_", "mean"), adm=("adm", "mean"), norn=("norn", "mean"), norn8=("norn8", "mean"), b3=("b3", "mean"), agency=("agency", "sum"), hours=("tot", "sum"), trn=("natrn", "sum"), aide=("medaide", "sum"))
        a["agency"] /= a.hours; a["trn"] /= a.hours; a["aide"] /= a.hours; a["low"] = g.pr.quantile(.05) / a.med; w = d[d.we].groupby("home")[["pr", "rn_", "cna_"]].mean(); k = d[~d.we].groupby("home")[["pr", "rn_", "cna_"]].mean(); a["we"] = w.pr / k.pr; a["we_rn"] = w.rn_ / k.rn_.clip(lower=.02); a["we_cna"] = w.cna_ / k.cna_
        e = d.sort_values("date").groupby("home").census; a["fill"] = e.last() / e.first() - 1; a["q"] = f.stem; O.append(a.reset_index()); y = int(f.stem[:4])
        if f.stem.endswith("Q4"):      # Christmas and the placebo days: hours per resident over the same weekday's usual
            hol = {nth(y, 11, 3, 3) + pd.Timedelta(days=j) for j in range(-4, 5)}; z = d[["home", "date", "pr"]]; z["wd"] = z.date.dt.weekday; ref = z[(z.date >= f"{y}-11-01") & (z.date <= f"{y}-12-20") & ~z.date.isin(hol)]; x = pd.Timestamp(y, 12, 25); tk = nth(y, 11, 3, 3)
            out = {"xmas": z[z.date == x].set_index("home").pr / ref[ref.wd == x.weekday()].groupby("home").pr.mean(), "thanks": z[z.date == tk].set_index("home").pr / ref[ref.wd == 3].groupby("home").pr.mean()}
            for j, t in enumerate(sorted(ref.date.unique())): t = pd.Timestamp(t); r = ref[(ref.wd == t.weekday()) & (ref.date != t)]; out[f"p_{t:%m%d}"] = z[z.date == t].set_index("home").pr / r.groupby("home").pr.mean()
            X.append(pd.DataFrame(out).assign(y=y).reset_index(names="home"))
        print(f.stem, len(a), flush=True)
    pd.concat(O, ignore_index=True).assign(state=lambda d: d.state.astype(str)).to_parquet(ROOT / "quarters.parquet"); pd.concat(X, ignore_index=True).to_parquet(ROOT / "xmas.parquet")


CITE = {"home": ["CMS Certification Number (CCN)", "Federal Provider Number"], "date": ["Survey Date"], "stype": ["Survey Type"], "tag": ["Deficiency Tag Number"], "cat": ["Deficiency Category"], "sev": ["Scope Severity Code"], "std": ["Standard Deficiency"], "comp": ["Complaint Deficiency"]}


def cites():
    """every health citation from every copy of the file, once"""
    P = []
    for f in sorted((ROOT / "old").glob("NH_HealthCitations_*.csv")) + [DATA / "failures/raw/nh_citations.csv"]:
        h = pd.read_csv(f, nrows=0, encoding="latin-1").columns; m = {next(c for c in v if c in h): k for k, v in CITE.items()}; c = pd.read_csv(f, dtype=str, usecols=list(m), encoding="latin-1").rename(columns=m); c = c[c.stype.fillna("Health").str.strip() == "Health"]
        c["home"] = c.home.str.strip().str.zfill(6); c["date"] = pd.to_datetime(c.date, errors="coerce"); c["tag"] = c.tag.str.strip().str.zfill(4); c["sev"] = c.sev.fillna("").str.strip().str.upper(); print(f.name, len(c), c.date.min().date(), c.date.max().date(), flush=True); P.append(c.drop(columns="stype").assign(src=f.stem))
    c = pd.concat(P, ignore_index=True).dropna(subset=["date"]); c = c.drop_duplicates(["home", "date", "tag", "comp"], keep="last"); c.to_parquet(ROOT / "cites.parquet"); c["harm"] = c.sev.isin(list("GHIJKL")); print(len(c)); print(c.groupby(c.date.dt.year).agg(n=("tag", "size"), harm=("harm", "sum"), comp=("comp", lambda s: (s == "Y").sum())))


PTS = dict(D=4, E=8, F=16, G=20, H=35, I=45, J=50, K=100, L=150)      # the government's own points per citation
TRAIN = {"2023-08-01": ["2021-03-15", "2021-08-01", "2022-02-01", "2022-05-01"], "2025-08-01": ["2021-08-01", "2022-02-01", "2022-08-01", "2023-02-01", "2023-08-01", "2024-02-01", "2024-05-01"]}
PAY = ["census", "census_sd", "pr", "med", "sd", "rn", "lpn", "cna", "adm", "norn", "norn8", "b3", "agency", "trn", "aide", "low", "we", "we_rn", "we_cna", "fill"]


def info(T):
    """the government's provider file as it was on date T (the newest copy not later than T)"""
    M = {pd.Timestamp("1 " + f.stem.split("_")[2][:3] + " " + f.stem.split("_")[2][3:7]): f for f in (ROOT / "old").glob("NH_ProviderInfo_*.csv")}; t = max([k for k in M if k <= T], default=min(M)); d = pd.read_csv(M[t], dtype=str, encoding="latin-1"); d = d.rename(columns={"Federal Provider Number": "CMS Certification Number (CCN)"})
    n = lambda *k: next((pd.to_numeric(d[c], errors="coerce") for c in k if c in d), pd.Series(np.nan, index=d.index)); s = lambda *k: next((d[c] for c in k if c in d), pd.Series(np.nan, index=d.index)); own = s("Ownership Type").fillna("")
    sff = s("Special Focus Status").fillna("")
    return pd.DataFrame(dict(home=d["CMS Certification Number (CCN)"].str.strip().str.zfill(6), st=s("State", "Provider State"), county=s("County/Parish", "Provider County Name"), beds=n("Number of Certified Beds"), profit=own.str.startswith("For profit").astype(float), gov=own.str.startswith("Gov").astype(float), hosp=(s("Provider Resides in Hospital") == "Y").astype(float),
                             ccrc=(s("Continuing Care Retirement Community") == "Y").astype(float), changed=(s("Provider Changed Ownership in Last 12 Months") == "Y").astype(float), chain=s("Chain Name", "Affiliated Entity Name").fillna(""),
                             star=n("Overall Rating"), star_h=n("Health Inspection Rating"), star_q=n("QM Rating"), star_s=n("Staffing Rating"), score=n("Total Weighted Health Survey Score"), icon=(s("Abuse Icon") == "Y").astype(float), sff=sff.map(lambda v: 2.0 if v == "SFF" else 1.0 if "andid" in v else 0.0),
                             fines=n("Total Amount of Fines in Dollars"), npen=n("Total Number of Penalties"), turn=n("Total nursing staff turnover"), rnturn=n("Registered Nurse turnover"))).drop_duplicates("home").assign(asof=t)


def asof(T, Q, C, X):
    """everything known about each home on date T, and whether it was cited for harm in the 12 months after"""
    T = pd.Timestamp(T); qs = sorted(Q.q.unique()); end = {q: pd.Period(q, "Q").end_time.normalize() for q in qs}; ok = [q for q in qs if end[q] <= T - pd.Timedelta(days=120)]; L = ok[-1]; i = info(T).set_index("home"); q0 = Q[Q.q == L].set_index("home")
    H = q0.index.intersection(i.index); A = i.loc[H].copy(); last4 = Q[Q.q.isin(ok[-4:])].groupby("home")[PAY].mean(); prev = Q[Q.q.isin(ok[-8:-4])].groupby("home")[PAY].mean()
    for c in PAY: A["y_" + c] = last4[c].reindex(H); A["n_" + c] = q0[c].reindex(H); A["d_" + c] = A["y_" + c] - prev[c].reindex(H)
    A["fullness"] = A.y_census / A.beds; y = max(int(q[:4]) for q in ok if q.endswith("Q4")); x = X[X.y == y].set_index("home"); A["xmas"] = x.xmas.reindex(H); A["thanks"] = x.thanks.reindex(H)
    k = C[C.date <= T - pd.Timedelta(days=75)]; age = (T - k.date).dt.days
    for n, a, b in (("1", 0, 440), ("3", 440, 1170)):
        w = k[(age > a) & (age <= b)]; g = w.groupby("home")
        for c, v in dict(cites=g.size(), pts=g.pts.sum(), harm=g.harm.sum(), ij=g.ij.sum(), comp=g.comp.sum(), compharm=w[w.comp & w.harm].groupby("home").size(), abuse=w[w.tag.between("0600", "0610")].groupby("home").size(), care=w[w.tag.between("0684", "0700")].groupby("home").size(), visits=g.date.nunique()).items(): A[f"{c}{n}"] = v.reindex(H).fillna(0)
    sd = k[~k.comp].groupby("home").date.max(); A["since"] = (T - sd.reindex(H)).dt.days; w = k[(age <= 440)]; hs = w.groupby("home").harm.max(); st = A.st; b = hs.reindex(H).fillna(0).astype(float); A["st_rate"] = b.groupby(st).transform("mean")
    cc = A.chain.where(A.chain.ne(""), "solo" + pd.Series(H, index=H)); n_ = b.groupby(cc).transform("size"); A["ch_n"] = n_; A["ch_rate"] = (b.groupby(cc).transform("sum") - b + 3 * b.mean()) / (n_ - 1 + 3); co = A.st + A.county.fillna(""); m_ = b.groupby(co).transform("size"); A["co_rate"] = (b.groupby(co).transform("sum") - b + 5 * A.st_rate) / (m_ - 1 + 5)
    for c in ("y_pr", "y_rn", "y_cna", "y_we", "y_b3", "y_low", "pts1", "pts3", "y_census"): A["s_" + c] = A[c].groupby(st).rank(pct=True)
    f = C[(C.date >= T) & (C.date < T + pd.DateOffset(years=1))]; A["y"] = f[f.harm].groupby("home").size().reindex(H).fillna(0).gt(0).astype(int); A["yij"] = f[f.ij].groupby("home").size().reindex(H).fillna(0).gt(0).astype(int); A["ycomp"] = f[f.harm & f.comp].groupby("home").size().reindex(H).fillna(0).gt(0).astype(int); A["looked"] = f.groupby("home").size().reindex(H).fillna(0).gt(0).astype(int); A["T"] = T; return A.reset_index(names="home")


def table():
    Q = pd.read_parquet(ROOT / "quarters.parquet").replace([np.inf, -np.inf], np.nan); X = pd.read_parquet(ROOT / "xmas.parquet"); C = pd.read_parquet(ROOT / "cites.parquet"); C["comp"] = C.comp.eq("Y"); C["harm"] = C.sev.isin(list("GHIJKL")); C["ij"] = C.sev.isin(list("JKL")); C["pts"] = C.sev.map(PTS).fillna(0)
    O = [asof(t, Q, C, X) for t in sorted({t for k, v in TRAIN.items() for t in [k, *v]})]; d = pd.concat(O, ignore_index=True); d.to_parquet(ROOT / "table.parquet"); print(d.groupby("T").agg(n=("y", "size"), harm=("y", "mean"), ij=("yij", "mean"), comp=("ycomp", "mean"), looked=("looked", "mean"), stars=("star", lambda s: s.notna().mean()), asof=("asof", "first")).to_string())


OFF = ["star", "star_h", "star_q", "star_s", "score", "icon", "sff", "fines", "npen", "turn", "rnturn"]      # what the government publishes about a home
ANS = ["y", "yij", "ycomp", "looked"]; SKIP = ["home", "st", "county", "chain", "asof", "T"]


def cols(d):
    a = [c for c in d if c not in OFF + ANS + SKIP]; pay = [c for c in a if c[:2] in ("y_", "n_", "d_") or c in ("xmas", "thanks", "fullness") or c.startswith("s_y")]; assert not set(a) & set(ANS); return a, pay


def same_state(y, p, st, w=None):
    """of two homes in one state, one later cited for harm and one not: how often is the right one ranked riskier"""
    w = np.ones(len(y)) if w is None else w; o = np.lexsort((p, st)); y, p, st, w = y[o], p[o], st[o], w[o]; new = np.r_[True, st[1:] != st[:-1]]; tie = np.r_[True, (p[1:] != p[:-1]) | new[1:]]; g = np.cumsum(tie) - 1; s = np.cumsum(new) - 1
    n0 = np.bincount(g, w * (1 - y)); n1 = np.bincount(g, w * y); gs = s[tie]; c = np.cumsum(n0) - n0; base = c[np.r_[True, gs[1:] != gs[:-1]]][gs]; win = (n1 * (c - base + n0 / 2)).sum(); N0, N1 = np.bincount(gs, n0), np.bincount(gs, n1); return win / (N0 * N1).sum()


def gbm(tr, te, F, y="y", leaves=8, trees=400, rate=.03, seeds=5):
    from lightgbm import LGBMClassifier
    return np.mean([LGBMClassifier(n_estimators=trees, num_leaves=leaves, learning_rate=rate, min_child_samples=100, subsample=.7, subsample_freq=1, colsample_bytree=.3, reg_lambda=20, random_state=k, n_jobs=2, verbose=-1).fit(tr[F], tr[y]).predict_proba(te[F])[:, 1] for k in range(seeds)], axis=0)


def logit(tr, te, F, y="y"):
    from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline
    def z(d):
        a = d[F].copy(); m = a.isna(); med = tr[F].median()
        for c in F:
            if tr[c].skew() > 3 and tr[c].min() >= 0: a[c] = np.log1p(a[c]); med[c] = np.log1p(med[c])
        return pd.concat([a.fillna(med), m.add_suffix("_m").astype(float)], axis=1)
    return make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=2000)).fit(z(tr), tr[y]).predict_proba(z(te))[:, 1]


def split(T):
    d = pd.read_parquet(ROOT / "table.parquet"); d = d[~d.st.isin(["PR", "GU", "VI"])]; tr = d[d["T"].isin(pd.to_datetime(TRAIN[T]))].reset_index(drop=True); te = d[(d["T"] == T) & d.star.notna()].reset_index(drop=True); return tr, te


def dev():
    """choices, on 1 August 2023 only"""
    tr, te = split("2023-08-01"); A, pay = cols(tr); H = [c for c in A if c not in pay]; y, st = te.y.values, te.st.values; from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc; print(len(tr), len(te), y.mean(), len(A), "payroll", len(pay))
    def show(n, p): print(f"{n:34s} same-state {same_state(y, np.asarray(p, float), st):.4f}  auc {auc(y, p):.4f}  ap {ap(y, p):.4f}", flush=True)
    show("overall stars", -te.star); show("inspection stars", -te.star_h.fillna(3)); show("weighted score", te.score.fillna(te.score.median())); show("points last year", te.pts1); show("harm before", te.harm1 + te.harm3)
    show("official formula, logistic", logit(tr, te, OFF)); show("official formula, trees", gbm(tr, te, OFF))
    for lv, tn, r in ((4, 400, .03), (8, 400, .03), (8, 900, .02), (20, 400, .03)): show(f"ours {lv} leaves {tn} trees {r}", gbm(tr, te, A, leaves=lv, trees=tn, rate=r, seeds=3))
    L = logit(tr, te, A); G = gbm(tr, te, A); show("ours logistic", L); show("ours half and half", (L + G) / 2); show("ours without payroll", gbm(tr, te, H)); show("payroll only", gbm(tr, te, pay)); show("ours with official", gbm(tr, te, A + OFF))


def exam():
    """the one look: 1 August 2025, 12 months to 31 July 2026. Main forecast = half formula, half trees, no star rating inside; set on 1 August 2023"""
    from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
    tr, te = split("2025-08-01"); A, pay = cols(tr); H = [c for c in A if c not in pay]; y, st = te.y.values, te.st.values; half = lambda F, q="y", a=tr, b=te: (logit(a, b, F, q) + gbm(a, b, F, q)) / 2
    P = {"ours": half(A), "ours with the official numbers": half(A + OFF), "ours without payroll": half(H), "official: overall stars": -te.star.values, "official: inspection stars": -te.star_h.fillna(3).values, "official: weighted score": te.score.fillna(te.score.median()).values, "official: formula of all": half(OFF), "official: harm in three years": (te.harm1 + te.harm3).values, "official: abuse icon or focus list": te[["icon", "sff"]].fillna(0).max(axis=1).values}
    P = {k: np.asarray(v, float) for k, v in P.items()}; te.assign(**{f"p{i}": v for i, v in enumerate(P.values())}).to_parquet(ROOT / "exam.parquet"); print("learned from", len(tr), "home-years; homes", len(te), "harm", int(y.sum()), round(y.mean(), 4), "immediate jeopardy", int(te.yij.sum()))
    R = {}
    for k, p in P.items():
        r = pd.Series(p + 1e-9 * np.random.default_rng(0).random(len(p))).groupby(st).rank(pct=True, ascending=False).values; top = r <= .1; R[k] = {"same_state": same_state(y, p, st), "auc": auc(y, p), "ap": ap(y, p), "riskiest_tenth_harmed": y[top].mean(), "share_found": y[top].sum() / y.sum(), "safest_tenth_harmed": y[r > .9].mean(), "ij_same_state": same_state(te.yij.values, p, st)}; print(f"{k:36s}", {a: round(float(b), 4) for a, b in R[k].items()}, flush=True)
    g = (te.st + te.county.astype(str)).values; u, inv = np.unique(g, return_inverse=True); rng = np.random.default_rng(1); D = {k: [] for k in P if k != "ours"}; D["share"] = []
    best = "official: formula of all"
    for _ in range(1000):
        w = np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u))[inv].astype(float); a = same_state(y, P["ours"], st, w); [D[k].append(a - same_state(y, P[k], st, w)) for k in P if k != "ours"]
    for k in P:
        if k != "ours": print(f"ours minus {k:36s}", round(R["ours"]["same_state"] - R[k]["same_state"], 4), "95%", np.percentile(D[k], [2.5, 97.5]).round(4)); R[k]["gain95"] = np.percentile(D[k], [2.5, 97.5]).tolist()
    b = pd.qcut(P["ours"], 10, labels=False); print("said against happened", [(round(P["ours"][b == i].mean(), 3), round(y[b == i].mean(), 3)) for i in range(10)])
    print("hollow? -----"); i = te.looked.values > 0 if te.looked.dtype != bool else te.looked.values; print("inspected homes only", {k: round(same_state(y[i], P[k][i], st[i]), 4) for k in ("ours", best, "official: weighted score", "official: overall stars")}); n = te.ycomp.values.astype(int); print("harm found through a complaint", {k: round(same_state(n, P[k], st), 4) for k in ("ours", best, "official: weighted score")})
    s = pd.Series(st).value_counts(); w = {k: [same_state(y[st == q], P[k][st == q], st[st == q]) for q in s.index if 10 <= y[st == q].sum() < (st == q).sum() - 9] for k in ("ours", best)}; print("states where ours is ahead", int((np.array(w["ours"]) > np.array(w[best])).sum()), "of", len(w["ours"]))
    z = te.copy(); sw = pd.concat([d.sample(frac=1, random_state=5).set_axis(d.index) for _, d in z.groupby("st")]).sort_index(); z[pay] = sw[pay]; print("payroll swapped between homes of the same state", round(same_state(y, half(A, "y", tr, z), st), 4))
    json.dump(R, open("research/nursing/exam.json", "w"), indent=1, default=float)


def christmas():
    """Part B: does losing more staff on Christmas say anything about harm, beyond how the home is usually staffed? Against 20 ordinary days."""
    import statsmodels.api as sm
    Q = pd.read_parquet(ROOT / "quarters.parquet").replace([np.inf, -np.inf], np.nan); X = pd.read_parquet(ROOT / "xmas.parquet"); C = pd.read_parquet(ROOT / "cites.parquet"); C = C[C.sev.isin(list("GHIJKL"))]; O = []
    for y in (2021, 2022, 2023, 2024):
        q = Q[Q.q == f"{y}Q4"].merge(X[X.y == y].drop(columns="y"), on="home"); a = pd.Timestamp(y + 1, 6, 1); h = set(C[(C.date >= a) & (C.date < a + pd.DateOffset(years=1))].home); q["y"] = q.home.isin(h).astype(float); q["yr"] = y; wd = pd.Timestamp(y, 12, 25).weekday(); q.attrs = {}
        same = [c for c in q if c.startswith("p_") and pd.Timestamp(f"{y}-{c[2:4]}-{c[4:]}").weekday() == wd and q[c].notna().mean() > .5]; r = np.random.default_rng(y)
        for k in range(20): q[f"plac{k}"] = q[same[r.integers(len(same))]]
        O.append(q[["home", "state", "yr", "y", "xmas", "thanks", "pr", "rn", "we", "b3", "census", "agency", "low", "sd"] + [f"plac{k}" for k in range(20)]])
    d = pd.concat(O, ignore_index=True); d = d[~d.state.isin(["PR", "GU", "VI"])]; print(d.groupby("yr").agg(n=("y", "size"), harm=("y", "mean"), xmas=("xmas", "median")))
    D = pd.get_dummies(d.state + "_" + d.yr.astype(str), dtype=float).iloc[:, 1:]; B = pd.DataFrame(dict(pr=d.pr, pr2=d.pr ** 2, rn=d.rn, we=d.we.clip(.4, 1.3), b3=d.b3, lc=np.log(d.census), agency=d.agency.clip(0, 1), low=d.low, sd=d.sd)); B = (B - B.mean()) / B.std(); R = {}
    for c in ["xmas", "thanks"] + [f"plac{k}" for k in range(20)]:
        for tag, m in (("all", d[c].notna()),) + ((("weekday Christmas", d[c].notna() & d.yr.isin([2023, 2024])),) if c in ("xmas", "thanks") else ()):
            m = m & B.notna().all(axis=1); Z = pd.concat([sm.add_constant(B[m]), ((1 - d[c][m].clip(.4, 1.4)) * 10).rename("drop10"), D[m].loc[:, D[m].sum() > 20]], axis=1); f = sm.GLM(d.y[m], Z, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds=dict(groups=pd.factorize(d.home[m])[0])); b, e = f.params["drop10"], f.bse["drop10"]; R[f"{c}|{tag}"] = dict(n=int(m.sum()), odds_per_10_points=round(float(np.exp(b)), 4), low=round(float(np.exp(b - 1.96 * e)), 4), high=round(float(np.exp(b + 1.96 * e)), 4), z=round(float(b / e), 2)); print(c, tag, R[f"{c}|{tag}"], flush=True)
    d["fifth"] = d.groupby("yr").xmas.transform(lambda s: pd.qcut(s, 5, labels=False)); R["harm by fifth of the Christmas ratio, deepest drop first"] = d.groupby("fifth").agg(n=("y", "size"), ratio=("xmas", "median"), harm=("y", "mean"), usual=("pr", "mean")).round(4).reset_index().to_dict("records"); print(pd.DataFrame(R["harm by fifth of the Christmas ratio, deepest drop first"]))
    z = [R[f"plac{k}|all"]["z"] for k in range(20)]; R["placebo_days_below_christmas"] = int(sum(v < R["xmas|all"]["z"] for v in z)); print("placebo days weaker than Christmas", R["placebo_days_below_christmas"], "of 20"); json.dump(R, open(RES / "christmas.json", "w"), indent=1)


def live():
    """Part D: the chance for every home to be cited for harm in 2027, sealed before the year starts. Same model as the exam, learned from the exam's dates and the exam date itself. No home is named in public."""
    import datetime as dt, hashlib
    T = "2027-01-01"; out = Path("ledger/world2027/nursing_2027.json"); assert not out.exists(), "sealed once, never rewritten"
    Q = pd.read_parquet(ROOT / "quarters.parquet").replace([np.inf, -np.inf], np.nan); X = pd.read_parquet(ROOT / "xmas.parquet"); C = pd.read_parquet(ROOT / "cites.parquet"); C["comp"] = C.comp.eq("Y"); C["harm"] = C.sev.isin(list("GHIJKL")); C["ij"] = C.sev.isin(list("JKL")); C["pts"] = C.sev.map(PTS).fillna(0); print("citations until", C.date.max().date(), "payroll until", Q.q.max())
    te = asof(T, Q, C, X); te = te[~te.st.isin(["PR", "GU", "VI"]) & te.star.notna()].reset_index(drop=True); d = pd.read_parquet(ROOT / "table.parquet"); d = d[~d.st.isin(["PR", "GU", "VI"])]; tr = d[d["T"].isin(pd.to_datetime([*TRAIN["2025-08-01"], "2025-08-01"]))].reset_index(drop=True); A, pay = cols(tr); half = lambda F: (logit(tr, te, F) + gbm(tr, te, F)) / 2
    p, off = half(A), half(OFF); r = pd.Series(p).groupby(te.st).rank(pct=True, ascending=False).values; print("homes", len(te), "official file of", te["asof"].max().date(), "expected share", p.mean().round(4), "riskiest tenth", p[r <= .1].mean().round(3), "safest", p[r > .9].mean().round(3))
    J = {"made": dt.datetime.now().strftime("%Y-%m-%d %H:%M ET"), "question": "cited for actual harm or immediate jeopardy (level G or worse) in a health inspection dated January 1 to December 31, 2027", "answer_due": "about March 2028, from the public citation file", "official_file": str(te["asof"].max().date()), "expected_share": round(float(p.mean()), 4), "columns": ["home (federal number)", "state", "ours", "formula of all official numbers", "overall stars"], "rows": [[h, s, round(float(a), 4), round(float(b), 4), int(k)] for h, s, a, b, k in zip(te.home, te.st, p, off, te.star)]}
    out.write_text(json.dumps(J, separators=(",", ":")), encoding="utf8", newline="\n"); h = hashlib.sha256(out.read_bytes()).hexdigest(); open("ledger/world2027/seals.txt", "a", newline="\n").write(f"{J['made']} {out.name} {h}\n"); print(out.name, h)


if __name__ == "__main__": globals()[sys.argv[1]]()
