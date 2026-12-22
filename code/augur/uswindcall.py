"""Tomorrow's sun (New York's roofs in 11 zones, the Southwest) and the Southwest's wind and sun up to three days ahead, sealed beside the operators' own forecasts (Part AZ live; Claude, 2026-12-22).

python -m augur.uswindcall refresh | call | score        In the tests solar was a clear win, wind a tie; both are sealed, so the live record can say it again."""
from __future__ import annotations
import hashlib, json, sys, time, zipfile
from email.utils import parsedate_to_datetime
from pathlib import Path
import numpy as np, pandas as pd, requests
from . import eurogrid as E, uswind as W

BASE = W.D; LV = BASE / "live"; TMP, NOW = LV / "tmp", LV / "now"; BOOK = Path(__file__).resolve().parent.parent / "ledger/ussuncalls"; et = lambda: pd.Timestamp.now("America/New_York").tz_localize(None)


def get(u, **k):
    try: r = requests.get(u, headers=W.H, timeout=120, **k); time.sleep(.5); return r if r.status_code == 200 and r.content else None
    except requests.RequestException: return None


def refresh(back=9):
    """The last days of forecasts and output only, laid over the stored archive."""
    t = et().normalize(); [p.mkdir(parents=True, exist_ok=True) for p in (TMP, NOW)]; [p.unlink() for p in TMP.glob("*")]
    with zipfile.ZipFile(TMP / "nyf_live.zip", "w") as zf, zipfile.ZipFile(TMP / "nya_live.zip", "w") as za:
        for k in range(-1, int(back)):
            d = t - pd.Timedelta(days=k)
            for z, u, n in ((zf, "btmdaforecast", "btmdaforecast"), (za, "btmactualforecast", "BTMEstimatedActual")):
                r = get(W.NYU + f"{u}/{d:%Y%m%d}{n}.csv") if z is zf or k >= 1 else None
                if r: m = pd.Timestamp(parsedate_to_datetime(r.headers["Last-Modified"])).tz_convert("America/New_York") if "Last-Modified" in r.headers else et(); z.writestr(zipfile.ZipInfo(f"{d:%Y%m%d}{n}.csv", (m.year, m.month, m.day, m.hour, m.minute, m.second)), r.content)      # its own time stamp, so a forecast posted late is still refused
            if k < 0: continue
            for q, u, path in (("mtrf", "midterm-resource-forecast", f"/{d:%Y/%m/%d}/OP-MTRF-{d:%Y%m%d}0700.csv"), ("cut", "ver-curtailments", f"/{d:%Y/%m}/VER-Curtailments-{d:%Y%m%d}.csv")):
                p = BASE / f"{q}_{d:%Y%m%d}.csv"
                if not p.exists() and (q == "mtrf" or k >= 1) and (r := get(W.B + u, params=dict(path=path))): p.write_bytes(r.content)
                if p.exists(): (TMP / p.name).write_bytes(p.read_bytes())
    r = get(W.B + "generation-mix-historical", params=dict(path="/SPP/GenMixYTD_SPP.csv"))
    if r: L = r.text.splitlines(); h, old = L[0], (t - pd.Timedelta(days=int(back))).strftime("%Y-%m-%d"); (TMP / f"mix_{t.year}.csv").write_text("\n".join([h] + [l for l in L[1:] if l[:10] >= old]))
    try: W.D = TMP; W.load()
    finally: W.D = BASE
    for n, K in (("f", ["u", "h", "d", "hr"]), ("a", ["u", "d", "hr"])): p = LV / f"{n}.parquet"; x = pd.read_parquet(TMP / f"{n}.parquet"); x = pd.concat([pd.read_parquet(p), x]).drop_duplicates(K, keep="last") if p.exists() else x; x.to_parquet(p)
    print("forecasts to", pd.read_parquet(LV / "f.parquet").groupby(["u", "h"]).d.max().groupby("h").agg(["min", "max"]).astype(str).to_dict("index"))


def both():
    o = [pd.concat([pd.read_parquet(BASE / f"{n}.parquet"), pd.read_parquet(LV / f"{n}.parquet")]).drop_duplicates(K, keep="last") for n, K in (("f", ["u", "h", "d", "hr"]), ("a", ["u", "d", "hr"]))]; return o


def fit(k, h, T, month):
    import joblib, lightgbm as lgb
    p = LV / f"model_{k}_{h}_{month}.joblib"
    if p.exists(): return joblib.load(p)
    X = T[(T.d < pd.Timestamp(month + "-01") - pd.Timedelta(days=60)) & (T.e.abs() <= 12)]; X = X.sample(min(len(X), 600_000), random_state=7); C = sorted(T.c.unique()); f = X[E.FE + ["c"]].copy(); f["c"] = pd.Categorical(f.c, C); m = {q: lgb.LGBMRegressor(**o, **E.BASE).fit(f, X.e) for q, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=300)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=300)))}; j = dict(m=m, C=C, upto=str(X.d.max().date())); joblib.dump(j, p); return j


def call():
    """The range is set by what would have caught 80% of the last 60 days (Part AS). An area is sealed once, only before its day begins."""
    F, A = both(); t = et(); day1 = t.normalize() + pd.Timedelta(days=1); done = {(r["c"], r["d"], r["ahead"]) for p in BOOK.glob("*.json") for r in json.loads(p.read_text())["rows"]}; L = []; up = {}
    for k in ("sun", "wind"):
        for h in W.HS:
            day = day1 + pd.Timedelta(days=h - 1); G = F[(F.h == h) & (F.d == day) & F.u.str.endswith("wind").eq(k == "wind")]
            if G.empty: continue
            a = pd.concat([A[A.d < t.normalize()], G[["u", "d", "hr", "v"]]])      # the target day carries the operator's number in the place of what will happen; no input looks at it
            try: W.D, W.DAYS = NOW, pd.date_range("2015-01-01", day); F.to_parquet(NOW / "f.parquet"); a.to_parquet(NOW / "a.parquet"); T = W.table(k, h)
            finally: W.D = BASE
            M = fit(k, h, T[T.d < t.normalize()], f"{day1:%Y-%m}"); up[f"{k}_{h}"] = M["upto"]; Q = T[(T.d >= day - pd.Timedelta(days=61 + h)) & T.c.isin(M["C"])].copy(); X = Q[E.FE + ["c"]].copy(); X["c"] = pd.Categorical(X.c, M["C"])
            for q, m in M["m"].items(): Q[q] = (Q.f + Q.m * m.predict(X)).clip(lower=0)
            lo, hi = np.minimum(Q.lo, Q.hi), np.maximum(Q.lo, Q.hi); w = np.maximum(hi - lo, .002 * Q.m); miss = (np.maximum(lo - Q.a, Q.a - hi) / w)[Q.d < t.normalize()]; g = Q.c.map(miss.groupby(Q.c).quantile(.8)).fillna(0).clip(-.4, 1.5); Q["lo"], Q["hi"] = np.minimum(lo - g * w, Q.mid).clip(lower=0), np.maximum(hi + g * w, Q.mid); L.append(Q[Q.d == day].assign(ahead=h))
    if not L or et() >= day1: print("no operator forecast for tomorrow yet, nothing sealed"); return
    q = pd.concat(L)[["c", "d", "h", "ahead", "f", "mid", "lo", "hi", "m"]].round(2); q["d"] = q.d.astype(str); q = q[[z not in done for z in zip(q.c, q.d, q.ahead)]]
    if q.empty: print("already sealed"); return
    r = json.loads(q.to_json(orient="records")); j = dict(sealed_utc=str(pd.Timestamp.now("UTC"))[:19], first_day=str(day1.date()), unit="megawatts; the Southwest counts what was held back by order", model_upto=up, sha256=hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest(), rows=r); BOOK.mkdir(parents=True, exist_ok=True); n = len(list(BOOK.glob(f"{day1:%Y-%m-%d}*.json"))); out = BOOK / (f"{day1:%Y-%m-%d}" + (f"_{n + 1}" if n else "") + ".json"); out.write_text(json.dumps(j)); print("sealed", len(r), "hours,", q.c.nunique(), "areas,", out.name, j["sha256"][:12])


def score():
    """Everything sealed, with what happened where it is known."""
    L = []
    for p in sorted(BOOK.glob("*.json")): j = json.loads(p.read_text()); assert hashlib.sha256(json.dumps(j["rows"], sort_keys=True).encode()).hexdigest() == j["sha256"], f"{p.name} was changed after sealing"; L.append(pd.DataFrame(j["rows"]).assign(made=j["sealed_utc"]))
    if not L: return None
    Q = pd.concat(L); Q["d"] = pd.to_datetime(Q.d); A = both()[1]; A = A[~(A.u.str.startswith("South") & A.known_cut.ne(True))].rename(columns=dict(u="c", hr="h", v="a")); return Q.merge(A[A.d < et().normalize()][["c", "d", "h", "a"]], on=["c", "d", "h"], how="left")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
