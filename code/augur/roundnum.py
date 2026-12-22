"""Does the way a hospital writes numbers down foretell deaths there? Brazil, every birth and death, open files (Claude, 2026-12-22; plan: plans/patterns.md, H14)

python -m augur.roundnum births 2014 ... | deaths 2015 ... | link 2016 ...      Only hospital totals are used; neither file holds names. Population research, not a verdict on any hospital."""
from __future__ import annotations
import json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from .birthscan import OUT

D = DATA / "births_br"
B = dict(CODESTAB="hosp", LOCNASC="place", CODMUNNASC="town", CODMUNRES="home", IDADEMAE="mage", ESTCIVMAE="marital", ESCMAE="school", QTDFILVIVO="kids", QTDFILMORT="lost", GRAVIDEZ="plur", PARTO="route", CONSULTAS="visits", DTNASC="date", HORANASC="tt", SEXO="sex", APGAR1="ap1", APGAR5="ap5", RACACORMAE="race", PESO="bw", IDANOMAL="anom", SEMAGESTAC="weeks", TPAPRESENT="lie", STTRABPART="indl", STCESPARTO="before", TPNASCASSI="attend", TPROBSON="robson", DTULTMENST="lmp", CONSPRENAT="nvis", IDADEPAI="dage", DIFDATA="delay", TPFUNCRESP="filler", MESPRENAT="start")
M = dict(TIPOBITO="kind", DTOBITO="dday", IDADE="age", DTNASC="date", SEXO="sex", CODMUNRES="home", LOCOCOR="where", CODESTAB="dhosp", CODMUNOCOR="dtown", IDADEMAE="mage", PESO="bw", SEMAGESTAC="weeks", GRAVIDEZ="plur", CAUSABAS="cause")
num = lambda s: pd.to_numeric(s, errors="coerce").fillna(-1).astype(np.int32)
sexes = lambda s: s.map({"M": 1, "F": 2, "1": 1, "2": 2}).fillna(0).astype(np.int32)


def table(name, cols, keep=None):
    z = zipfile.ZipFile(D / name); f = max(z.infolist(), key=lambda i: i.file_size); head = z.open(f).readline().decode("latin-1"); sep = ";" if head.count(";") > head.count(",") else ","
    names = [c.strip().strip('"').replace("ï»¿", "").strip('"').upper() for c in head.split(sep)]; use = [i for i, c in enumerate(names) if c in cols]; miss = set(cols) - set(names)
    if miss: print(name, "without", miss, flush=True)
    for T in pd.read_csv(z.open(f), sep=sep, encoding="latin-1", dtype=str, header=None, skiprows=1, usecols=use, chunksize=400000):
        T.columns = [names[i] for i in use]
        yield T if keep is None else T[keep(T)]


def births(*years):
    for y in map(int, years):
        L = []
        for T in table(f"SINASC_{y}.zip", B): L.append(pd.DataFrame({b: sexes(T[a]) if b == "sex" else num(T[a].str[:6]) if b in ("town", "home") else num(T[a]) for a, b in B.items() if a in T}))
        T = pd.concat(L, ignore_index=True); T.to_parquet(D / f"rb{y}.parquet", compression="zstd"); H = T[(T.place == 1) & (T.hosp > 0)]; print(y, "births", len(T), "in hospital", len(H), "hospitals", H.hosp.nunique(), "weight ok", round(float(T.bw.between(200, 7000).mean()), 4), "home ok", round(float((T.home > 0).mean()), 4), flush=True)


def deaths(*years):
    """Deaths in the first 28 days. Age is coded: 0 minutes, 1 hours, 2 days, each with two digits; the files of 2022 and 2023 leave out leading zeros, so 15 is 015, fifteen minutes."""
    for y in map(int, years):
        L = []
        for T in table(f"SIM_{y}.zip", M, lambda T: T.IDADE.str.len().between(1, 3) & T.IDADE.str.zfill(3).str[0].isin(["0", "1", "2"])): L.append(pd.DataFrame({b: sexes(T[a]) if b == "sex" else T[a].str.zfill(3) if b == "age" else T[a].fillna("") if b == "cause" else num(T[a].str[:6]) if b in ("dtown", "home") else num(T[a]) for a, b in M.items()}))
        T = pd.concat(L, ignore_index=True); u, v = T.age.str[0].astype(int), pd.to_numeric(T.age.str[1:], errors="coerce"); T["days"] = np.where(u == 2, v, 0); T = T[(T.kind != 1) & ((u < 2) | (T.days < 28)) & (T.age != "000")].drop(columns="age").reset_index(drop=True); T.to_parquet(D / f"rd{y}.parquet"); print(y, "deaths before 28 days", len(T), "in 7 days", int((T.days < 7).sum()), "birth date", round(float((T.date > 0).mean()), 3), "weight", round(float(T.bw.between(200, 7000).mean()), 3), "mother age", round(float((T.mage > 0).mean()), 3), flush=True)


STEPS = [["date", "sex", "bw", "mage", "home"], ["date", "sex", "bw", "home"], ["date", "sex", "bw", "mage"], ["date", "bw", "mage", "home"], ["date", "sex", "bw", "hosp"], ["date", "sex", "mage", "home", "hosp"], ["date", "sex", "mage", "home"], ["date", "sex", "home", "hosp"]]


def link(*years):
    """Join each death to one birth of the same or the year before, tightest key first; a key counts only when it fits exactly one birth."""
    for y in map(int, years):
        X = pd.read_parquet(D / f"rd{y}.parquet"); X["hosp"] = X.dhosp; X["yb"] = X.date % 10000; P = pd.concat([pd.read_parquet(D / f"rb{q}.parquet", columns=["date", "sex", "bw", "mage", "home", "hosp"]).assign(yb=q, row=lambda t: np.arange(len(t))) for q in (y - 1, y) if (D / f"rb{q}.parquet").exists()], ignore_index=True); X["by"], X["row"], X["step"] = 0, -1, -1
        for i, k in enumerate(STEPS):
            t = X[(X.row < 0) & (X[k] > 0).all(axis=1)]; Q = P[(P[k] > 0).all(axis=1)]; Q = Q[~Q.duplicated(k, keep=False)]; j = t.reset_index()[["index", *k]].merge(Q[[*k, "yb", "row"]], on=k, how="inner"); j = j.drop_duplicates("index").drop_duplicates(["yb", "row"]); X.loc[j["index"], "by"], X.loc[j["index"], "row"], X.loc[j["index"], "step"] = j.yb.values, j.row.values, i
        ok = X.row >= 0; d = X[ok].duplicated(["by", "row"]); print(y, "deaths", len(X), "joined", round(float(ok.mean()), 4), "in 7 days", round(float(ok[X.days < 7].mean()), 4), "by step", X.step.value_counts().sort_index().to_dict(), "twice", int(d.sum()), flush=True); X[ok][~d][["by", "row", "days", "cause", "dhosp", "where", "step"]].to_parquet(D / f"rl{y}.parquet")


def healthy(T): return T[(T.plur == 1) & T.weeks.between(37, 41) & T.bw.between(2500, 4999) & T.ap5.between(9, 10)]


def habits(y, min_n=100):
    """One row per hospital: how the forms of healthy babies were filled in during year y. No deaths involved."""
    T = pd.read_parquet(D / f"rb{y}.parquet"); T = T[(T.place == 1) & (T.hosp > 0)]; H = healthy(T); H = H.assign(r100=H.bw % 100 == 0, r50=H.bw % 50 == 0, hour0=H.tt % 100 == 0, min5=H.tt % 5 == 0, blank=sum(((H[c] < 0) | (H[c] == 9) & (c in ("lie", "school", "marital", "visits", "indl", "attend"))).astype(int) for c in ("dage", "nvis", "lie", "school", "race", "lmp", "indl", "attend", "marital", "start")) / 10, nodate=H.lmp < 0, w40=H.weeks.isin([38, 40]), late=H.delay.clip(0, 365))
    g = H.groupby("hosp"); R = g.agg(n=("r100", "size"), r100=("r100", "mean"), r50=("r50", "mean"), hour0=("hour0", "mean"), min5=("min5", "mean"), blank=("blank", "mean"), nodate=("nodate", "mean"), w40=("w40", "mean"), late=("late", "median")); a = (H.ap1 * 100 + H.ap5).groupby(H.hosp).agg(lambda v: v.value_counts(normalize=True).iloc[0]); R["same"] = a; return R[R.n >= min_n]


def should_live(T): return (T.plur == 1) & (T.weeks.between(37, 44)) & (T.bw >= 2500) & (T.anom != 1)


def year(y, dead=True):
    """Births in hospital in year y with what became of them: died within 7 or 28 days (0, 1), cause a malformation."""
    T = pd.read_parquet(D / f"rb{y}.parquet"); T["d7"], T["d28"], T["mal"], T["asph"] = 0, 0, 0, 0
    if dead:
        for q in (y, y + 1):
            f = D / f"rl{q}.parquet"
            if f.exists(): X = pd.read_parquet(f); X = X[X.by == y]; r = X.row.values; T.loc[r, "d28"] = 1; T.loc[r[X.days.values < 7], "d7"] = 1; T.loc[r[X.cause.str[0].values == "Q"], "mal"] = 1; T.loc[r[X.cause.str[:3].isin(["P20", "P21", "P24", "P03", "P02"]).values], "asph"] = 1
    return T[(T.place == 1) & (T.hosp > 0)]


MIX = ["mage", "school", "marital", "kids", "lost", "route", "visits", "sex", "race", "bw", "weeks", "lie", "plur", "nvis", "start"]


def mix(years, out, learn, lean=False):
    """Chance of death from the mix of mothers and babies alone (no hospital, no place), learned on other years. Scores: d7 of babies who should live, d28 of all."""
    import lightgbm as lgb
    P = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_data_in_leaf=2000, num_threads=2, verbose=-1, feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1, seed=1); L = pd.concat([year(y) for y in learn], ignore_index=True)
    X = lambda T: T[MIX].where(T[MIX] >= 0).assign(bw=T.bw.where(T.bw > 0) // 100 * 100 + 50, state=T.home // 10000).astype(np.float32); a = should_live(L); m1 = lgb.train(P, lgb.Dataset(X(L[a]), L.d7[a]), 150); m2 = lgb.train(P, lgb.Dataset(X(L.assign(bw=L.bw)), L.d28), 300); del L
    for y in years:
        T = year(y); a = should_live(T); T["e7"] = 0.0; T.loc[a, "e7"] = m1.predict(X(T[a]), num_threads=2); T["e28"] = m2.predict(X(T), num_threads=2); T["ok"] = a; T["o7"] = T.d7 * a; T["tiny"] = (T.bw.between(1, 1499)); T["csec"] = T.route == 2; T["low"] = T.school.between(1, 3); T["st"] = T.hosp.map(T.groupby("hosp").town.agg(lambda v: v.mode().iloc[0])) // 10000; T["oq"] = T.mal; T["o28n"] = T.d28 - T.mal; T["oa"] = T.asph * a
        G = T.groupby("hosp").agg(births=("ok", "size"), n=("ok", "sum"), o7=("o7", "sum"), e7=("e7", "sum"), o28=("d28", "sum"), e28=("e28", "sum"), oq=("oq", "sum"), oa=("oa", "sum"), tiny=("tiny", "mean"), csec=("csec", "mean"), low=("low", "mean"), st=("st", "first")); G.to_parquet(D / f"rh_{out}_{y}.parquet"); print(y, "hospitals", len(G), "should live", int(G.n.sum()), "died in 7 days", int(G.o7.sum()), "expected", round(float(G.e7.sum()), 1), "all under 28 days", int(G.o28.sum()), "expected", round(float(G.e28.sum()), 1), "malformations", int(G.oq.sum()), flush=True)


DEV, TEST = (2016, 2017, 2018, 2019), (2022, 2023, 2024)
R = ["ltiny", "low", "csec", "pasta", "past", "out", "nurse", "fewv", "young", "tb"]


def frame(out, years):
    """Hospital years: habits of the year before, deaths, what the mix predicts, and the rivals."""
    L, P = [], []
    for y in range(years[0] - 2, years[-1] + 1):
        f = D / f"rh_{out}_{y}.parquet"
        if not f.exists(): continue
        T = year(y); a = should_live(T); T = T.assign(k7=(T.d7 == 1) & (T.mal == 0) & a, out=T.home != T.town, nurse=T.attend.isin([2, 3]), fewv=T.visits.isin([1, 2]), young=T.mage.between(10, 19))
        g = T.groupby("hosp").agg(k7=("k7", "sum"), out=("out", "mean"), nurse=("nurse", "mean"), fewv=("fewv", "mean"), young=("young", "mean"), town=("town", "first")); g["tb"] = np.log(g.town.map(T.groupby("town").size())); g = g.join(pd.read_parquet(f)); g["ka"] = g.o28 - g.oq; g["y"] = y; g = g.reset_index(); P.append(g[["hosp", "y", "k7", "ka", "e7", "e28"]])
        if y in years: L.append(g.merge(pd.read_parquet(D / f"hab{y - 1}.parquet").rename(columns={"n": "nh"}).reset_index(), on="hosp"))
    F, P = pd.concat(L), pd.concat(P)
    for l in (1, 2): u = P.copy(); u["y"] += l; F = F.merge(u.rename(columns={c: f"{c}_{l}" for c in ("k7", "ka", "e7", "e28")}), on=["hosp", "y"], how="left")
    F = F.fillna({f"{c}_{l}": 0 for c in ("k7", "ka", "e7", "e28") for l in (1, 2)}); F = F[F.n >= 100].reset_index(drop=True); F["past"] = np.log((F.k7_1 + F.k7_2 + 3) / (F.e7_1 + F.e7_2 + 3)); F["pasta"] = np.log((F.ka_1 + F.ka_2 + 3) / (F.e28_1 + F.e28_2 + 3)); F["ltiny"] = np.log(F.tiny + 0.002); F["m"] = 10 * F.min5
    F["eq"] = F.births
    for o, e in (("k7", "e7"), ("ka", "e28"), ("oq", "eq")): F["E" + o] = F[e] * F.groupby("y")[o].transform("sum") / F.groupby("y")[e].transform("sum")
    return F


def pois(X, y, e, l2=0.5):
    b = np.zeros(X.shape[1]); q = np.full(len(b), l2)
    for _ in range(60):
        m = e * np.exp(np.clip(X @ b, -6, 6)); s = np.linalg.solve((X * m[:, None]).T @ X + np.diag(q), X.T @ (y - m) - q * b); b += s
        if abs(s).max() < 1e-8: break
    return b


def design(F, cols, ref=None, state=True):
    ref = F if ref is None else ref; X = [np.ones(len(F))] + [(np.digitize(F.births, [500, 1000, 2000, 3500]) == k).astype(float) for k in range(5)]
    if state: X += [(F.st == s).values.astype(float) for s in np.unique(ref.st)]
    X += [((F[c] - ref[c].mean()) / ref[c].std()).values for c in cols]
    return np.array(X + ([(F.y == y).values.astype(float) for y in np.unique(F.y)] if ref is F else []), float).T      # years last, so a frozen fit can be used without them


def eff(F, X, o, B=200, seed=1):
    """Ratio of deaths for each 10 points more of the last column, range by resampling hospitals."""
    rng = np.random.default_rng(seed); e = F["E" + o].values; y = F[o].values.astype(float); h, i = np.unique(F.hosp, return_inverse=True); f = lambda w: pois(X, w * y, w * e)[-1]; b = f(np.ones(len(F))); s = np.std([f(rng.multinomial(len(h), np.ones(len(h)) / len(h))[i]) for _ in range(B)]); return [round(float(np.exp(v)), 4) for v in (b, b - 1.96 * s, b + 1.96 * s)]


def same_hospital(F, o):
    """Conditional Poisson: only changes inside each hospital count. Range allows for clustering by hospital."""
    X = np.c_[F.m, np.array([(F.y == y) for y in sorted(F.y.unique())[1:]]).T.astype(float)].astype(float); h, i = np.unique(F.hosp, return_inverse=True); y, E = F[o].values.astype(float), F["E" + o].values; K = np.bincount(i, y); b = np.zeros(X.shape[1])
    for _ in range(60):
        mu = E * np.exp(X @ b); w = K[i] * mu / np.bincount(i, mu)[i]; mb = np.array([np.bincount(i, mu * X[:, j])[i] / np.bincount(i, mu)[i] for j in range(X.shape[1])]).T; H = ((X - mb) * w[:, None]).T @ (X - mb); s = np.linalg.solve(H, X.T @ (y - w)); b += s
        if abs(s).max() < 1e-9: break
    r = (X - mb) * (y - w)[:, None]; M = np.array([np.bincount(i, r[:, j]) for j in range(X.shape[1])]).T; Hi = np.linalg.inv(H); s = np.sqrt((Hi @ (M.T @ M) @ Hi)[0, 0]); return [round(float(np.exp(v)), 4) for v in (b[0], b[0] - 1.96 * s, b[0] + 1.96 * s)]


def tenths(F, o):
    """Tenths of births by habit inside each year: deaths against expected, and the ratio to the lowest tenth after all rivals."""
    q = F.sort_values("min5"); q = np.minimum(((q.groupby("y").births.cumsum() / q.groupby("y").births.transform("sum")).reindex(F.index) * 10).astype(int), 9); X = np.c_[design(F, R), np.array([(q == k) for k in range(1, 10)]).T.astype(float)]; b = np.r_[0, pois(X, F[o].values.astype(float), F["E" + o].values)[-9:]]; return [dict(tenth=k + 1, rounded=round(float(np.average(F.min5[q == k], weights=F.births[q == k])), 3), hospitals=int(F.hosp[q == k].nunique()), births=int(F.births[q == k].sum()), deaths=int(F[o][q == k].sum()), expected_mix=round(float(F["E" + o][q == k].sum()), 1), ratio_all_rivals=round(float(np.exp(b[k])), 3)) for k in range(10)]


def final(which):
    years = dict(dev=DEV, test=TEST, pandemic=(2020, 2021))[which]; F = frame("dev" if which == "dev" else "test", years); m = F.m.values; Z = dict(years=list(years), hospitals=int(F.hosp.nunique()), births=int(F.births.sum()), deaths=int(F.ka.sum()), deaths_should_live=int(F.k7.sum()), deaths_malformations=int(F.oq.sum()), spread_of_habit=round(float(F.min5.std()), 3)); X = np.c_[design(F, R), m]
    Z["T1 all newborn deaths but malformations, per 10 points"] = eff(F, X, "ka"); Z["T2 each year"] = {int(y): eff(F[F.y == y], X[(F.y == y).values], "ka", 60) for y in years}; W = F[F.groupby(["town", "y"]).hosp.transform("nunique") >= 2].reset_index(drop=True); tw = pd.get_dummies(W.town).values.astype(float); Z["T3 same town"] = [int(W.town.nunique()), int(W.hosp.nunique()), int(W.ka.sum()), *eff(W, np.c_[tw, design(W, ["ltiny", "low", "csec", "pasta"], state=False), W.m], "ka", 40)]
    Z["T4 malformation deaths"] = eff(F, X, "oq"); Z["T5 babies who should live"] = eff(F, X, "k7"); Z["same hospital over these years"] = same_hospital(F, "ka"); Z["tenths"] = tenths(F, "ka"); Z["tenths should live"] = tenths(F, "k7")
    for c in ("r100", "hour0", "blank", "same"): Z[f"beside it: {c}, one spread"] = eff(F, np.c_[design(F, R), (F[c] - F[c].mean()) / F[c].std()], "ka", 60)
    if which == "test":
        A = frame("dev", DEV); G = pd.concat([A, F], ignore_index=True); Z["T6 same hospital, 2016 to 2024"] = same_hospital(G, "ka"); n = design(F, R, A).shape[1]; b0 = pois(design(A, R), A.ka.values.astype(float), A.Eka.values)[:n]; b1 = pois(np.c_[design(A, R), A.m], A.ka.values.astype(float), A.Eka.values); b1 = np.r_[b1[:n], b1[-1]]; g0, g1 = F.Eka * np.exp(design(F, R, A) @ b0), F.Eka * np.exp(np.c_[design(F, R, A), F.m] @ b1); g0, g1 = g0 * F.groupby("y").ka.transform("sum") / g0.groupby(F.y).transform("sum"), g1 * F.groupby("y").ka.transform("sum") / g1.groupby(F.y).transform("sum"); d = 2 * (F.ka * np.log(g1 / g0) - (g1 - g0)); base = 2 * (np.where(F.ka > 0, F.ka * np.log(np.maximum(F.ka, 1) / g0), 0) - (F.ka - g0)); h, i = np.unique(F.hosp, return_inverse=True); s = np.bincount(i, d); bs = np.random.default_rng(1).multinomial(len(h), np.ones(len(h)) / len(h), size=2000) @ s; Z["T7 better forecast of next year's deaths, frozen on 2016 to 2019"] = [round(float(v), 1) for v in (d.sum(), *np.percentile(bs, [2.5, 97.5]))]; Z["T7 share of the unexplained"] = round(100 * float(d.sum() / base.sum()), 2)
        t1, t3, t4 = Z["T1 all newborn deaths but malformations, per 10 points"], Z["T3 same town"][3:], Z["T4 malformation deaths"]; Z["rules"] = dict(T1=t1[1] > 1, T2=all(v[0] > 1 for v in Z["T2 each year"].values()), T3=t3[1] > 1, T4=t4[1] <= 1, T7=Z["T7 better forecast of next year's deaths, frozen on 2016 to 2019"][1] > 0); Z["verdict"] = "confirmed" if all(Z["rules"].values()) else "main point only" if Z["rules"]["T1"] and Z["rules"]["T4"] else "not confirmed"
    [print(k, json.dumps(v) if not k.startswith("tenths") else "\n" + pd.DataFrame(v).to_string()) for k, v in Z.items()]; (OUT / f"roundnum_{which}.json").write_text(json.dumps(Z, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
