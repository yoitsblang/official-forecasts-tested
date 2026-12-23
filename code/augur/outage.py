"""Tomorrow's chance that at least 5% (or 20%) of a county's homes lose power, from the evening before (plan: research/outage/PLAN.md; Claude, 2026-12-22).

python -m augur.outage cv [5 20 1]          2018 to 2023, each year from 2019 left out in turn: rivals, our model, the blend; nothing later is opened
python -m augur.outage placebo              the same with the forecast and evening readings of a random other day of the month
python -m augur.outage final                the frozen model on 2024 and 2025: one look
python -m augur.outage report               tables, checks and real cases -> research/outage/result.json
python -m augur.outage spikes               added after the look: the same scores without outages that last under an hour or look like a bad reading"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from .outagedata import D

OUT = Path(__file__).resolve().parent.parent / "research/outage"; MOD = D / "model"; LEV = {5: .05, 20: .2, 1: .01}; YEARS = range(2019, 2024); QUIET = .02
TRUTH = {"fips", "day", "peak", "one", "slots", "rows", "hrs", "cust", "year", "wt"}; FIXED = {"ra1", "ra5", "ra20", "rm1", "rm5", "rm20", "forest", "wood", "town", "farm", "height", "off", "size", "dens", "lat", "lon", "sin", "cos", "weekend", "v4", "rl1", "rl5", "rl20", "n_g_c", "n_g_x", "n_w_x", "n_p_m"}
STATE = {"now", "h6", "today", "week", "rows30", "idle", "nb_now", "nb_h6", "nb_today"}      # the evening's outage readings: a live version from open data would not have them
sg = lambda x: 1 / (1 + np.exp(-x)); lo = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
PAR = dict(n_estimators=900, learning_rate=.025, num_leaves=95, min_child_samples=500, colsample_bytree=.25, subsample=.7, subsample_freq=1, reg_lambda=10, max_bin=127, n_jobs=2, verbose=-1, seed=7)


def yes(T, l): return ((T.peak >= LEV[l]) & ((l != 1) | (T.peak * T.cust >= 250))).values.astype("int8")      # 1% goes with 250 customers, as in the public model


def load(y, thin=0., cols=None):
    T = pd.read_parquet(D / f"tab/{y}.parquet", columns=cols); T["year"] = np.int16(y); T["wt"] = np.float32(1)
    if thin:      # every row where something happened, was going on or was forecast; the rest thinned out and weighted back up
        k = (T.peak >= .01) | (T.now >= .01) | (T.g_x >= 24) | (T.ice_m >= 1); r = np.random.default_rng(y).random(len(T)) < thin; T["wt"] = np.where(k, 1, 1 / thin).astype("float32"); T = T[k | r].reset_index(drop=True)
    return more(T, y)


def more(T, y):
    """Wind against what is normal here, and last year's own rate."""
    from .outagetab import lastyear
    from .outagedata import fips
    f = fips().fips.values; i = np.searchsorted(f, T.fips.values); L = pd.read_parquet(D / "geo/local.parquet").set_index("fips").loc[f]
    for l in LEV: T[f"rl{l}"] = lo(lastyear(y, l))[i].astype("float32")
    for k in ("g_c", "g_x", "w_x", "p_m"): b = L[f"n_{k}_99"].values[i]; T[f"r_{k}"] = (T[k].values / np.maximum(b, .5)).astype("float32"); T[f"n_{k}"] = b.astype("float32")
    return T


def feats(T): return [c for c in T.columns if c not in TRUTH]


hinge = lambda x, ks: [np.maximum(np.nan_to_num(x) - k, 0) for k in ks]; ln = lambda x, e: np.log(np.nan_to_num(np.asarray(x, "float64")) + e) - np.log(e)


def design(T, l, who):
    """Inputs of the formulas. A: usual rate. B: + forecast gust. C: + today's outages. E: everything."""
    r = T[f"rm{l}"].values.astype("float64"); X = [r]
    if who == "A": X += [T[f"ra{l}"].values]
    if who in "BE": X += [T.g_m.values, T.g_c.values] + hinge(T.g_c.values, (10, 14, 18, 22, 27)) + hinge(T.g_x.values, (12, 18, 24, 30))
    if who in "CE": X += [ln(T.today, .002), ln(T.now, .002), ln(T.h6, .002), (T.today >= LEV[l]).values, (T.now >= LEV[l]).values]
    if who == "E": cold = np.clip((276 - T[["t12", "t18", "t24"]].min(axis=1).values) / 6, 0, 1); X += hinge(T.w_x.values, (0, 10, 16, 22)) + [T.w_m.values, ln(T.ice_m, .2), ln(T.sn_m, 1), ln(T.sn_m, 1) * cold, ln(T.p_m, 1), ln(T.l_sum, .05), ln(T.l_x, .1), ln(T.cape21, 100), T.soil.fillna(60).values / 10, T.g_m.values * T.forest.values, ln(T.nb_h6, .002), ln(T.week, .002), T.sin.values, T.cos.values, T.rm1.values, T.hours_15.values, (T.spcC.fillna(0)).values]
    return np.nan_to_num(np.column_stack([np.asarray(x, "float64") for x in X])).astype("float32")


class Line:
    def fit(s, X, y, w):
        from sklearn.linear_model import LogisticRegression
        s.m, s.s = X.mean(0), X.std(0) + 1e-6; s.f = LogisticRegression(max_iter=300).fit((X - s.m) / s.s, y, sample_weight=w); return s
    def raw(s, X): return s.f.decision_function((X - s.m) / s.s)


def ll(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return -np.where(y == 1, np.log(p), np.log(1 - p))


def show(P, y, q, tag=""):
    """P: {name: chances}; Brier gain over A, log loss, ranking; all days, then quiet evenings."""
    from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
    for n, m in (("all days", np.ones(len(y), bool)), ("quiet evenings", q)):
        b = ((P["A"][m] - y[m]) ** 2).mean(); print(f"  {tag}{n}: {int(y[m].sum())} of {m.sum()} | " + " | ".join(f"{k} gain {100 * (1 - ((p[m] - y[m]) ** 2).mean() / b):.2f}% ll {ll(p[m], y[m]).mean():.5f} ap {ap(y[m], p[m]):.3f} auc {auc(y[m], p[m]):.3f}" for k, p in P.items()), flush=True)


def shuffle(T, seed=11):
    """Placebo: everything that is not fixed about the county and the season comes from a random other day of the same month, whole country together."""
    k = [c for c in feats(T) if c not in FIXED]; d = T.day.values.astype("datetime64[D]"); u = np.unique(d); m = u.astype("datetime64[M]"); g = np.random.default_rng(seed); to = {}
    for x in np.unique(m): a = u[m == x]; to.update(zip(a, np.roll(a, g.integers(3, max(4, len(a) - 3)))))
    S = T[["fips", "day"]].copy(); S["day"] = pd.to_datetime(pd.Series(d).map(to).values); R = S.merge(T[["fips", "day"] + k], on=["fips", "day"], how="left"); T = T.copy(); T[k] = R[k].values; return T[T.g_m.notna()].reset_index(drop=True)


def gbm(T, f, y, w, **k):
    import lightgbm as lgb
    return lgb.LGBMClassifier(**{**PAR, **k}).fit(T[f], y, sample_weight=w)


def cv(levels=(5, 20, 1), fake=False, tag="", par={}):
    """Models that never saw the year they are scored on; kept for the final."""
    import joblib
    MOD.mkdir(exist_ok=True); thinned = lambda t: t[(np.random.default_rng(3).random(len(t)) < .15) | (t.peak >= .01)].assign(wt=lambda x: np.where(x.peak >= .01, 1, 1 / .15).astype("float32")); S = [thinned(shuffle(load(y))) if fake else load(y, .1) for y in range(2018, 2024)]
    T = pd.concat(S, ignore_index=True); del S; f = feats(T); print("training rows", len(T), "inputs", len(f), flush=True)
    for l in levels:
        t = time.time(); y = yes(T, l); w = T.wt.values; X = {k: design(T, l, k) for k in "ABCE"}; R = []
        for v in YEARS:
            tr = (T.year != v).values; M = {k: Line().fit(X[k][tr], y[tr], w[tr]) for k in X}; g = gbm(T[tr], f, y[tr], w[tr], **par); fw = [c for c in f if c not in STATE]; gw = None if fake or l == 1 else gbm(T[tr], fw, y[tr], w[tr], **par); V = shuffle(load(v)) if fake else load(v); R.append(pd.DataFrame(dict(fips=V.fips, day=V.day, y=yes(V, l), now=V.now, **{k: M[k].raw(design(V, l, k)).astype("float32") for k in M}, g=g.predict_proba(V[f], raw_score=True).astype("float32"), **({} if gw is None else dict(gw=gw.predict_proba(V[fw], raw_score=True).astype("float32")))))); joblib.dump(dict(g=g, f=f, M=M, gw=gw, fw=fw), MOD / f"{tag}cv_{l}_{v}.joblib"); print(l, v, f"{time.time() - t:.0f}s", flush=True)
        R = pd.concat(R, ignore_index=True); b = Line().fit(R[["E", "g"]].values, R.y.values, None); R["ours"] = b.raw(R[["E", "g"]].values).astype("float32"); bw = Line().fit(R[["B", "gw"]].values, R.y.values, None) if "gw" in R else None; full = {k: Line().fit(X[k], y, w) for k in X}
        if bw: R["wx"] = bw.raw(R[["B", "gw"]].values).astype("float32")
        R.to_parquet(MOD / f"{tag}cv_{l}.parquet"); joblib.dump(dict(b=b, bw=bw, full=full), MOD / f"{tag}blend_{l}.joblib")
        print(f"== {l}% blend weights (scaled) {b.f.coef_.round(2).tolist()}"); show({k: sg(R[k].values) for k in ("A", "B", "C", "E", "g", "ours", "wx") if k in R}, R.y.values, (R.now < QUIET).values)


def held(l, fake=False):
    """2024 and 2025 with everything frozen: rates to the year before, formulas and models from 2023 and earlier."""
    import joblib
    tag = "fake_" if fake else ""; B = joblib.load(MOD / f"{tag}blend_{l}.joblib"); Ms = [joblib.load(MOD / f"{tag}cv_{l}_{v}.joblib") for v in YEARS]; L = []
    for y in (2024, 2025):
        T = shuffle(load(y)) if fake else load(y); R = pd.DataFrame(dict(fips=T.fips, day=T.day, y=yes(T, l), now=T.now, today=T.today, peak=T.peak, cust=T.cust, g_c=T.g_c, g_x=T.g_x, w_x=T.w_x, ice=T.ice_m, sn=T.sn_m, **{k: M.raw(design(T, l, k)).astype("float32") for k, M in B["full"].items()})); R["g"] = np.mean([m["g"].predict_proba(T[m["f"]], raw_score=True) for m in Ms], 0).astype("float32"); R["ours"] = B["b"].raw(R[["E", "g"]].values).astype("float32")
        if B.get("bw"): R["gw"] = np.mean([m["gw"].predict_proba(T[m["fw"]], raw_score=True) for m in Ms], 0).astype("float32"); R["wx"] = B["bw"].raw(R[["B", "gw"]].values).astype("float32")
        L.append(R)
    R = pd.concat(L, ignore_index=True); R.to_parquet(MOD / f"{tag}held_{l}.parquet"); print(f"{tag}{l}%", len(R), flush=True)


def gap(R, k, m, n=2000, seed=5):
    """Ours minus rival k: Brier (x 1e5) and log loss (x 1e5) with the 95% range from redrawn weeks."""
    r = R[m]; wk = pd.factorize((r.day - pd.Timestamp("2024-01-01")).dt.days // 7)[0]; y = r.y.values; o, a = sg(r.ours.values.astype(float)), sg(r[k].values.astype(float)); N = np.bincount(wk); d = [np.bincount(wk, (o - y) ** 2 - (a - y) ** 2), np.bincount(wk, ll(o, y) - ll(a, y))]; i = np.random.default_rng(seed).integers(0, len(N), (n, len(N))); den = N[i].sum(1)
    return [(float(x.sum() / N.sum() * 1e5), *[float(q) for q in np.percentile(x[i].sum(1) / den * 1e5, [2.5, 97.5])]) for x in d]


def table(R, m, ks):
    from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
    r = R[m]; y = r.y.values; b = ((sg(r.A.values) - y) ** 2).mean(); n = int(y.sum()); return {k: dict(brier_gain=float(100 * (1 - ((sg(r[k].values) - y) ** 2).mean() / b)), logloss=float(ll(sg(r[k].values), y).mean()), ap=float(ap(y, r[k])), auc=float(auc(y, r[k])), hit_of_top_n=float(y[np.argsort(-r[k].values, kind="stable")[:n]].mean())) for k in ks} | dict(n=len(r), events=n)


def bins(R, k="ours", e=(0, .001, .003, .01, .03, .1, .2, .3, .5, .7, 1.01)):
    p = sg(R[k].values); i = np.digitize(p, e) - 1; return [dict(low=e[j], n=int((i == j).sum()), said=float(p[i == j].mean()), happened=float(R.y.values[i == j].mean())) for j in range(len(e) - 1) if (i == j).any()]


def report():
    """Every check of the plan, in order; then cases and misses."""
    from .outagedata import fips
    J = {}; ks = ["A", "B", "C", "E", "wx", "ours"]; F = fips().set_index("fips"); OUT.mkdir(exist_ok=True, parents=True)
    for l in (5, 20):
        R = pd.read_parquet(MOD / f"held_{l}.parquet"); q = (R.now < QUIET).values; al = np.ones(len(R), bool); ca = (R.fips // 1000 == 6).values; y4 = (R.day.dt.year == 2024).values; w = R[R.y == 1].groupby("day").size().nlargest(10); bad = R.day.isin(w.index).values; j = J[l] = {}
        for n, m in dict(all=al, quiet=q).items():
            j[n] = dict(scores=table(R, m, ks), y2024=table(R, m & y4, ks), y2025=table(R, m & ~y4, ks), no_california=table(R, m & ~ca, ks), california=table(R, m & ca, ks), no_ten_worst_days=table(R, m & ~bad, ks), gaps={k: gap(R, k, m) for k in ("A", "B", "C", "E", "wx")}, gaps_no_ca={k: gap(R, k, m & ~ca, 500) for k in "ABC"}, gaps_no_worst={k: gap(R, k, m & ~bad, 500) for k in "ABC"}, bins=bins(R[m]))
            for nm, k in (("ours", "ours"), ("weather only", "wx")): p = sg(R[k].values[m]); h = p >= .3; j[n][f"at_30_or_more_{nm}"] = dict(n=int(h.sum()), said=float(p[h].mean()), happened=float(R.y.values[m][h].mean()))
        j["worst_days"] = {str(d)[:10]: int(v) for d, v in w.items()}; t = (R.today >= LEV[l]).values; j["plain_same_as_today"] = dict(said_yes=int(t.sum()), came_true=float(R.y.values[t].mean()), events_caught=float(t[R.y.values == 1].mean())); v = R[q]; j["seen_coming"] = {k: {str(c): float((sg(v[k].values[v.y.values == 1]) >= c).mean()) for c in (.05, .1, .3)} for k in ks}
        f = MOD / f"fake_held_{l}.parquet"
        if f.exists(): P = pd.read_parquet(f); j["placebo"] = {n: table(P, m, ["A", "E", "g", "ours"]) for n, m in dict(all=np.ones(len(P), bool), quiet=(P.now < QUIET).values).items()}
        V = R.assign(p=sg(R.ours.values), **{f"p{k}": sg(R[k].values) for k in ("A", "B", "C", "E", "wx")}); V["best"] = V[["pA", "pB", "pC"]].max(axis=1); V["place"] = V.fips.map(F.county) + ", " + V.fips.map(F.state); V["out"] = V.peak * V.cust; c = ["day", "place", "p", "pA", "pB", "pC", "pE", "pwx", "now", "peak", "out", "g_c", "g_x", "w_x", "ice", "sn"]; V = V[V.now < QUIET]
        for n, X in dict(won=V[V.y == 1].assign(s=lambda x: x.p - x.best).sort_values("s", ascending=False), false_alarms=V[(V.y == 0) & (V.peak < LEV[l] / 2)].sort_values("p", ascending=False), not_seen=V[(V.y == 1) & (V.p < .02)].sort_values("out", ascending=False)).items():
            K, seen = [], []
            for r in X.head(4000).itertuples():
                if all(abs((r.day - a).days) > 3 for a, _ in seen): K.append(r.Index); seen.append((r.day, 0))
                if len(K) == 12: break
            j[n] = json.loads(X.loc[K, c].assign(day=lambda x: x.day.astype(str)).round(4).to_json(orient="records"))
    R = pd.read_parquet(MOD / "held_1.parquet"); J["public_model_definition"] = dict(all=table(R, np.ones(len(R), bool), ["A", "E", "g", "ours"]), clean_day_before=table(R, (R.today < .01).values, ["A", "E", "g", "ours"]), published=dict(all=dict(brier_gain=21.3, auc=.825, ap=.445, base=6.79), clean_day_before=dict(brier_gain=10.0, auc=.794, ap=.275, base=5.4), note="public model: weather that really happened, its own county-day list and usual rate"))
    (OUT / "result.json").write_text(json.dumps(J, indent=1), encoding="utf-8"); return J


def spikes():
    """After the look, a check the plan did not have: events must last an hour (four readings) and must not be a jump that appears and vanishes at once (up fivefold or more and back down within three hours)."""
    from .outagedata import fips, zone
    from .outagetab import customers
    F = fips(); N = customers(F); off = zone(F); S = {}
    for l in (5, 20):
        L = []
        for y in (2024, 2025):
            G = np.load(D / f"grid/{y}.npy", mmap_mode="r"); X = np.load(D / f"grid/{y + 1}.npy", mmap_mode="r")[:, :96] if (D / f"grid/{y + 1}.npy").exists() else np.full((len(F), 96), -1, "int32"); nd = G.shape[1] // 96
            for c in range(len(F)):
                v = np.maximum(np.r_[G[c], X[c]], 0) / N[c]; h = v >= LEV[l]
                if not h.any(): continue
                e = np.flatnonzero(np.diff(np.r_[False, h, False].astype("int8"))); ok = h.copy()
                for a, b in zip(e[::2], e[1::2]):
                    if b - a <= 12 and v[a:b].max() >= 5 * max(v[max(0, a - 1)], v[min(len(v) - 1, b)]) : ok[a:b] = False
                o = 4 * int(off[c]); n4, g4 = h[o:o + 96 * nd].reshape(nd, 96).sum(1), ok[o:o + 96 * nd].reshape(nd, 96).sum(1); i = np.flatnonzero(n4); L.append(pd.DataFrame(dict(fips=F.fips[c], day=pd.Timestamp(f"{y}-01-01") + pd.to_timedelta(i, "D"), long=n4[i] >= 4, clean=g4[i] >= 4)))
        R = pd.read_parquet(MOD / f"held_{l}.parquet", columns=["fips", "day", "y", "now", "A", "B", "C", "E", "wx", "ours"]); R = R.merge(pd.concat(L), on=["fips", "day"], how="left"); q = (R.now < QUIET).values; S[l] = dict(events=int(R.y.sum()))
        for n in ("long", "clean"):
            k = (R.y == 0) | R[n].eq(True); T = R[k]; S[l][n] = dict(events=int(T.y.sum()), all=table(T, np.ones(len(T), bool), ["A", "B", "C", "E", "wx", "ours"]), quiet=table(T, q[k.values], ["A", "B", "C", "E", "wx", "ours"]), gaps_quiet={x: gap(T, x, q[k.values], 500) for x in "ABC"})
            print(l, n, "events kept", S[l][n]["events"], "of", S[l]["events"], {w: {a: round(b["brier_gain"], 2) for a, b in S[l][n][w].items() if isinstance(b, dict)} for w in ("all", "quiet")}, {a: [tuple(round(z, 1) for z in t) for t in b] for a, b in S[l][n]["gaps_quiet"].items()}, flush=True)
    (OUT / "spikes.json").write_text(json.dumps(S, indent=1), encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "cv": cv(tuple(map(int, a)) or (5, 20, 1))
    if sys.argv[1] == "placebo": cv(tuple(map(int, a)) or (5, 20), fake=True, tag="fake_")
    if sys.argv[1] == "report": report()
    if sys.argv[1] == "spikes": spikes()
    if sys.argv[1] == "final": [held(l) for l in (5, 20, 1)]; [held(l, True) for l in (5, 20)]
