"""River levels 1 to 3 days ahead at 116 US rivers, sealed next to the Weather Service's own forecast before the hour comes (Part AO live; Claude, 2026-12-22).

python -m augur.rivercall refresh | fit | call | score       Best run in the afternoon, after the day's forecasts (issued about 14 to 16 UTC) are out.
Engine, inputs and settings are the tested ones (augur/rivers.py). A gauge is called at most once a day; an hour that has begun is never sealed."""
from __future__ import annotations
import hashlib, io, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from . import rivers as R

W = R.D / "live"; BOOK = Path(__file__).resolve().parent.parent / "ledger/rivercalls"; now = lambda: pd.Timestamp.now("UTC").tz_localize(None)


def fair():
    Q = pd.read_parquet(R.D / "scored.parquet", columns=["lid", "f", "a", "name"]); g = Q.assign(o=(Q.f - Q.a).abs()).groupby("lid").agg(o=("o", "mean"), a=("a", "mean"), f=("f", "mean"), name=("name", "first")); return [l for l, z in g.iterrows() if abs(z.a - z.f) / z.o <= .5 and not any(w in z["name"] for w in ("MLLW", "MHHW", "Mallard"))]


def refresh(days=14):
    """The last two weeks of messages and readings, laid over the stored years; stored years are linked, never changed."""
    (W / "raw").mkdir(parents=True, exist_ok=True); s, e = f"{now() - pd.Timedelta(days=int(days)):%Y-%m-%d}T00:00Z", f"{now() + pd.Timedelta(days=1):%Y-%m-%d}T00:00Z"; n = 0
    for l in fair():
        for k in ("forecasts", "obs"):
            for p in (R.D / "raw").glob(f"{l}_{k}_*.parquet"):
                q = W / "raw" / p.name
                if not q.exists(): os.link(p, q)
            o = W / "raw" / f"{l}_{k}_live.parquet"
            if o.exists() and time.time() - o.stat().st_mtime < 3 * 3600: continue
            b = R.get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/hml.py?station={l}&kind={k}&sts={s}&ets={e}&tz=UTC", tries=2); time.sleep(1.5)
            try: x = pd.read_csv(io.BytesIO(b or b""), low_memory=False)
            except pd.errors.EmptyDataError: continue
            if not len(x): continue
            if k == "forecasts": x = x.iloc[:, [1, 2, 3, 4, 6, 7, 8]].set_axis(["iss", "nm", "un", "nm2", "val", "v", "v2"], axis=1); x = x[(pd.to_datetime(x.val) - pd.to_datetime(x.iss)) <= pd.Timedelta(hours=100)]
            else: t = pd.to_datetime(x["valid[UTC]"]); c = [z for z in x.columns if z.startswith("Stage")] or [z for z in x.columns if z.endswith("[ft]")] or list(x.columns[2:3]); x = pd.DataFrame(dict(t=t, v=pd.to_numeric(x[c[0]], errors="coerce"))); x = x[x.t.dt.minute == 0]
            x = x.astype({c: str for c in x.columns if x[c].dtype == object})
            if o.exists(): x = pd.concat([pd.read_parquet(o), x]).drop_duplicates()
            x.to_parquet(o); n += 1
    print("refreshed", n, flush=True)


def fit():
    import joblib, lightgbm as lgb
    p = R.D / f"rivercall_{now():%Y-%m}.joblib"
    if p.exists(): return joblib.load(p)
    T = pd.read_parquet(R.D / "table.parquet"); T = T[T.e.notna() & (T.nmsg >= 5)].reset_index(drop=True); y = T.e.clip(-20, 20); B = dict(num_leaves=31, learning_rate=.04, min_child_samples=200, subsample=.7, subsample_freq=1, colsample_bytree=.7, reg_lambda=5, n_jobs=2, verbose=-1, seed=7)
    M = {k: lgb.LGBMRegressor(**o, **B).fit(T[R.FE], y) for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=250)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=250)))}; joblib.dump(dict(m=M, upto=str(T.val.max())), p); return dict(m=M, upto=str(T.val.max()))


def rows(M, since):
    fa = fair(); keep, R.D = R.D, W; P = {g["lid"]: g for g in json.loads((keep / "pick.json").read_text())}; L = []
    try:
        for l in fa:
            try: z = R.one(P[l])
            except (ValueError, KeyError) as e: print(l, repr(e)[:60]); continue
            z = z[z.iss >= since] if len(z) else z
            if not len(z): continue
            F = pd.read_parquet(W / "raw" / f"{l}_forecasts_live.parquet"); F["iss"], F["val"], F["v"] = pd.to_datetime(F.iss), pd.to_datetime(F.val), pd.to_numeric(F.v, errors="coerce"); g = F[F.iss == F.iss.max()].sort_values("val"); t = (z.val - pd.Timestamp("2026-01-01")) / pd.Timedelta(hours=1); x = (g.val - pd.Timestamp("2026-01-01")) / pd.Timedelta(hours=1)
            L.append(z.assign(lat=P[l]["lat"], lon=P[l]["lon"], name=P[l]["name"], newest=np.interp(t, x, g.v, left=np.nan, right=np.nan) if len(g) > 1 else np.nan, newest_iss=str(F.iss.max())))
    finally: R.D = keep
    T = pd.concat(L, ignore_index=True); T["code"] = T.rfc.map({c: i for i, c in enumerate(R.RFC)})
    for k, m in M["m"].items(): T[k] = T.f + T.k * m.predict(T[R.FE])
    return T


def call():
    M = fit(); t = now(); T = rows(M, t - pd.Timedelta(hours=26)); T = T[T.iss == T.groupby("lid").iss.transform("max")]; done = {(r["lid"], r["val"]) for p in BOOK.glob("*.json") for r in json.loads(p.read_text())["rows"]}; T = T[(T.val > t + pd.Timedelta(hours=3)) & T.mid.notna()]; T = T[[(l, str(v)) not in done for l, v in zip(T.lid, T.val)]]
    if T.empty: print("nothing new to seal"); return
    T["lo"], T["hi"] = np.minimum(T.lo, T.mid), np.maximum(T.hi, T.mid); q = T[["lid", "name", "rfc", "iss", "val", "L", "now", "k", "f", "newest", "newest_iss", "mid", "lo", "hi", "flood"]].copy(); q["iss"], q["val"] = q.iss.astype(str), q.val.astype(str); r = json.loads(q.round(3).to_json(orient="records")); j = dict(sealed_utc=str(now())[:19], model_upto=M["upto"], sha256=hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest(), rows=r); BOOK.mkdir(parents=True, exist_ok=True); p = BOOK / f"{now():%Y-%m-%dT%H%M}.json"; p.write_text(json.dumps(j)); print("sealed", len(r), "forecasts at", q.lid.nunique(), "rivers", p.name, j["sha256"][:12])


def score():
    L = []
    for p in sorted(BOOK.glob("*.json")): j = json.loads(p.read_text()); assert hashlib.sha256(json.dumps(j["rows"], sort_keys=True).encode()).hexdigest() == j["sha256"], f"{p.name} was changed after sealing"; L.append(pd.DataFrame(j["rows"]))
    if not L: print("nothing sealed yet"); return None
    T = pd.concat(L); T["val"] = pd.to_datetime(T.val); T = T[T.val < now() - pd.Timedelta(hours=2)]; A = []
    for l in T.lid.unique(): o = pd.read_parquet(W / "raw" / f"{l}_obs_live.parquet"); o["t"] = pd.to_datetime(o.t); o = o[o.v > -900].drop_duplicates("t").set_index("t").v.sort_index(); A.append(o.reindex(pd.date_range(o.index[0], o.index[-1], freq="h")).interpolate(limit=2).rename("a").rename_axis("val").reset_index().assign(lid=l))
    if T.empty: print("sealed, but none of it is due yet"); return None
    T = T.merge(pd.concat(A), on=["lid", "val"]).dropna(subset=["a"]); T["off"] = T.newest.fillna(T.f); return T


if __name__ == "__main__":
    f = sys.argv[1]; x = globals()[f](*sys.argv[2:])
    if f == "score" and x is not None: e = lambda k: ((x[k] - x.a).abs() / x.k); print(dict(n=len(x), rivers=int(x.lid.nunique()), closer=round(float(1 - e("mid").sum() / e("off").sum()), 3), than_message_used=round(float(1 - e("mid").sum() / e("f").sum()), 3), inside=round(float(((x.a >= x.lo) & (x.a <= x.hi)).mean()), 3)))
