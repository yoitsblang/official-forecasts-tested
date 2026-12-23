"""Our county outage forecast scored the way the closest published study scores (arXiv 2610.20918); plan: research/outage/PLAN_compare.md (Claude, 2026-12-22).

python -m augur.outagecmp labels    their six-hour outcome rebuilt from the raw tables, and the first gate
python -m augur.outagecmp look      one look at 2024 -> research/outage/compare.json"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from .outagedata import D, fips

OUT = Path(__file__).resolve().parent.parent / "research/outage"; YEARS = (2022, 2023, 2024); T0 = pd.Timestamp("2022-01-01")


def housing(F):
    H = pd.read_csv(D / "geo/HU-EST2020_ALL.csv", encoding="latin-1"); H = H[H.SUMLEV == 50]; return F.fips.map(pd.Series(H.HUESTIMATE042020.values, H.STATE * 1000 + H.COUNTY)).astype(float).values


def severity(before=0):
    """windows x counties from 2022 (or earlier): highest reading over housing units; nan without records."""
    F = fips(); h = housing(F); L = []
    for y in range(YEARS[0] - before, YEARS[-1] + 1): G = np.load(D / f"grid/{y}.npy", mmap_mode="r"); g = np.asarray(G).reshape(len(F), -1, 24).max(2).astype("float32"); g[g < 0] = np.nan; L.append((g / h[:, None].astype("float32")).T)
    return F, np.concatenate(L)


def events(S, lev=.05, least=1, gap=0):
    """Every window at 5% or more, as in their formula (2); least=4, gap=2 is the 24-hour rule of their list of storms (see the change in the plan)."""
    Y = np.zeros(S.shape, bool)
    for c in range(S.shape[1]):
        i = np.flatnonzero(np.nan_to_num(S[:, c]) >= lev)
        if not len(i): continue
        for r in np.split(i, np.flatnonzero(np.diff(i) > gap + 1) + 1):
            if r[-1] - r[0] + 1 >= least: Y[r[0]:r[-1] + 1, c] = True
    return Y


def labels():
    F, S = severity(); Y = events(S); t = T0 + pd.to_timedelta(np.arange(len(S)) * 6, "h"); seen = ~np.isnan(S); days = seen.reshape(-1, 4, S.shape[1]).any(1).mean(0); keep = (days >= .5) & (F["pop"].values > 0); r = {str(y): float(Y[t.year == y][:, keep][seen[t.year == y][:, keep]].mean()) for y in YEARS}; al = float(Y[:, keep][seen[:, keep]].mean())
    G = dict(counties=int(keep.sum()), unobserved=float(1 - seen[:, keep].mean()), rate_all=al, **{f"rate_{k}": v for k, v in r.items()}); ok = 2350 <= G["counties"] <= 2650 and .017 <= r["2022"] <= .022 and .020 <= r["2024"] <= .026; print({k: round(v, 4) for k, v in G.items()}, "theirs: 2491 counties, 0.463 unobserved, 0.0203, 0.0193 in 2022, 0.0227 in 2024 | first gate", "PASSED" if ok else "FAILED")
    np.savez_compressed(D / "geo/compare_labels.npz", y=Y, s=S.astype("float32"), keep=keep, fips=F.fips.values); return G, ok


def hourly(y):
    """County gust and wind of the storm model run by hour: the window itself (hours 24 to 30) and the day before it."""
    from .outagewx import pixels
    f = pixels()["fips"]; L = []
    for p in sorted((D / "wx").glob(f"hourly_{y}-*.npz")):
        z = np.load(p)
        for k in z.files:
            a = z[k].astype("float32") / 4; q = {"fips": f, "day": pd.Timestamp(k)}
            for n, v in zip("gw", a): q[f"h{n}_in"], q[f"h{n}_inm"], q[f"h{n}_18"], q[f"h{n}_12"], q[f"h{n}_00"], q[f"h{n}_n15"] = v[24:31].max(0), v[24:31].mean(0), v[18:24].max(0), v[12:18].max(0), v[1:12].max(0), (v[1:31] >= 15).sum(0).astype("float32")
            L.append(pd.DataFrame(q))
    return pd.concat(L, ignore_index=True)


def rows(y):
    from .outage import load
    z = np.load(D / "geo/compare_labels.npz"); T = load(y).merge(hourly(y), on=["fips", "day"]); T = T[T.fips.isin(z["fips"][z["keep"]])]
    if y >= 2022: Y, S = z["y"], z["s"]; w = ((T.day - T0).dt.days.values + 1) * 4
    else: Y, S = OLD[0], OLD[1]; w = ((T.day - pd.Timestamp("2018-01-01")).dt.days.values + 1) * 4
    k = w < len(Y); T, w = T[k].reset_index(drop=True), w[k]; c = np.searchsorted(z["fips"], T.fips.values); T["ev"], T["sev"] = Y[w, c], S[w, c]; return T[T.sev.notna()].reset_index(drop=True)


OLD = None


def look():
    global OLD
    import lightgbm as lgb
    from sklearn.metrics import average_precision_score as ap
    from .outage import STATE, TRUTH, gbm
    F, S = severity(4); OLD = (events(S), S.astype("float32")); A = {y: rows(y) for y in range(2018, 2025)}; V, X = A[2023], A[2024]; f = [c for c in X.columns if c not in TRUTH | STATE | {"ev", "sev"}]; print("inputs", len(f), {y: (len(a), round(float(a.ev.mean()), 4)) for y, a in A.items()}, flush=True)
    z = np.load(D / "geo/compare_labels.npz"); t = T0 + pd.to_timedelta(np.arange(len(z["y"])) * 6, "h"); m = np.asarray(t.year == 2022); sn = ~np.isnan(z["s"][m]); r = pd.Series((z["y"][m] & sn).sum(0) / np.maximum(sn.sum(0), 1), z["fips"]); P = {"past rate": X.fips.map(r).values}
    kw = dict(n_estimators=1000, learning_rate=.05, num_leaves=63, subsample=.8, subsample_freq=1, colsample_bytree=.8, reg_lambda=1., min_child_samples=100, n_jobs=3, verbose=-1, seed=1)
    def fit(T, f): g = lgb.LGBMClassifier(**kw).fit(T[f], T.ev, eval_set=[(V[f], V.ev)], eval_metric="average_precision", callbacks=[lgb.early_stopping(50, first_metric_only=True, verbose=False)]); print("trees", g.best_iteration_, flush=True); return g.predict_proba(X[f])[:, 1]
    P["ours, same years"] = fit(A[2022], f); more = pd.concat([A[y] for y in range(2018, 2023)], ignore_index=True); P["ours, 2018 on"] = fit(more, f); fs = f + sorted(STATE); P["with evening outages"] = fit(A[2022], fs); P["gust alone"] = X.g_c.values
    y = X.ev.values; wk = (X.day - pd.Timestamp("2024-01-01")).dt.days.values // 7; U = np.unique(wk); ix = [np.flatnonzero(wk == u) for u in U]; rg = np.random.default_rng(3); draws = [np.concatenate([ix[i] for i in rg.integers(0, len(U), len(U))]) for _ in range(1000)]
    from joblib import Parallel, delayed
    J = dict(windows=len(X), events=int(y.sum()), rate=float(y.mean()), counties=int(X.fips.nunique()), theirs=dict(auc_pr=.1207, weather_only=.1027, past_rate=.047, rate=.0227, burden=.356, burden_past_rate=.192, burden_perfect=.893), scores={}); key = X.day.values; tot = X.groupby("day").sev.sum(); hot = tot.index[tot >= tot.quantile(.9)]; H = X[X.day.isin(hot)]
    def burden(p): q = pd.Series(p, X.index)[H.index]; return float(np.mean([g.sev[q[g.index].rank(ascending=False, method="first") <= .1 * len(g)].sum() / g.sev.sum() for _, g in H.groupby("day")]))
    for n, p in P.items(): b = Parallel(3, prefer="threads")(delayed(ap)(y[d], p[d]) for d in draws); J["scores"][n] = dict(auc_pr=float(ap(y, p)), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)), burden=burden(p)); print(n, {k: round(v, 4) for k, v in J["scores"][n].items()}, flush=True)
    J["burden_perfect"] = burden(X.sev.values); J["gate2"] = .040 <= J["scores"]["past rate"]["auc_pr"] <= .055; s = J["scores"]["ours, same years"]; J["pass"] = bool(J["gate2"] and s["lo"] > .1207); X[["fips", "day", "ev", "sev"]].assign(**{k: v for k, v in P.items()}).to_parquet(D / "model/compare_2024.parquet"); (OUT / "compare.json").write_text(json.dumps(J, indent=1), encoding="utf-8"); print({k: v for k, v in J.items() if k != "scores"})


if __name__ == "__main__":
    dict(labels=labels, look=look)[sys.argv[1]]()
