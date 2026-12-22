"""US power demand one to five days ahead, hour by hour, sealed every day beside the operators' own forecasts (Part AU live; Claude, 2026-12-22).

python -m augur.usisocall refresh | call | score | texas       New York (11 zones), Southwest Power Pool, Midcontinent (6 zones). Texas is only stored for now: its pages keep eight days."""
from __future__ import annotations
import hashlib, io, json, sys, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd, requests
from . import eurogrid as E, usiso as S

H = {"User-Agent": "ResearchClient/1.0"}; LV = S.D / "live"; BOOK = Path(__file__).resolve().parent.parent / "ledger/usgridcalls"; et = lambda: pd.Timestamp.now("America/New_York").tz_localize(None)


def get(u, **k):
    try: r = requests.get(u, headers=H, timeout=60, **k); time.sleep(.6); return r.content if r.status_code == 200 else None
    except requests.RequestException: return None


def refresh(back=9):
    """The last days of forecasts and meters, laid over the stored archive."""
    LV.mkdir(exist_ok=True); (S.D / "miso").mkdir(exist_ok=True); (S.D / "spp").mkdir(exist_ok=True); t = et().normalize(); F, A = [], []; up = {k.upper(): v for k, v in S.NYN.items()}
    for k in range(-1, int(back)):
        d = t - pd.Timedelta(days=k); b = get(f"http://mis.nyiso.com/public/csv/isolf/{d:%Y%m%d}isolf.csv")
        if b:
            x = pd.read_csv(io.BytesIO(b)); q = pd.to_datetime(x["Time Stamp"], format="mixed")
            for c, n in S.NYN.items(): F.append(pd.DataFrame(dict(u=n, h=(q.dt.normalize() - d).dt.days + 1, d=q.dt.normalize(), hr=q.dt.hour, v=pd.to_numeric(x[c], errors="coerce"))))
        b = get(f"http://mis.nyiso.com/public/csv/palIntegrated/{d:%Y%m%d}palIntegrated.csv") if k >= 1 else None
        if b: x = pd.read_csv(io.BytesIO(b)); q = pd.to_datetime(x["Time Stamp"], format="mixed"); A.append(pd.DataFrame(dict(u=x.Name.str.upper().map(up), d=q.dt.normalize(), hr=q.dt.hour, v=x["Integrated Load"])))
        if k >= 0:
            p = S.D / "miso" / f"{d:%Y%m%d}.xls"
            if not p.exists() and (b := get(f"https://docs.misoenergy.org/marketreports/{d:%Y%m%d}_df_al.xls")): p.write_bytes(b)
            n = f"OP-MTLF-{d:%Y%m%d}0700.csv"; p = S.D / "spp" / n
            if not p.exists() and (b := get("https://portal.spp.org/file-browser-api/download/mtlf-vs-actual", params=dict(path=f"/{d:%Y}/{d:%m}/{d:%d}/{n}"))): p.write_bytes(b)
    keep = S.D, S.DAYS
    try:
        tmp = LV / "tmp"; [(tmp / z).mkdir(parents=True, exist_ok=True) for z in ("miso", "spp")]
        for z in ("miso", "spp"):
            for p in (tmp / z).glob("*"): p.unlink()
            for p in sorted((keep[0] / z).glob("*"))[-int(back) - 2:]: (tmp / z / p.name).write_bytes(p.read_bytes())
        S.D = tmp; S.miso(F, A); S.spp(F, A)
    finally: S.D = keep[0]
    for n, L, K in (("f", F, ["u", "h", "d", "hr"]), ("a", A, ["u", "d", "hr"])): x = pd.concat(L).groupby(K).v.mean().reset_index(); p = LV / f"{n}.parquet"; x = pd.concat([pd.read_parquet(p), x]).drop_duplicates(K, keep="last") if p.exists() else x; x.to_parquet(p)
    print("live rows", len(F), len(A), "meters to", pd.read_parquet(LV / "a.parquet").groupby("u").d.max().astype(str).to_dict(), flush=True)


def both():
    o = []
    for n, K in (("f", ["u", "h", "d", "hr"]), ("a", ["u", "d", "hr"])): x = pd.concat([pd.read_parquet(S.D / f"{n}.parquet"), pd.read_parquet(LV / f"{n}.parquet")]).drop_duplicates(K, keep="last"); o.append(x[x.h.isin(S.HS)] if n == "f" else x)
    return o


def fit(h, T, month):
    import joblib, lightgbm as lgb
    p = S.D / f"usisocall_{h}_{month}.joblib"
    if p.exists(): return joblib.load(p)
    X = T[(T.d < pd.Timestamp(month + "-01") - pd.Timedelta(days=60)) & (T.e.abs() <= 1)]; X = X.sample(min(len(X), 600_000), random_state=7); C = sorted(T.c.unique()); f = X[E.FE + ["c"]].copy(); f["c"] = pd.Categorical(f.c, C); m = {k: lgb.LGBMRegressor(**o, **E.BASE).fit(f, X.e) for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=300)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=300)))}; j = dict(m=m, C=C, upto=str(X.d.max().date())); joblib.dump(j, p); return j


def call():
    """Seals tomorrow and the four days after from the forecasts issued this morning. The range is set by what would have caught 80% of the last 60 days (Part AS)."""
    F, A = both(); t = et(); day1 = t.normalize() + pd.Timedelta(days=1); out = BOOK / f"{day1:%Y-%m-%d}.json"; L = []; up = {}
    old = sorted(BOOK.glob(f"{day1:%Y-%m-%d}*.json")); done = {r["c"] for p in old for r in json.loads(p.read_text())["rows"]}      # the operators print at different hours: a later run seals only the areas still missing
    if old: out = BOOK / f"{day1:%Y-%m-%d}_{len(old) + 1}.json"; new = set(F[(F.d == day1) & (F.h == 1)].u) - done; print("already sealed", len(done), "areas; new forecasts for", sorted(new))
    if old and not new: return
    for h in S.HS:
        day = day1 + pd.Timedelta(days=h - 1); a = pd.concat([A[A.d < t.normalize()], F[(F.h == h) & (F.d == day)][["u", "d", "hr", "v"]]]); S.DAYS = pd.date_range("2016-01-01", day); T = S.table(h, F, a); M = fit(h, T, f"{day1:%Y-%m}"); up[h] = M["upto"]; Q = T[(T.d >= day - pd.Timedelta(days=61 + h)) & T.c.isin(M["C"])].copy(); X = Q[E.FE + ["c"]].copy(); X["c"] = pd.Categorical(X.c, M["C"])
        for k, m in M["m"].items(): Q[k] = (Q.f + Q.m * m.predict(X)).clip(lower=0)
        lo, hi = np.minimum(Q.lo, Q.hi), np.maximum(Q.lo, Q.hi); w = np.maximum(hi - lo, .002 * Q.m); miss = (np.maximum(lo - Q.a, Q.a - hi) / w)[Q.d < t.normalize()]; g = Q.c.map(miss.groupby(Q.c).quantile(.8)).fillna(0).clip(-.4, 1.5); Q["lo"], Q["hi"] = np.minimum(lo - g * w, Q.mid), np.maximum(hi + g * w, Q.mid); Q["lean"] = (Q.f + Q.med28.fillna(0) * Q.m).clip(lower=0); L.append(Q[Q.d == day].assign(ahead=h))
    q = pd.concat(L)[["c", "d", "h", "ahead", "f", "mid", "lo", "hi", "lean", "m"]].round(1); q["d"] = q.d.astype(str); q = q[~q.c.isin(done)]
    if q.empty: print("nothing new"); return
    if et() >= day1: print("the day has begun; nothing sealed"); return
    r = json.loads(q.to_json(orient="records")); j = dict(sealed_utc=str(pd.Timestamp.now("UTC"))[:19], first_day=str(day1.date()), model_upto=up, sha256=hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest(), rows=r); BOOK.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(j)); print("sealed", len(r), "hours,", q.c.nunique(), "areas,", out.name, j["sha256"][:12])


def score():
    L = []
    for p in sorted(BOOK.glob("*.json")): j = json.loads(p.read_text()); assert hashlib.sha256(json.dumps(j["rows"], sort_keys=True).encode()).hexdigest() == j["sha256"], f"{p.name} was changed after sealing"; L.append(pd.DataFrame(j["rows"]).assign(file=p.stem))
    if not L: print("nothing sealed yet"); return None
    Q = pd.concat(L); Q["d"] = pd.to_datetime(Q.d); A = both()[1].rename(columns=dict(u="c", hr="h", v="a")); Q = Q.merge(A[A.d < et().normalize()], on=["c", "d", "h"])
    if Q.empty: print("sealed, but none of it is over yet"); return None
    return Q


def texas():
    """Texas keeps its forecasts and meters for eight days only; one forecast file per morning and the meters are stored for later."""
    p = S.D / "texas"; p.mkdir(exist_ok=True); n = 0
    for rid, want in ((12312, "0630"), (13101, None)):
        b = get(f"https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={rid}")
        if not b: print("no list", rid); continue
        for z in json.loads(b)["ListDocsByRptTypeRes"]["DocumentList"]:
            z = z["Document"]; t = pd.Timestamp(z["PublishDate"][:19]); o = p / f"{rid}_{t:%Y%m%d%H%M}.csv"
            if "csv" not in z["FriendlyName"] or o.exists() or (want and f"{t:%H%M}" != want): continue
            b = get(f"https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={z['DocID']}")
            if b: q = zipfile.ZipFile(io.BytesIO(b)); o.write_bytes(q.read(q.namelist()[0])); n += 1
    print("Texas files stored", n, len(list(p.glob("*"))))


if __name__ == "__main__":
    x = globals()[sys.argv[1]](*sys.argv[2:])
    if sys.argv[1] == "score" and x is not None: e = lambda k: ((x[k] - x.a).abs() / x.m); print({int(h): dict(n=len(g), closer=round(float(1 - e("mid")[g.index].sum() / e("f")[g.index].sum()), 3)) for h, g in x.reset_index(drop=True).groupby("ahead")})
