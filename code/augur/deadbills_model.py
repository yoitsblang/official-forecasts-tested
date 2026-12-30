"""F603, step 4: how likely is it that a dead bill's text is law a year later?
practice          each of 2015-2018, 2021 forecast from earlier years only; picks the mix of models
exam              2022-2025, opened once; needs research/deadbills/settings.json written by practice
"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from scipy.sparse import hstack, csr_matrix
D = DATA / "deadbills"; S = Path("research/deadbills/settings.json"); BAD = {2019, 2020}


def table(last, n=8, cap=0, thr=.5):
    f = pd.concat([pd.read_csv(p) for p in D.glob(f"table_*_n{n}_c{cap}.csv")]).drop_duplicates(["year", "bill"]); f = f[f.year.le(last) & ~f.year.isin(BAD)].copy()
    f["dead"] = ~f.law.astype(bool); f["long"] = f.runs.ge(30); f["inlaw"] = f.long & f[["same", "early"]].max(axis=1).ge(thr); f["back"] = f.next.ge(thr)
    return f


def feats(d):
    x = pd.DataFrame(index=d.index); x["ph"], x["ps"] = d.pass_h, d.pass_s; x["one"] = x[["ph", "ps"]].max(axis=1); x["both"] = x.ph * x.ps
    y = pd.concat([pd.to_numeric(d.yea_h, errors="coerce"), pd.to_numeric(d.yea_s, errors="coerce")], axis=1).max(axis=1); x["yea"] = y.fillna(0); x["voted"] = y.notna().astype(int)
    c = d.coms.fillna("").str.split(); x["ncom"] = c.str.len().clip(upper=4); x["house"] = d.bill.str.startswith("H").astype(int); x["low"] = d.bill.str[2:].astype(int).lt(500).astype(int) if False else 0
    x["lnew"], x["lsecs"], x["am"] = np.log(d.new + 1), np.log(d.secs), d.amend / d.secs.clip(lower=1); x["copies"] = d.copies.clip(upper=4); x["tried"] = d.tried.clip(upper=3); x["tlast"] = d.tried_last; x["twins"] = d.twins.clip(upper=3)
    x["part"], x["partold"] = d.same.clip(upper=.5), d.early.clip(upper=.5); x["oddnext"] = (d.year % 2 == 0).astype(int)
    return x.drop(columns="low").astype(float)


def rival(tr, te):
    k = lambda d: d[["pass_h", "pass_s"]].max(axis=1).astype(int) * 2 + d.tried.ge(1).astype(int); p0 = tr.back.mean(); g = tr.groupby(k(tr)).back.agg(["sum", "count"])
    return k(te).map((g["sum"] + 5 * p0) / (g["count"] + 5)).fillna(p0).to_numpy()


def models(tr, te):
    a, b = feats(tr), feats(te); s = StandardScaler().fit(a); ytr = tr.back.astype(int); com = lambda d: d.coms.fillna("").str.lower().str.replace("&", "") ; out = {}
    v = TfidfVectorizer(min_df=5, sublinear_tf=True, stop_words=["act", "concerning", "an", "the", "of", "and", "to", "for", "in", "a"], ngram_range=(1, 2)); c = TfidfVectorizer(token_pattern=r"\S+", use_idf=False, norm=None, min_df=5)
    t1, t2 = tr.title.fillna("").str.replace(r"^.*?(?=AN ACT)", "", regex=True), te.title.fillna("").str.replace(r"^.*?(?=AN ACT)", "", regex=True); V1, V2, C1, C2 = v.fit_transform(t1), v.transform(t2), c.fit_transform(com(tr)), c.transform(com(te))
    A, B = csr_matrix(s.transform(a)), csr_matrix(s.transform(b)); lr = lambda p, q, r: LogisticRegression(C=r, max_iter=3000).fit(p, ytr).predict_proba(q)[:, 1]
    out["facts"] = lr(A, B, .05); out["facts+committee"] = lr(hstack([A, C1 * .5]), hstack([B, C2 * .5]), .05); out["facts+committee+title"] = lr(hstack([A, C1 * .5, V1]), hstack([B, C2 * .5, V2]), .3)
    out["trees"] = np.mean([HistGradientBoostingClassifier(max_iter=80, learning_rate=.05, max_leaf_nodes=6, min_samples_leaf=40, l2_regularization=5, random_state=k, max_features=.5).fit(a, ytr).predict_proba(b)[:, 1] for k in range(5)], axis=0)
    out["mix"] = (out["facts+committee"] + out["facts+committee+title"] + out["trees"]) / 3; return out


ll = lambda y, p: float(-(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1))).mean())


def run(years, last, **kw):
    f = table(last, **kw); f = f[f.dead & f.long & ~f.inlaw]; R = []
    for y in years:
        tr, te = f[f.year < y], f[f.year == y].copy()
        for k, p in {"rival": rival(tr, te), **models(tr, te)}.items(): te["p_" + k] = p
        R.append(te)
    return pd.concat(R)


def show(R, names):
    for k in names:
        p = R["p_" + k]; z = [g.nlargest(50, "p_" + k).back.mean() for _, g in R.groupby("year")]
        print(f"{k:24s} log loss {ll(R.back, p):.4f}  by year", " ".join(f"{ll(g.back, g['p_' + k]):.4f}" for _, g in R.groupby("year")), f" top 50: {np.mean(z):.0%}", " ".join(f"{v:.0%}" for v in z), f" said {p.sum():.0f} came {R.back.sum()}")


def practice():
    f = table(2021); print(f.groupby("year").agg(bills=("bill", "size"), dead=("dead", "sum")).T.to_string()); d = f[f.dead & f.long]
    print(d.groupby("year").agg(n=("bill", "size"), inlaw=("inlaw", "mean"), sameyear=("same", lambda s: (s >= .5).mean())).round(3).T.to_string()); e = d[~d.inlaw]; one = e[["pass_h", "pass_s"]].max(axis=1).astype(bool)
    print(e.groupby("year").back.agg(["size", "mean"]).round(3).T.to_string()); print("passed one chamber", e[one].back.agg(["size", "mean"]).round(3).tolist(), "others", e[~one].back.agg(["size", "mean"]).round(3).tolist())
    R = run([2015, 2016, 2017, 2018, 2021], 2021); N = [c[2:] for c in R if c.startswith("p_")]; show(R, N); pick = min(N[1:], key=lambda k: ll(R.back, R["p_" + k])); S.write_text(json.dumps({"model": pick})); print("picked", pick)


def exam():
    k = json.loads(S.read_text())["model"]; R = run([2022, 2023, 2024, 2025], 2025); f = table(2025); d = f[f.dead & f.long & f.year.ge(2022)]; e = d[~d.inlaw]; one = e[["pass_h", "pass_s"]].max(axis=1).astype(bool)
    print("E look dead, law the same year or before:", len(d), f"{d.same.ge(.5).mean():.1%}", f"{d.inlaw.mean():.1%}"); print("A come back:", len(e), int(e.back.sum()), f"{e.back.mean():.1%}", e.groupby("year").back.mean().round(3).to_dict())
    print("B passed one chamber:", e[one].back.agg(["size", "sum", "mean"]).round(3).tolist(), "others:", e[~one].back.agg(["size", "sum", "mean"]).round(3).tolist()); show(R, ["rival", k])
    u = R.assign(d=[a - b for a, b in zip(-(R.back * np.log(R.p_rival) + (1 - R.back) * np.log(1 - R.p_rival)), -(R.back * np.log(R["p_" + k]) + (1 - R.back) * np.log(1 - R["p_" + k])))]).d.to_numpy(float)
    rng = np.random.default_rng(1); b = [rng.choice(u, len(u)).mean() for _ in range(4000)]; print("C gain over the table", round(u.mean(), 4), np.quantile(b, [.025, .975]).round(4)); R.to_csv(D / "exam.csv", index=False)


def seal():
    """the chance for 2027 of every bill that died in 2026; fitted on all earlier years with a known next year; never written twice"""
    import datetime as dt, hashlib
    out = D / "sealed_F603_2027.csv"
    if out.exists(): raise SystemExit("already sealed")
    if dt.date.today() > dt.date(2027, 1, 5): raise SystemExit("the session has begun")
    k = json.loads(S.read_text())["model"]; f = table(2026); f = f[f.dead & f.long & ~f.inlaw]; tr, te = f[f.year < 2026], f[f.year == 2026].copy(); te["chance"] = rival(tr, te).round(4); te["trees"] = models(tr, te)[k].round(4)      # the exam showed no gain of the trees, so the simple table is the call
    te["title"] = te.title.fillna("").str.replace(r"^.*?(?=AN ACT)", "", regex=True); te = te[["bill", "title", "coms", "pass_h", "pass_s", "tried", "tried_last", "runs", "chance", "trees"]].sort_values(["chance", "trees"], ascending=False); te.to_csv(out, index=False)
    h = hashlib.sha256(out.read_bytes()).hexdigest(); print(len(te), "bills, expected to come back:", round(te.chance.sum(), 1), "trees say", round(te.trees.sum(), 1), "sha256", h); print(te.head(25).to_string())


if __name__ == "__main__": {"practice": practice, "exam": exam, "seal": seal}[sys.argv[1]]()
