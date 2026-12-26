"""F330: you complain about a bank, card or loan. Does money come back? (plan research/moneyback/PLAN.md; Claude, 2026-12-26). python -m augur.moneyback load | peek | practice | exam"""
from __future__ import annotations
import json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "cfpb"; R = Path("research/moneyback")


def load():
    L = []; C = {"Date received": "d", "Product": "product", "Sub-product": "sub", "Issue": "issue", "Sub-issue": "subissue", "Company public response": "public", "Company": "company", "State": "state", "Tags": "tags", 
                 "Submitted via": "via", "Date sent to company": "sent", "Company response to consumer": "resp", "Timely response?": "timely", "Complaint ID": "id"}
    with zipfile.ZipFile(D / "complaints.csv.zip") as z, z.open(z.namelist()[0]) as h:
        head = None
        for x in pd.read_csv(h, dtype=str, chunksize=500_000):
            if head is None: head = list(x.columns); print(head, flush=True)
            
            x = x.rename(columns=C)[[*C.values()]]; L.append(x[~x["product"].str.contains("Credit reporting|Debt collection", na=False)].copy()); print(len(x), len(L[-1]), x.d.min(), x.d.max(), flush=True)
    pd.concat(L, ignore_index=True).to_parquet(D / "c.parquet")


DROP = {"Debt or credit management", "Other financial service"}
JOIN = {"Bank account or service": "Bank account", "Checking or savings account": "Bank account", "Credit card or prepaid card": "Card", "Credit card": "Card", "Prepaid card": "Prepaid card", "Mortgage": "Mortgage", "Student loan": "Student loan", "Vehicle loan or lease": "Car loan", "Consumer Loan": "Car loan",
        "Money transfers": "Money transfer, wallet, crypto", "Virtual currency": "Money transfer, wallet, crypto", "Money transfer, virtual currency, or money service": "Money transfer, wallet, crypto", "Payday loan": "Personal or payday loan", "Payday loan, title loan, or personal loan": "Personal or payday loan", "Payday loan, title loan, personal loan, or advance loan": "Personal or payday loan"}
CUTS = dict(practice=("2025-01-01", "2025-12-31"), exam=("2026-01-01", "2026-08-31")); CAT = ["prod", "sub", "issue", "subissue", "company", "state", "via", "tags"]


def frame(end):
    c = pd.read_parquet(D / "c.parquet"); c = c[~c["product"].isin(DROP) & c.resp.notna() & (c.resp != "In progress")].copy(); c["d"] = pd.to_datetime(c.d); c = c[(c.d >= "2017-05-01") & (c.d <= end)]; c["prod"] = c["product"].map(JOIN)
    c.loc[(c["prod"] == "Card") & c["sub"].fillna("").str.contains("prepaid|gift|payroll|benefit", case=False), "prod"] = "Prepaid card"; c = c[~c.issue.fillna("").str.contains("your report|credit report|credit monitoring|investigation into an existing", case=False)].copy(); c["y"] = (c.resp == "Closed with monetary relief").astype(float)
    for k in CAT: c[k] = c[k].fillna("none").astype("category")
    return c.sort_values(["d", "id"]).reset_index(drop=True)


def past(c, keys, days=365, lag=60):
    """Complaints and paid ones of the same group in the `days` ending `lag` days before."""
    m = c.d.dt.to_period("M").astype("int64") if False else ((c.d - pd.Timestamp("2017-01-01")).dt.days // 30); g = c.assign(m=m).groupby(keys + ["m"], observed=True).y.agg(["size", "sum"]).reset_index(); k = g[keys].astype(str).agg("|".join, axis=1); W = g.assign(k=k).pivot_table(index="k", columns="m", values=["size", "sum"], fill_value=0)
    M = range(int(m.min()), int(m.max()) + 1); n = W["size"].reindex(columns=M, fill_value=0).T.rolling(days // 30, min_periods=1).sum().shift(lag // 30 + 1).fillna(0); s = W["sum"].reindex(columns=M, fill_value=0).T.rolling(days // 30, min_periods=1).sum().shift(lag // 30 + 1).fillna(0)
    kk = c[keys].astype(str).agg("|".join, axis=1); r = m.values - min(M); q = n.columns.get_indexer(kk); return n.values[r, q], s.values[r, q]


def build(what):
    a, b = CUTS[what]; f = D / f"f_{what}.parquet"
    if f.exists(): return pd.read_parquet(f)
    c = frame(b); out = {}
    for n, k in dict(all=["prod"], co=["company"], cop=["company", "prod"], iss=["prod", "issue"], sis=["prod", "issue", "subissue"], pair=["company", "prod", "issue"], tri=["company", "prod", "issue", "subissue"]).items(): c["n_" + n], c["s_" + n] = past(c, k)
    c["n3"], c["s3"] = past(c, ["company", "prod"], 90, 30); c["p3"], c["q3"] = past(c, ["company", "prod", "issue"], 90, 30); c["flood"] = np.log((c.n3 * 4 + 5) / (c.n_cop + 5)); c["r3"] = (c.s3 + 20 * (c.s_cop + 1) / (c.n_cop + 14)) / (c.n3 + 20)
    r0 = (c.s_all + 5) / (c.n_all + 50); c["r_all"] = r0; c["r_iss"] = (c.s_iss + 50 * r0) / (c.n_iss + 50); c["r_sis"] = (c.s_sis + 50 * c.r_iss) / (c.n_sis + 50); c["r_co"] = (c.s_cop + 30 * r0) / (c.n_cop + 30)
    o = lambda p: p / (1 - p); prior = o(c.r_iss.clip(.001, .95)) * o(c.r_co.clip(.001, .95)) / o(r0.clip(.001, .95)); prior = prior / (1 + prior); c["t"] = (c.s_pair + 30 * prior) / (c.n_pair + 30); c = c[c.d >= "2018-07-01"].reset_index(drop=True); c.to_parquet(f); return c


def fit(what):
    import lightgbm as lgb
    a, b = CUTS[what]; c = build(what); c["mon"] = (c.d.dt.year - 2018) * 12 + c.d.dt.month; X = ["mon", "n_all", "n_co", "n_cop", "n_pair", "n_tri", "s_tri", "r_all", "r_iss", "r_sis", "r_co", "t", "flood", "r3", "n3", "p3", "q3", *CAT]; P = []
    for m0 in pd.date_range(a, b, freq="3MS"):
        te = (c.d >= m0) & (c.d < m0 + pd.DateOffset(months=3)) & (c.d <= b); tr = (c.d < m0 - pd.Timedelta(days=60)) & (c.d >= m0 - pd.DateOffset(months=30))
        m = lgb.LGBMClassifier(n_estimators=250, learning_rate=.06, num_leaves=63, min_child_samples=100, subsample=.8, subsample_freq=1, colsample_bytree=.7, cat_smooth=50, cat_l2=20, max_cat_threshold=64, verbose=-1, random_state=7, n_jobs=8); m.fit(c.loc[tr, X], c.y[tr]); P.append(pd.Series(m.predict_proba(c.loc[te, X])[:, 1], index=c.index[te]))
    p = pd.concat(P); z = c.loc[p.index].assign(g=p); return z


def ll(p, y): p = np.clip(p, 1e-4, 1 - 1e-4); return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def show(z):
    from sklearn.metrics import roc_auc_score as auc
    O = dict(n=len(z), paid=round(z.y.mean(), 4)); O["loss"] = {k: round(ll(z[k], z.y), 4) for k in ("r_all", "r_iss", "r_co", "t", "g")}; O["auc"] = {k: round(auc(z.y, z[k]), 3) for k in ("r_all", "r_iss", "r_co", "t", "g")}
    b = pd.cut(z.g, [0, .02, .05, .1, .2, .3, .5, 1]); O["bands"] = {str(k): [len(v), round(v.g.mean(), 3), round(v.y.mean(), 3)] for k, v in z.groupby(b, observed=True)}; return O


def alike(z, prod, comp, k=("issue", "subissue")):
    """Paid share per company as if all had the same mix of issues (cells where the company has 5 or more complaints; the rest by its own average)."""
    w = z[(z["prod"] == prod) & z.company.isin(comp)]; k = list(k); mix = w.groupby(k, observed=True).size(); O = {}
    for c, g in w.groupby("company", observed=True): q = g.groupby(k, observed=True).y.agg(["mean", "size"]); q = q[q["size"] >= 5]["mean"]; m = mix.reindex(q.index); O[c] = [len(g), round(float(g.y.mean()), 3), round(float((q * m).sum() / m.sum()), 3), round(float(m.sum() / mix.sum()), 2)]
    return dict(sorted(O.items(), key=lambda v: -v[1][2]))


def practice():
    z = fit("practice"); z.to_parquet(D / "z_practice.parquet"); O = show(z); (R / "practice.json").write_text(json.dumps(O, indent=1)); print(json.dumps(O))


def inside(z, flag, keys=("company", "prod", "issue", "subissue")):
    """Paid share with and without `flag`, compared only inside the same company and problem."""
    g = z.assign(f=flag).groupby([*keys, "f"], observed=True).y.agg(["mean", "size"]).unstack("f").dropna(); a, b = g[("size", True)], g[("size", False)]; w = a * b / (a + b)
    return dict(n=int(a.sum()), with_=round(float((g[("mean", True)] * w).sum() / w.sum()), 4), without=round(float((g[("mean", False)] * w).sum() / w.sum()), 4), raw=[round(float(z.y[flag].mean()), 4), round(float(z.y[~flag].mean()), 4)])


def exam():
    f = D / "z_exam.parquet"; assert not f.exists(), "opened once already"
    z = fit("exam"); z.to_parquet(f); O = show(z); q = pd.read_parquet(D / "z_practice.parquet"); O["alike"] = {}; O["rank_repeat"] = {}
    for pr in ("Bank account", "Card"):
        n = z[z["prod"] == pr].company.value_counts(); comp = [c for c in n[n >= 600].index if not any(k in c.upper() for k in ("EXPERIAN", "EQUIFAX", "TRANSUNION"))]; A, B = alike(q, pr, comp), alike(z, pr, comp); O["alike"][pr] = {c: dict(y2025=A.get(c), y2026=B[c]) for c in B}
        k = [c for c in B if c in A]; O["rank_repeat"][pr] = [len(k), round(float(pd.Series([A[c][2] for c in k]).corr(pd.Series([B[c][2] for c in k]), method="spearman")), 3)]
    O["issues"] = {f"{a} | {b}": [int(v["size"]), round(v["mean"], 3)] for (a, b), v in z.groupby(["prod", "issue"], observed=True).y.agg(["size", "mean"]).query("size>=300").iterrows()}
    v, t = z.via.astype(str), z.tags.astype(str); w = z[v.isin(["Web", "Phone"])]; O["phone"] = inside(w, w.via.astype(str) == "Phone"); O["older"] = inside(z, t.str.contains("Older"))
    r = z.n3 * 4 / (z.n_cop + 1); O["flood"] = {str(k): [len(x), round(float(x.y.mean()), 4), round(float(x.t.mean()), 4), round(float(x.g.mean()), 4)] for k, x in z.groupby(pd.cut(r, [-1, .5, .8, 1.25, 2, 1e9]), observed=True)}
    O["months"] = {str(k): [int(x["size"]), round(x["mean"], 4)] for k, x in z.groupby(z.d.dt.to_period("M")).y.agg(["size", "mean"]).iterrows()}
    (R / "exam.json").write_bytes(json.dumps(O, indent=1).encode()); print(json.dumps(O))


if __name__ == "__main__": globals()[sys.argv[1]]()
