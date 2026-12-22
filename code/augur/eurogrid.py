"""Part AJ: tomorrow's electricity demand against Europe's national grid operators' own forecasts (research/LESSONS_PLAN.md; Claude, 2026-12-22).   python -m augur.eurogrid

Inputs: only the operators' forecasts for the day and before, and demand up to the end of the day before yesterday. No weather."""
import json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, lightgbm as lgb
from .referee import blocks

P = DATA / "misses/opsd"; OUT = Path(__file__).resolve().parent.parent / "research/eurogrid.json"
NEW = "AT BG CH CZ DK EE ES FI GR HR HU IE IT LT LU LV ME NL NO PL PT RO RS SE SI SK".split(); SEEN = ["DE", "FR", "GB_UKM", "BE"]; BASE = dict(num_leaves=63, learning_rate=.05, min_child_samples=400, subsample=.7, subsample_freq=1, colsample_bytree=.7, n_jobs=2, verbose=-1, seed=7)


def table():
    x = pd.read_parquet(P / "load.parquet"); x.index = x.index.tz_convert("UTC").tz_localize(None) + pd.Timedelta(hours=1); days = pd.date_range("2015-01-01", "2020-09-30"); x = x.reindex(pd.date_range(days[0], periods=24 * len(days), freq="h")); return panel({c: [x[f"{c}_load_{k}_entsoe_transparency"].values.reshape(len(days), 24).astype("float64") for k in ("actual", "forecast")] for c in NEW + SEEN}, days)


def panel(V, days, hold=0):
    """V: unit -> (demand, official forecast), each days x 24 local hours. Everything on a row was known by the end of the day before yesterday, except the official forecasts. hold: an attack, demand and misses are only seen this many days later still."""
    R, E2 = [], {}; U = list(V)
    for c in U:
        a, f = (z.copy() for z in V[c]); a[a <= 0], f[f <= 0] = np.nan, np.nan
        m = pd.Series(np.nanmean(a, 1)).rolling(365, min_periods=28).mean().shift(2).values[:, None]; e = (a - f) / m; roll = lambda z, n, k=2: pd.DataFrame(z).rolling(n, min_periods=max(1, n // 4)).mean().shift(k).values; lag = lambda z, k: pd.DataFrame(z).shift(k).values; true_a = a; e, a = (lag(e, hold), lag(a, hold)) if hold else (e, a); day = np.repeat(np.nanmean(e, 1)[:, None], 24, 1); fd = np.repeat(np.nanmean(f, 1)[:, None], 24, 1)
        wk = np.nanmean([lag(e, k) for k in (7, 14, 21, 28)], 0); E2[c] = lag(day, 2)
        d = dict(fr=f / m, shape=f / fd, step=(f - lag(f, 1)) / m, step7=(f - lag(f, 7)) / m, e2=lag(e, 2), e3=lag(e, 3), e7=lag(e, 7), m7=roll(e, 7), m28=roll(e, 28), med28=pd.DataFrame(e).rolling(28, min_periods=7).median().shift(2).values, wk=wk, day2=lag(day, 2), day3=roll(day, 3), day7=roll(day, 7), day28=roll(day, 28), sd28=pd.DataFrame(e).rolling(28, min_periods=7).std().shift(2).values, a2=(lag(a, 2) - f) / m, a7=(lag(a, 7) - f) / m, a14=(lag(a, 14) - f) / m, own=((lag(a, 7) * lag(fd, 2) ** 0 + np.nan_to_num(lag(np.repeat(np.nanmean(a, 1)[:, None], 24, 1), 2) - lag(np.repeat(np.nanmean(a, 1)[:, None], 24, 1), 9))) - f) / m)
        q = pd.DataFrame({k: v.ravel().astype("float32") for k, v in d.items()}); q["c"] = c; q["d"] = np.repeat(days, 24); q["h"] = np.tile(np.arange(24), len(days)); q["a"], q["f"], q["m"] = true_a.ravel(), f.ravel(), np.repeat(m, 24, 1).ravel(); R.append(q)
    T = pd.concat(R, ignore_index=True); B = np.nanmean(np.stack([E2[c] for c in U]), 0).ravel(); T["all2"] = np.tile(B, len(U)).astype("float32"); T["dow"], T["mon"], T["code"] = T.d.dt.dayofweek, T.d.dt.month, T.c.map({c: i for i, c in enumerate(U)}); T["e"] = (T.a - T.f) / T.m; return T[T.e.notna() & T.e2.notna() & (T.d >= days[0] + pd.Timedelta(days=59))].reset_index(drop=True)


FE = "fr shape step step7 e2 e3 e7 m7 m28 med28 wk day2 day3 day7 day28 sd28 a2 a7 a14 own all2 h dow mon".split()


def main():
    Q = walk(table(), pd.date_range("2016-07-01", "2020-07-01", freq="6MS")); Q.to_parquet(P / "scored.parquet"); score(Q)


def walk(T, starts, months=6, cap=None, drop=1):
    T["lean"] = (T.f + T.med28.fillna(0) * T.m).clip(lower=0); print(len(T), T.c.nunique(), flush=True); T.loc[T.e.abs() > drop, "e"] = np.nan; T = T[T.e.notna()].reset_index(drop=True); L = []
    for s in starts:
        tr = (T.d < s - pd.Timedelta(days=2)).values; te = ((T.d >= s) & (T.d < s + pd.DateOffset(months=months))).values; X = T[FE + ["code"]].copy(); X["code"] = X.code.astype("category")
        if cap and tr.sum() > cap: tr = tr & (np.random.default_rng(7).random(len(T)) < cap / tr.sum())
        q = T.loc[te, ["c", "d", "h", "a", "f", "m", "lean"]].copy()
        for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=300)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=300))): q[k] = q.f + q.m * lgb.LGBMRegressor(**o, **BASE).fit(X[tr], T.e[tr]).predict(X[te])
        L.append(q); print(s.date(), int(tr.sum()), int(te.sum()), flush=True)
    return pd.concat(L)


def score(Q, NEW=NEW, SEEN=SEEN, OUT=OUT, need=20, first=2016, last=2020):
    Q = Q.reset_index(drop=True); sc = (Q.f - Q.a).abs().groupby(Q.c).transform("mean"); wk = ((Q.d - pd.Timestamp("2016-01-04")).dt.days // 7).values; M = {k: ((Q[k] - Q.a).abs() / sc).values for k in ("mid", "f", "lean")}; D = pd.DataFrame(dict(c=Q.c, d=Q.d, o=M["f"], u=M["mid"])).groupby(["c", "d"]).mean().unstack(0); g = (D["o"] - D["u"]).rolling(182, min_periods=28).mean().shift(2) > 0; on = g.stack().rename("on"); Q["on"] = pd.MultiIndex.from_frame(Q[["d", "c"]]).map(on).fillna(False).astype(bool); M["gated"] = np.where(Q.on, M["mid"], M["f"]); R = {}
    for nm, S in (("new", NEW), ("seen", SEEN)):
        if not S: continue
        i = Q.c.isin(S).values; R[nm] = dict(n=int(i.sum()), days=int(Q.d[i].nunique()), vs_official=blocks(M["mid"][i], M["f"][i], wk[i]), vs_lean=blocks(M["mid"][i], M["lean"][i], wk[i]), lean_vs_official=blocks(M["lean"][i], M["f"][i], wk[i]), gated_vs_official=blocks(M["gated"][i], M["f"][i], wk[i]), by_year={int(y): blocks(M["mid"][i & (Q.d.dt.year == y).values], M["f"][i & (Q.d.dt.year == y).values], wk[i & (Q.d.dt.year == y).values]) for y in range(first, last + 1)}, inside=round(float(((Q.a >= np.minimum(Q.lo, Q.mid)) & (Q.a <= np.maximum(Q.hi, Q.mid)))[i].mean()), 4))
    R["countries"] = {c: dict(vs_official=blocks(M["mid"][i], M["f"][i], wk[i]), vs_lean=blocks(M["mid"][i], M["lean"][i], wk[i]), gated=blocks(M["gated"][i], M["f"][i], wk[i]), official_pct=round(float((Q.f - Q.a).abs()[i].sum() / Q.a[i].sum()), 4), ours_pct=round(float((Q.mid - Q.a).abs()[i].sum() / Q.a[i].sum()), 4), lean=round(float((Q.a - Q.f)[i].sum() / Q.a[i].sum()), 4)) for c in NEW + SEEN for i in [(Q.c == c).values]}
    n = R["new"]; w = [c for c in NEW if R["countries"][c]["vs_official"][0] > 0]; n["better_in"] = len(w); n["clearly_better"] = sum(R["countries"][c]["vs_official"][1] > 0 for c in NEW); n["clearly_worse"] = [c for c in NEW if R["countries"][c]["vs_official"][2] < 0]; n["gated_clearly_worse"] = [c for c in NEW if R["countries"][c]["gated"][2] < 0]; n["better_than_lean_in"] = sum(R["countries"][c]["vs_lean"][0] > 0 for c in NEW); n["pass"] = bool(n["vs_official"][1] > 0 and n["vs_lean"][1] > 0 and n["better_in"] >= need); OUT.write_text(json.dumps(R, indent=1)); print(json.dumps(R["new"])); print(json.dumps(R.get("seen"))); print(*[(c, *v.values()) for c, v in R["countries"].items()], sep="\n")


if __name__ == "__main__":
    main()
