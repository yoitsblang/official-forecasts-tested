"""How much does a family tell about a lifespan? People with dated lives in Wikidata, forecast at their 50th birthday from what was known that day (Claude, 2026-12-22; plan: plans/patterns.md, F4).

python -m augur.families table | dev | final        Data: AUGUR_DATA/families (public, CC0). dev uses the first half of the families only; final opens the second half once."""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "families"; OUT = Path(__file__).resolve().parents[1] / "research/patterns"; Y = 365.2425
q = lambda s: s.str.extract(r"Q(\d+)>?$")[0].astype(float)


def table(at=50):
    P = pd.read_parquet(D / "people.parquet"); S = pd.read_csv(D / "sex.tsv", sep="\t", dtype=str); S.columns = ["x", "g"]; S = S.apply(q).drop_duplicates("x").set_index("x").g; P["male"] = S.map({6581097.0: 1.0, 6581072.0: 0.0})
    for c in "bd": k = (P["p" + c] >= 9) & P["same" + c].eq(True); P["t" + c] = np.where(k, P["y" + c] + np.where(P["p" + c] >= 10, (P["m" + c] - .5) / 12, .5), np.nan)      # to the month where the month is known
    P["age"] = P.td - P.tb; fam = P.father.fillna(P.mother); P["half"] = (fam * 2654435761) % 4294967296 // 65536 % 2
    X = P[fam.notna() & P.age.between(at, 110) & P.yb.between(1600, 1915) & P.male.notna()].copy(); t = X.tb + at; X["t"] = t
    def rel(ids, name):      # what was known about a relative on the 50th birthday: age at death if already dead, else the age reached
        R = P.reindex(ids.values); a = (R.td.values - R.tb.values); dead = R.td.values <= t.values; good = (a >= 0) & (a < 111); X[name + "_dead_at"] = np.where(good & dead, a, np.nan); X[name + "_alive_at"] = np.where(good & ~dead, t.values - R.tb.values, np.nan); X[name + "_age_at_birth"] = np.where(good, X.tb.values - R.tb.values, np.nan); return R
    Fa = rel(X.father, "father"); Mo = rel(X.mother, "mother")
    for n, r in (("ff", Fa.father), ("fm", Fa.mother), ("mf", Mo.father), ("mm", Mo.mother)): rel(pd.Series(r.values, index=X.index), n)
    X["grand_dead_mean"] = X[[f"{n}_dead_at" for n in ("ff", "fm", "mf", "mm")]].mean(axis=1); X["grand_known"] = X[[f"{n}_dead_at" for n in ("ff", "fm", "mf", "mm")]].notna().sum(axis=1)
    # brothers and sisters by the same father: grown ones dead before the birthday, and those still living
    K = P[P.father.notna() & P.tb.notna() & P.td.notna()][["father", "tb", "td"]]; J = X[X.father.notna()][["father", "t"]].rename_axis("me").reset_index().merge(K.rename_axis("sib").reset_index(), on="father"); J = J[(J.me != J.sib) & (J.td - J.tb).between(0, 110) & (J.tb < J.t)]; J["gone"] = J.td <= J.t; J["a"] = J.td - J.tb; J["reach"] = J.t - J.tb
    g = J.groupby("me"); X["sibs"] = g.size(); G = J[J.gone & (J.a >= 15)].groupby("me").a; X["sib_dead_n"], X["sib_dead_mean"] = G.size(), G.mean(); X["sib_child_deaths"] = J[J.gone & (J.a < 15)].groupby("me").size(); A = J[~J.gone].groupby("me").reach; X["sib_alive_n"], X["sib_alive_oldest"] = A.size(), A.max()
    for c in ("sibs", "sib_dead_n", "sib_child_deaths", "sib_alive_n"): X[c] = X[c].fillna(0)
    M = pd.read_csv(D / "spouse.tsv", sep="\t", dtype=str); M.columns = ["a", "b"]; M = M.apply(q).dropna().drop_duplicates("a").set_index("a").b; rel(pd.Series(M.reindex(X.index).values, index=X.index), "spouse"); X = X.drop(columns=["spouse_age_at_birth"])
    X.to_parquet(D / "f4.parquet"); print(X.shape, "by half", X.half.value_counts().to_dict(), "mean age at death", round(X.age.mean(), 2)); print(X.filter(regex="_at$|mean").notna().mean().round(3).to_dict())


BASE = ["male", "tb"]
GROUPS = {"father": ["father_dead_at", "father_alive_at"], "mother": ["mother_dead_at", "mother_alive_at"], "grandparents": ["ff_dead_at", "fm_dead_at", "mf_dead_at", "mm_dead_at", "grand_dead_mean", "ff_alive_at", "fm_alive_at", "mf_alive_at", "mm_alive_at"],
          "brothers and sisters": ["sibs", "sib_dead_n", "sib_dead_mean", "sib_child_deaths", "sib_alive_n", "sib_alive_oldest"], "husband or wife": ["spouse_dead_at", "spouse_alive_at"], "parents' ages at birth": ["father_age_at_birth", "mother_age_at_birth"]}


def fit(T, f, obj="l2", **k):
    import lightgbm as lgb
    return lgb.LGBMRegressor(objective=obj, n_estimators=k.pop("n", 400), learning_rate=.03, num_leaves=15, min_child_samples=300, subsample=.7, subsample_freq=1, colsample_bytree=.7, reg_lambda=20, n_jobs=3, verbose=-1, seed=7, **k).fit(T[f], T.age)


def judge(e, r, y, fam, boot=1000):
    """Share of the squared miss removed, against rival r, and mean absolute miss; families resampled whole."""
    d = pd.DataFrame(dict(f=fam, a=(y - e) ** 2, b=(y - r) ** 2)).groupby("f").sum(); rng = np.random.default_rng(5); w = rng.poisson(1, (boot, len(d))); s = 1 - (w @ d.a.values) / (w @ d.b.values); return dict(explained=round(float(1 - d.a.sum() / d.b.sum()), 4), range95=[round(float(x), 4) for x in np.quantile(s, [.025, .975])], miss_years=[round(float(np.abs(y - r).mean()), 3), round(float(np.abs(y - e).mean()), 3)])


def dev():
    X = pd.read_parquet(D / "f4.parquet"); X = X[X.half == 0]; fam = X.father.fillna(X.mother); fold = (fam * 40503 % 65536 // 13 % 5).astype(int); allf = BASE + sum(GROUPS.values(), []); R = {}
    def cv(f): p = pd.Series(np.nan, X.index); [p.__setitem__(fold == k, fit(X[fold != k], f).predict(X.loc[fold == k, f])) for k in range(5)]; return p
    b = cv(BASE); R["people"] = len(X)
    for n, f in [("everything", allf)] + [("only " + g, BASE + v) for g, v in GROUPS.items()] + [("all but " + g, [x for x in allf if x not in v]) for g, v in GROUPS.items()]: R[n] = judge(cv(f), b, X.age, fam); print(n, R[n], flush=True)
    (OUT / "f4_dev.json").write_text(json.dumps(R, indent=1))


def final():
    """The second half of the families, opened once: fitted on the first half."""
    X = pd.read_parquet(D / "f4.parquet"); A, B = X[X.half == 0], X[X.half == 1]; allf = BASE + sum(GROUPS.values(), []); fam = B.father.fillna(B.mother); b = fit(A, BASE).predict(B[BASE]); e = fit(A, allf).predict(B[allf]); R = dict(people=len(B), families=int(fam.nunique()), everything=judge(e, b, B.age.values, fam.values))
    for n, v in GROUPS.items(): R["only " + n] = judge(fit(A, BASE + v).predict(B[BASE + v]), b, B.age.values, fam.values)
    B = B.assign(b=b, e=e); r = lambda m: dict(n=int(m.sum()), extra_years=round(float((B.age - B.b)[m].mean()), 2), se=round(float((B.age - B.b)[m].std() / m.sum() ** .5), 2)); fd, md = B.father_dead_at, B.mother_dead_at
    R["parents"] = {"both died before 60": r((fd < 60) & (md < 60)), "both died at 80 or later or alive past 80": r(((fd >= 80) | (B.father_alive_at >= 80)) & ((md >= 80) | (B.mother_alive_at >= 80))), "father died before 60": r(fd < 60), "father 80 or later": r((fd >= 80) | (B.father_alive_at >= 80)), "mother died before 60": r(md < 60), "mother 80 or later": r((md >= 80) | (B.mother_alive_at >= 80))}
    k = pd.qcut(B.e - B.b, 10, labels=False); R["tenths"] = [dict(said=round(float((B.e - B.b)[k == i].mean()), 2), was=round(float((B.age - B.b)[k == i].mean()), 2), n=int((k == i).sum())) for i in range(10)]
    (OUT / "f4_final.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=0))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
