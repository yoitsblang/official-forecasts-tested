"""Part AO: the National Weather Service's river forecasts at 144 rivers, 12 per forecast center, against ours (research/LESSONS_PLAN.md; Claude, 2026-12-22).

python -m augur.rivers gauges | fetch | table | run        Archive: Iowa State's copy of the official HML river messages. One request at a time."""
from __future__ import annotations
import http.client
import io, json, sys, time, urllib.error, urllib.request as U
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "misses/rivers"; OUT = Path(__file__).resolve().parent.parent / "research/rivers.json"; H = {"User-Agent": "ResearchClient/1.0"}; YEARS = range(2026, 2021, -1); LEADS = (24, 48, 72)
RFC = "ABRFC CBRFC CNRFC LMRFC MARFC MBRFC NCRFC NERFC NWRFC OHRFC SERFC WGRFC".split()


def get(u, tries=6, wait=20):
    for k in range(tries):
        try: return U.urlopen(U.Request(u, headers=H), timeout=240).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): raise
        except (TimeoutError, OSError, http.client.HTTPException): pass      # HTTPException: the site hung up in the middle of a reply
        time.sleep(wait * (k + 1))
    return None


def gauges():
    """Every gauge with a forecast in force on 2026-12-22, then 12 per center by seed. Chosen before any forecast is read."""
    G = {}
    for x in range(-125, -66, 10):
        for y in (24, 33, 41):
            r = get(f"https://api.water.noaa.gov/nwps/v1/gauges?bbox.xmin={x}&bbox.ymin={y}&bbox.xmax={x + 10}&bbox.ymax={y + 9 if y < 41 else 50}&srid=EPSG_4326"); g = json.loads(r)["gauges"] if r else []; print(x, y, len(g), flush=True); time.sleep(12)
            for z in g: G[z["lid"]] = z
    F = [dict(lid=g["lid"], name=g["name"], rfc=g["rfc"]["abbreviation"], state=g["state"]["abbreviation"], lat=g["latitude"], lon=g["longitude"]) for g in G.values() if g["pedts"].get("forecast") and g["status"]["forecast"]["floodCategory"] != "fcst_not_current" and g["status"]["forecast"]["primary"] > -900 and g["status"]["forecast"]["primaryUnit"] == "ft"]; F.sort(key=lambda g: g["lid"]); r = np.random.default_rng(20261222); P = []
    for c in RFC: z = [g for g in F if g["rfc"] == c]; k = r.permutation(len(z)); P += [dict(z[i], order=n) for n, i in enumerate(k[:24])]; print(c, len(z), "with a forecast", flush=True)      # 12 main, 12 in reserve in a fixed order
    (D / "pick.json").write_text(json.dumps(P)); print(len(F), len(P))


def fetch(k=0, n=1):
    mine = RFC[int(k)::int(n)]; P = [g for g in json.loads((D / "pick.json").read_text()) if g["rfc"] in mine]; (D / "raw").mkdir(exist_ok=True); t0 = time.time(); have = {c: 0 for c in RFC}
    for g in sorted(P, key=lambda g: g["order"]):      # a gauge counts when it has at least 200 forecast messages a year; else the next in the fixed order takes its place
        if have[g["rfc"]] >= 12: continue
        ok = True
        for y in YEARS:
            for kind in ("forecasts", "obs"):
                o = D / f"raw/{g['lid']}_{kind}_{y}.parquet"
                if o.exists() or not ok: continue
                b = get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/hml.py?station={g['lid']}&kind={kind}&sts={y}-01-01T00:00Z&ets={y + 1}-01-01T00:00Z&tz=UTC"); time.sleep(2.5)
                try: x = pd.read_csv(io.BytesIO(b or b""), low_memory=False)
                except pd.errors.EmptyDataError: x = pd.DataFrame()
                if kind == "forecasts":
                    n = x["issued[UTC]"].nunique() if len(x) else 0
                    if y == 2026 and n < 200: ok = False; print(g["lid"], g["rfc"], "too few messages", n, flush=True)
                    if len(x): x = x.iloc[:, [1, 2, 3, 4, 6, 7, 8]].set_axis(["iss", "nm", "un", "nm2", "val", "v", "v2"], axis=1); x = x[(pd.to_datetime(x.val) - pd.to_datetime(x.iss)) <= pd.Timedelta(hours=100)]
                elif len(x):
                    t = pd.to_datetime(x["valid[UTC]"]); c = [k for k in x.columns if k.startswith("Stage")] or [k for k in x.columns if k.endswith("[ft]")] or list(x.columns[2:3]); x = pd.DataFrame(dict(t=t, v=pd.to_numeric(x[c[0]], errors="coerce"))); x = x[x.t.dt.minute == 0]
                x.astype({k: str for k in x.columns if x[k].dtype == object}).to_parquet(o)
        if ok: have[g["rfc"]] += 1; print(f"{time.time() - t0:5.0f}s {g['lid']} {g['rfc']} {g['name'][:50]} total {sum(have.values())}", flush=True)
    print("done", have, flush=True)


def one(g, hold=0):
    """One gauge: the first message of each day issued from 12Z on, what it said 24, 48 and 72 hours ahead, and everything readable an hour before it went out."""
    F = [pd.read_parquet(p) for p in sorted((D / "raw").glob(f"{g['lid']}_forecasts_*.parquet"))]; O = [pd.read_parquet(p) for p in sorted((D / "raw").glob(f"{g['lid']}_obs_*.parquet"))]; F, O = pd.concat([f for f in F if len(f)]), pd.concat([o for o in O if len(o)]); F = F[F.un == "ft"]; F["iss"], F["val"], F["v"] = pd.to_datetime(F.iss), pd.to_datetime(F.val), pd.to_numeric(F.v, errors="coerce"); F = F[(F.v > -900) & (F.iss.dt.hour >= 12)].drop_duplicates(["iss", "val"], keep="last"); F["day"] = F.iss.dt.normalize(); F = F[F.iss == F.groupby("day").iss.transform("min")]
    o = O[O.v > -900].drop_duplicates("t").set_index("t").v.sort_index(); o = o.reindex(pd.date_range(o.index[0].floor("h"), o.index[-1], freq="h")); med = o.rolling(24, min_periods=6).median(); o = o.where((o - med).abs() < 12); truth = o.interpolate(limit=2); o = truth if not hold else o.ffill(limit=6); s = (o - o.shift(24)).abs().rolling(24 * 365, min_periods=24 * 60).mean().shift(1).clip(lower=.03); yr = o.rolling(24 * 365, min_periods=24 * 60); ym, y9 = yr.median().shift(1), yr.quantile(.95).shift(1); R = []
    for iss, z in F.groupby("iss"):
        t0 = (iss - pd.Timedelta(hours=1 + hold)).floor("h"); z = z.sort_values("val"); x = (z.val - iss) / pd.Timedelta(hours=1); x, v = x.values.astype(float), z.v.values
        if t0 not in o.index or not np.isfinite(s.get(t0, np.nan)) or len(x) < 5 or x[-1] < 24 or x[0] > 13: continue
        at = lambda h: float(np.interp(h, x, v)); k, n0 = s[t0], o.get(t0, np.nan); back = {f"o{h}": (n0 - o.get(t0 - pd.Timedelta(hours=h), np.nan)) / k for h in (3, 6, 12, 24, 48, 72, 168)}
        for L in LEADS:
            if x[-1] < L - 3: continue
            T = (iss + pd.Timedelta(hours=L)).floor("h"); h = (T - iss) / pd.Timedelta(hours=1); R.append(dict(lid=g["lid"], rfc=g["rfc"], iss=iss, val=T, L=L, f=at(h), a=truth.get(T, np.nan), now=n0, k=k, gap=(n0 - v[0]) / k, first=x[0], rise=(at(h) - n0) / k, r24=(at(24) - at(max(x[0], 0))) / k, top=(v.max() - n0) / k, bot=(v.min() - n0) / k, lev=(n0 - ym.get(t0, np.nan)) / k, flood=(n0 - y9.get(t0, np.nan)) / k, hour=iss.hour + iss.minute / 60, doy=iss.dayofyear, **back))
    T = pd.DataFrame(R)
    if not len(T): return T
    T["e"] = (T.a - T.f) / T.k; out = []
    for L, z in T.groupby("L"):      # misses of earlier messages, only once their hour had passed before this message
        z = z.sort_values("iss").reset_index(drop=True); e = z.set_index("val").e.dropna(); e = e[~e.index.duplicated()].sort_index(); c = e.index.values; n = np.searchsorted(c, (z.iss - pd.Timedelta(hours=2 + hold)).values, side="right"); E = e.values; f = lambda w, fn: np.array([fn(E[max(0, i - w):i]) if i > 0 else np.nan for i in n]); z["e1"] = f(1, np.mean); z["e3"] = f(3, np.mean); z["e10"] = f(10, np.mean); z["e30"] = f(30, np.median); z["e90"] = f(90, np.median); z["a10"] = f(10, lambda q: np.mean(np.abs(q))); z["nmsg"] = n; pf = z.f.shift(1).where(z.iss.diff() <= pd.Timedelta(hours=30)); z["rev"] = (z.f - pf) / z.k; out.append(z)
    return pd.concat(out)


FE = "gap first rise r24 top bot lev flood hour doy L o3 o6 o12 o24 o48 o72 o168 e1 e3 e10 e30 e90 a10 rev lat lon code".split()


def table(hold=0):
    hold = int(hold); P = json.loads((D / "pick.json").read_text()); Z = []
    for g in P:
        if len(list((D / "raw").glob(f"{g['lid']}_obs_*.parquet"))) < len(list(YEARS)): continue
        try: z = one(g, hold)
        except (ValueError, KeyError) as e: print(g["lid"], "skipped", repr(e)[:90]); continue
        if len(z) and z.e.notna().sum() >= 600: Z.append(z.assign(lat=g["lat"], lon=g["lon"], name=g["name"])); print(g["lid"], g["rfc"], len(z), round(float((z.a - z.f).abs().mean()), 3), flush=True)
    T = pd.concat(Z, ignore_index=True); T["code"] = T.rfc.map({c: i for i, c in enumerate(RFC)}); T.to_parquet(D / f"table{hold or ''}.parquet"); print(T.shape, T.lid.nunique(), T.groupby("rfc").lid.nunique().to_dict())


def run(hold=0):
    """hold: attack, every reading and every earlier miss held back that many hours more."""
    hold = int(hold); import lightgbm as lgb
    from sklearn.linear_model import Ridge
    from .referee import blocks
    T = pd.read_parquet(D / f"table{hold or ''}.parquet"); T = T[T.e.notna()].reset_index(drop=True); T["y"] = T.e.clip(-20, 20); K = ["gap", "e1", "e3", "e10", "e30"]; B = dict(num_leaves=31, learning_rate=.04, min_child_samples=200, subsample=.7, subsample_freq=1, colsample_bytree=.7, reg_lambda=5, n_jobs=2, verbose=-1, seed=7); Q = []
    for s in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        tr = ((T.val < s) & (T.nmsg >= 5)).values; te = ((T.iss >= s) & (T.iss < s + pd.DateOffset(months=6))).values; q = T.loc[te, ["lid", "rfc", "iss", "val", "L", "f", "a", "k", "now", "flood", "name"]].copy()
        for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=250)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=250))): q[k] = q.f + q.k * lgb.LGBMRegressor(**o, **B).fit(T.loc[tr, FE], T.y[tr]).predict(T.loc[te, FE])
        q["line"] = q.f
        for (g, L), i in T[tr].groupby(["lid", "L"]).groups.items():
            j = te & (T.lid == g).values & (T.L == L).values
            if len(i) >= 60 and j.any(): m = Ridge(20, fit_intercept=False).fit(T.loc[i, K].fillna(0), T.y[i].clip(-5, 5)); q.loc[T.index[j], "line"] = T.f[j] + T.k[j] * m.predict(T.loc[j, K].fillna(0))
        Q.append(q); print(s.date(), int(tr.sum()), int(te.sum()), flush=True)
    Q = pd.concat(Q).reset_index(drop=True); Q.to_parquet(D / f"scored{hold or ''}.parquet"); score(Q, OUT if not hold else OUT.with_name(f"rivers_hold{hold}.json"))


def score(Q, out=OUT):
    from .referee import blocks
    sc = (Q.f - Q.a).abs().groupby([Q.lid, Q.L]).transform("mean").clip(lower=.01); wk = ((Q.iss - pd.Timestamp("2024-01-01")).dt.days // 7).values; M = {k: ((Q[k] - Q.a).abs() / sc).values for k in ("mid", "f", "line")}; b = lambda x, o, i: blocks(M[x][i], M[o][i], wk[i]); al = np.ones(len(Q), bool); R = dict(n=len(Q), rivers=int(Q.lid.nunique()), days=int(Q.iss.dt.normalize().nunique()), vs_official=b("mid", "f", al), vs_line=b("mid", "line", al), line_vs_official=b("line", "f", al), inside=round(float(((Q.a >= np.minimum(Q.lo, Q.mid)) & (Q.a <= np.maximum(Q.hi, Q.mid))).mean()), 4), official_ft=round(float((Q.f - Q.a).abs().mean()), 3), our_ft=round(float((Q.mid - Q.a).abs().mean()), 3)); R["by_lead"] = {int(L): b("mid", "f", (Q.L == L).values) for L in LEADS}; R["by_center"] = {c: b("mid", "f", (Q.rfc == c).values) for c in sorted(Q.rfc.unique())}; h = (Q.flood > 0).values; R["high_water"] = dict(n=int(h.sum()), vs_official=b("mid", "f", h), vs_line=b("mid", "line", h)); r = ((Q.a - Q.now) / Q.k > 3).values; R["fast_rises"] = dict(n=int(r.sum()), vs_official=b("mid", "f", r)); G = pd.DataFrame(dict(l=Q.lid, u=M["mid"], o=M["f"], n=M["line"])).groupby("l").mean(); R["rivers_better"], R["rivers_better_than_line"] = int((G.u < G.o).sum()), int((G.u < G.n).sum()); R["pass"] = bool(R["vs_official"][1] > 0 and R["vs_line"][1] > 0 and R["rivers_better"] >= .75 * R["rivers"]); out.write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=1))


def attack(hold=0):
    """No new fit: the same scored forecasts with groups of gauges left out."""
    from .referee import blocks
    hold = int(hold); Q = pd.read_parquet(D / f"scored{hold or ''}.parquet"); Q["o"], Q["u"], Q["n"] = (Q.f - Q.a).abs(), (Q.mid - Q.a).abs(), (Q.line - Q.a).abs(); sc = Q.o.groupby([Q.lid, Q.L]).transform("mean").clip(lower=.01); wk = ((Q.iss - pd.Timestamp("2024-01-01")).dt.days // 7).values; g = Q.groupby("lid").agg(o=("o", "mean"), u=("u", "mean"), n=("n", "mean"), name=("name", "first"), e=("a", "mean"), f=("f", "mean")); gain = 1 - g.u / g.o; lean = (g.e - g.f).abs() / g.o; sea = g.name.str.contains("MLLW|MHHW|Mallard"); off = lean > .5; easy = gain.rank(ascending=False) <= round(len(g) / 10)
    def res(k): i = Q.lid.isin(k[k].index).values; z = g[k]; return dict(rivers=int(k.sum()), n=int(i.sum()), vs_official=blocks((Q.u / sc).values[i], (Q.o / sc).values[i], wk[i]), vs_line=blocks((Q.u / sc).values[i], (Q.n / sc).values[i], wk[i]), better=int((z.u < z.o).sum()), typical_ft=[round(float(z.o.median()), 3), round(float(z.u.median()), 3)], mean_ft=[round(float(Q.o[i].mean()), 3), round(float(Q.u[i].mean()), 3)])
    R = dict(all=res(~sea | sea), without_easiest_tenth=res(~easy), without_sea_and_lean=res(~sea & ~off), sea=int(sea.sum()), lean_over_half=g.name[off & ~sea].tolist()); OUT.with_name(f"rivers_attack{hold or ''}.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R, indent=0))


if __name__ == "__main__":
    dict(gauges=gauges, fetch=fetch, table=table, run=run, attack=attack)[sys.argv[1]](*sys.argv[2:])
