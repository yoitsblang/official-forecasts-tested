"""The same question in a second country: do Mexican hospitals that round the time of birth lose more newborns? (Claude, 2026-12-22; plan: plans/patterns.md, H15)

python -m augur.roundmx births 2020 ... | habits 2021 ... | deaths 2022 ... | link 2022 ... | final      Open files of the health ministry (SINAC, DEFUN). No names; only hospital totals are used. Population research, not a verdict on any hospital."""
from __future__ import annotations
import io, json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from .birthscan import OUT
from . import roundnum as rn

D = DATA / "births_mx"
C = ["EDAD", "ESTADOCONYUGAL", "ENTIDADRESIDENCIA", "MUNICIPIORESIDENCIA", "LOCALIDADRESIDENCIA", "HIJOSNACIDOSMUERTOS", "HIJOSNACIDOSVIVOS", "TOTALCONSULTAS", "TRIMESTREPRIMERCONSULTA", "ESCOLARIDAD", "EDADPADRE", "FECHANACIMIENTO", "HORANACIMIENTO", "SEXO", "EDADGESTACIONAL", "TALLA", "PESO", "APGAR", "SILVERMAN", "TOTALPRODUCTOS", "CODIGOCIEANOMALIA1", "LUGARNACIMIENTO", "CLUES", "RESOLUCIONEMBARAZO", "PERSONALATENDIO", "ENTIDADFEDERATIVAPARTO", "MUNICIPIOPARTO", "HABLALENGUAINDIGENA", "AFILIACION"]
num = lambda s, bad=(): pd.to_numeric(s, errors="coerce").where(lambda v: ~v.isin(bad)).fillna(-1).astype(np.int32)


def opened(y):
    z = zipfile.ZipFile(D / f"sinac_{y}.zip"); f = max(z.infolist(), key=lambda i: i.file_size)
    if f.filename.endswith(".zip"): z = zipfile.ZipFile(io.BytesIO(z.read(f))); f = max(z.infolist(), key=lambda i: i.file_size)
    return z.open(f)


def births(*years):
    for y in map(int, years):
        L = []
        for T in pd.read_csv(opened(y), usecols=C, dtype=str, encoding="latin-1", chunksize=300000):
            d = T.FECHANACIMIENTO.str.extract(r"(\d\d)/(\d\d)/(\d{4})").fillna(0).astype(int); t = T.HORANACIMIENTO.str.extract(r"(\d\d):(\d\d)").fillna(99).astype(int)
            L.append(pd.DataFrame(dict(clues=T.CLUES.fillna(""), date=(d[2] * 10000 + d[1] * 100 + d[0]).astype(np.int32), tt=np.where((t[0] < 24) & (t[1] < 60), t[0] * 100 + t[1], -1).astype(np.int32), sex=num(T.SEXO), bw=num(T.PESO, (9999,)), weeks=num(T.EDADGESTACIONAL, (99,)), ap5=num(T.APGAR, (99,)), silver=num(T.SILVERMAN, (99,)), length=num(T.TALLA, (99,)), mage=num(T.EDAD, (888, 999)), marital=num(T.ESTADOCONYUGAL), school=num(T.ESCOLARIDAD), kids=num(T.HIJOSNACIDOSVIVOS, (99,)), lost=num(T.HIJOSNACIDOSMUERTOS, (99,)), visits=num(T.TOTALCONSULTAS, (99,)), start=num(T.TRIMESTREPRIMERCONSULTA), dage=num(T.EDADPADRE, (888, 999)), plur=num(T.TOTALPRODUCTOS), anom=(~T.CODIGOCIEANOMALIA1.fillna("0000").isin(["0000", ""])).astype(np.int32), place=num(T.LUGARNACIMIENTO), route=num(T.RESOLUCIONEMBARAZO), attend=num(T.PERSONALATENDIO), indig=num(T.HABLALENGUAINDIGENA), cover=num(T.AFILIACION), home=num(T.ENTIDADRESIDENCIA) * 1000 + num(T.MUNICIPIORESIDENCIA), loc=num(T.LOCALIDADRESIDENCIA), town=num(T.ENTIDADFEDERATIVAPARTO) * 1000 + num(T.MUNICIPIOPARTO))))
        T = pd.concat(L, ignore_index=True); T.to_parquet(D / f"mb{y}.parquet", compression="zstd"); print(y, "births", len(T), "born that year", round(float((T.date // 10000 == y).mean()), 4), "hour ok", round(float((T.tt >= 0).mean()), 4), "weight ok", round(float(T.bw.between(200, 7000).mean()), 4), "hospital code", round(float((T.clues != "").mean()), 4), "hospitals", T.clues.nunique(), flush=True); print("   place", T.place.value_counts().head(8).to_dict(), "route", T.route.value_counts().head(5).to_dict(), "attended", T.attend.value_counts().head(6).to_dict(), "plural", T.plur.value_counts().head(4).to_dict(), "school", T.school.value_counts().head(12).to_dict(), "anomaly", round(float(T.anom.mean()), 4), "hour ends 0/5", round(float((T.tt[T.tt >= 0] % 5 == 0).mean()), 3), flush=True)


def clean(y):
    """Births in a named hospital or clinic, columns named as in the Brazilian test."""
    T = pd.read_parquet(D / f"mb{y}.parquet"); T["row"] = np.arange(len(T)); T = T[T.clues.str.len().eq(11) & ~T.place.isin([10, 11, 12])].copy(); T["plur"] = np.where(T.plur <= 1, 1, T.plur); T["csec"] = T.route == 3; T["low"] = T.school.isin([1, 2, 31, 32, 51, 52]); T["nurse"] = T.attend != 1; T["fewv"] = T.visits.between(0, 3); T["young"] = T.mage.between(10, 19); T["ind"] = T.indig == 1; T["out"] = T.home != T.town; T["tiny"] = T.bw.between(1, 1499); return T.rename(columns={"clues": "hosp"})


def habits(*years):
    for y in map(int, years):
        T = clean(y); H = rn.healthy(T[T.tt >= 0]); R = H.assign(min5=H.tt % 5 == 0, hour0=H.tt % 100 == 0, r100=H.bw % 100 == 0).groupby("hosp").agg(nh=("min5", "size"), min5=("min5", "mean"), hour0=("hour0", "mean"), r100=("r100", "mean")); R = R[R.nh >= 100]; R.to_parquet(D / f"mhab{y}.parquet"); print(y, "hospitals", len(R), R.median().round(3).to_dict(), flush=True)


def deaths(*years):
    """Deaths under 28 days in the files registered in these years. Age: 1xxx hours (0xxx minutes, if used), 2xxx days."""
    L = []; K = ["ent_resid", "mun_resid", "loc_resid", "ent_ocurr", "mun_ocurr", "causa_def", "sexo", "edad", "sem_gest", "gramos", "dia_nacim", "mes_nacim", "anio_nacim", "anio_ocur"]
    for y in map(int, years):
        z = zipfile.ZipFile(D / f"DEFUN_{y}.zip"); f = max(z.infolist(), key=lambda i: i.file_size)
        for T in pd.read_csv(z.open(f), usecols=lambda c: c.strip().lower() in K, dtype=str, encoding="latin-1", chunksize=300000):
            T.columns = [c.strip().lower() for c in T.columns]; a = pd.to_numeric(T.edad, errors="coerce"); T = T[(a < 2000) | a.between(2001, 2027)]; a = pd.to_numeric(T.edad); L.append(pd.DataFrame(dict(file=y, days=np.where(a >= 2001, a - 2000, 0), cause=T.causa_def.fillna(""), sex=num(T.sexo), bw=num(T.gramos, (9999, 8888)), weeks=num(T.sem_gest, (99, 88)), date=num(T.anio_nacim) * 10000 + num(T.mes_nacim) * 100 + num(T.dia_nacim), home=num(T.ent_resid) * 1000 + num(T.mun_resid), loc=num(T.loc_resid), dtown=num(T.ent_ocurr) * 1000 + num(T.mun_ocurr))))
    X = pd.concat(L, ignore_index=True); X.to_parquet(D / "md.parquet"); print("deaths under 28 days by file", X.file.value_counts().sort_index().to_dict(), "weight", round(float(X.bw.between(200, 7000).mean()), 3), "weeks", round(float(X.weeks.between(20, 45).mean()), 3), "birth date", round(float((X.date > 20000000).mean()), 3), flush=True)


STEPS = [["date", "sex", "bw", "weeks", "home"], ["date", "sex", "bw", "home"], ["date", "bw", "weeks", "home"], ["date", "sex", "bw", "weeks", "town"], ["date", "sex", "weeks", "home", "loc"], ["date", "sex", "weeks", "home", "town"]]      # only keys whose false share (birth dates moved by a week) is 11% or less


def link(*years):
    X = pd.read_parquet(D / "md.parquet"); X["town"] = X.dtown; X["by"] = X.date // 10000; X = X[X.by.isin(list(map(int, years)))].reset_index(drop=True); P = pd.concat([pd.read_parquet(D / f"mb{y}.parquet", columns=["date", "sex", "bw", "weeks", "home", "loc", "town"]).assign(by=y, row=lambda t: np.arange(len(t))) for y in map(int, years)], ignore_index=True); X["row"], X["step"] = -1, -1
    for i, k in enumerate(STEPS):
        t = X[(X.row < 0) & (X[k] > 0).all(axis=1)]; Q = P[(P[k] > 0).all(axis=1)]; Q = Q[~Q.duplicated(k, keep=False)]; j = t.reset_index()[["index", *k]].merge(Q[[*k, "by", "row"]], on=k, how="inner").drop_duplicates("index").drop_duplicates(["by", "row"]); X.loc[j["index"], "row"] = j.row.values; X.loc[j["index"], "step"] = i
    ok = X.row >= 0; print("joined", round(float(ok.mean()), 4), "by year of birth", X.assign(ok=ok).groupby("by").ok.agg(["size", "mean"]).round(3).to_dict("index"), "by step", X.step.value_counts().sort_index().to_dict(), "twice", int(X[ok].duplicated(["by", "row"]).sum()), flush=True); X[ok].drop_duplicates(["by", "row"]).to_parquet(D / "ml.parquet")


MIX = ["mage", "school", "marital", "kids", "lost", "csec", "visits", "sex", "ind", "cover", "bw", "weeks", "plur", "start"]


def year(y):
    T = clean(y); X = pd.read_parquet(D / "ml.parquet"); X = X[X.by == y].set_index("row"); T["d28"] = T.row.isin(X.index).astype(int); T["d7"] = T.row.isin(X.index[X.days < 7]).astype(int); T["mal"] = T.row.isin(X.index[X.cause.str[0] == "Q"]).astype(int); return T


def frame():
    import lightgbm as lgb
    P = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_data_in_leaf=2000, num_threads=2, verbose=-1, feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1, seed=1); Y = (2022, 2023, 2024, 2025); A = {y: year(y) for y in Y}; X = lambda T: T[MIX].astype(np.float32).where(T[MIX].astype(np.float32) >= 0).assign(bw=(T.bw.where(T.bw > 0) // 100 * 100 + 50).astype(np.float32), state=(T.home // 1000).astype(np.float32)); G = []
    for y in Y:                                  # the mix is learned on the other three years
        L = pd.concat([A[q] for q in Y if q != y]); a = rn.should_live(L); m1 = lgb.train(P, lgb.Dataset(X(L[a]), L.d7[a]), 150); m2 = lgb.train(P, lgb.Dataset(X(L), L.d28), 300); T = A[y]; a = rn.should_live(T); T["e28"] = m2.predict(X(T), num_threads=2); T["e7"] = 0.0; T.loc[a, "e7"] = m1.predict(X(T[a]), num_threads=2); T["ka"] = T.d28 - T.mal; T["k7"] = T.d7 * a * (1 - T.mal); T["ok"] = a
        g = T.groupby("hosp").agg(births=("ok", "size"), n=("ok", "sum"), ka=("ka", "sum"), k7=("k7", "sum"), oq=("mal", "sum"), e28=("e28", "sum"), e7=("e7", "sum"), tiny=("tiny", "mean"), low=("low", "mean"), csec=("csec", "mean"), out=("out", "mean"), nurse=("nurse", "mean"), fewv=("fewv", "mean"), young=("young", "mean"), ind=("ind", "mean"), town=("town", lambda v: v.mode().iloc[0])).reset_index(); g["tb"] = np.log(g.town.map(T.groupby("town").size())); g["y"] = y; G.append(g)
    G = pd.concat(G, ignore_index=True); F = G.merge(pd.concat([pd.read_parquet(D / f"mhab{y - 1}.parquet").assign(y=y).reset_index() for y in Y]), on=["hosp", "y"]); K = G[["hosp", "y", "k7", "ka", "e7", "e28"]]
    for l in (1, 2): u = K.copy(); u["y"] += l; F = F.merge(u.rename(columns={c: f"{c}_{l}" for c in ("k7", "ka", "e7", "e28")}), on=["hosp", "y"], how="left")
    F = F.fillna({f"{c}_{l}": 0 for c in ("k7", "ka", "e7", "e28") for l in (1, 2)}); F = F[(F.n >= 100) & (F.y > 2022)].reset_index(drop=True); F["past"] = np.log((F.k7_1 + F.k7_2 + 3) / (F.e7_1 + F.e7_2 + 3)); F["pasta"] = np.log((F.ka_1 + F.ka_2 + 3) / (F.e28_1 + F.e28_2 + 3)); F["ltiny"] = np.log(F.tiny + 0.002); F["m"] = 10 * F.min5; F["st"] = F.hosp.str[:2]; F["inst"] = F.hosp.str[2:5]; F["eq"] = F.births
    for o, e in (("k7", "e7"), ("ka", "e28"), ("oq", "eq")): F["E" + o] = F[e] * F.groupby("y")[o].transform("sum") / F.groupby("y")[e].transform("sum")
    F.to_parquet(D / "frame.parquet"); return F


R = rn.R + ["ind"]


def final():
    F = frame(); c = F.inst.value_counts(); I = np.array([(F.inst == k) for k in c.index[c >= 15]]).T.astype(float); X = np.c_[I, rn.design(F, R), F.m]; Z = dict(hospitals=int(F.hosp.nunique()), births=int(F.births.sum()), deaths=int(F.ka.sum()), deaths_should_live=int(F.k7.sum()), deaths_malformations=int(F.oq.sum()), spread_of_habit=round(float(F.min5.std()), 3))
    Z["M1 all newborn deaths but malformations, per 10 points"] = m1 = rn.eff(F, X, "ka"); Z["M2 malformation deaths"] = m2 = rn.eff(F, X, "oq"); Z["M3 each year"] = {int(y): rn.eff(F[F.y == y], X[(F.y == y).values], "ka", 60) for y in sorted(F.y.unique())}; W = F[F.groupby(["town", "y"]).hosp.transform("nunique") >= 2].reset_index(drop=True); tw = pd.get_dummies(W.town).values.astype(float); IW = np.array([(W.inst == k) for k in c.index[c >= 15]]).T.astype(float); t = rn.eff(W, np.c_[tw, IW, rn.design(W, ["ltiny", "low", "csec", "pasta"], state=False), W.m], "ka", 40); Z["same town, Mexico"] = [int(W.town.nunique()), int(W.hosp.nunique()), int(W.ka.sum()), *t]
    b = json.loads((OUT / "roundnum_test.json").read_text())["T3 same town"][3:]; q = [(np.log(v[0]), (np.log(v[2]) - np.log(v[1])) / 3.92) for v in (b, t)]; w = np.array([1 / s ** 2 for _, s in q]); e = float((w * [v for v, _ in q]).sum() / w.sum()); s = float(w.sum() ** -0.5); Z["M4 same town, Brazil's test and Mexico together"] = m4 = [round(float(np.exp(v)), 4) for v in (e, e - 1.96 * s, e + 1.96 * s)]
    Z["babies who should live"] = rn.eff(F, X, "k7"); Z["same hospital over the years"] = rn.same_hospital(F, "ka"); Z["without institution"] = rn.eff(F, X[:, I.shape[1]:], "ka", 60); Z["mix only"] = rn.eff(F, np.c_[np.ones(len(F)), F.m], "ka", 60); Z["beside it: weight ends in 00, one spread"] = rn.eff(F, np.c_[X[:, :-1], (F.r100 - F.r100.mean()) / F.r100.std()], "ka", 60)
    q = F.sort_values("min5"); q = np.minimum(((q.groupby("y").births.cumsum() / q.groupby("y").births.transform("sum")).reindex(F.index) * 5).astype(int), 4); f = rn.pois(np.c_[X[:, :-1], np.array([(q == k) for k in range(1, 5)]).T.astype(float)], F.ka.values.astype(float), F.Eka.values)[-4:]; Z["fifths"] = [dict(fifth=k + 1, rounded=round(float(np.average(F.min5[q == k], weights=F.births[q == k])), 3), hospitals=int(F.hosp[q == k].nunique()), births=int(F.births[q == k].sum()), deaths=int(F.ka[q == k].sum()), expected_mix=round(float(F.Eka[q == k].sum()), 1), ratio_all_rivals=round(float(np.exp(np.r_[0, f][k])), 3)) for k in range(5)]
    Z["rules"] = dict(M1=m1[1] > 1, M2=m2[1] <= 1, M3=all(v[0] > 1 for v in Z["M3 each year"].values()), M4=m4[1] > 1); Z["verdict"] = "holds in a second country" if Z["rules"]["M1"] and Z["rules"]["M2"] else "not in Mexico" if m1[0] <= 1 or m1[2] < 1.0226 else "cannot tell"; [print(k, json.dumps(v)) for k, v in Z.items()]; (OUT / "roundmx.json").write_text(json.dumps(Z, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
