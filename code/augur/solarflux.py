"""NOAA and the US Air Force forecast the sun's radio brightness (10.7 cm flux, used for satellite drag) three days ahead every evening. Ours beside it (Claude, 2026-12-22; plan: plans/patterns.md, H5).

python -m augur.solarflux archive | load | run | fresh (this year's reports) | final (2026, untouched until 2026-12-22) | call | score"""
from __future__ import annotations
import hashlib, json, re, subprocess, sys, tarfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "misses/rsga"; OUT = Path(__file__).resolve().parents[1] / "research/patterns"; BOOK = OUT.parents[1] / "ledger/fluxcalls"; PAR = dict(n_estimators=400, learning_rate=.03, num_leaves=15, min_child_samples=150, subsample=.7, subsample_freq=1, colsample_bytree=.6, reg_lambda=10, n_jobs=2, verbose=-1, seed=7)


def read(s, d):
    a = re.search(r"10\.7 ?cm Flux(.*?)Geomagnetic A", s, re.S | re.I); g = a[1] if a else ""; o = re.search(r"Observed\s+(\d+)\s+\w+\s+(\d+)", g); p = re.search(r"Predicted\s+\d+\s+\w+\s*-\s*\d+\s+\w+\s+(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", g); n = re.search(r"90 Day Mean\s+\d+\s+\w+\s+(\d+)", g); M = re.search(r"Class M\s+(\d+)/(\d+)/(\d+)", s)
    if o and p: return dict(d=d, od=int(o[1]), obs=int(o[2]), f1=int(p[1]), f2=int(p[2]), f3=int(p[3]), mean90=int(n[1]) if n else np.nan, m1=int(M[1]) if M else np.nan)


def load():
    R, bad = [], 0
    for t in sorted(D.glob("*_RSGA.tar.gz")):
        with tarfile.open(t) as T:
            for m in T:
                k = re.search(r"(\d{8})", Path(m.name).name)
                if m.isfile() and k: r = read(T.extractfile(m).read().decode("latin1"), pd.Timestamp(k[1])); bad += r is None; R += [r] if r else []
    for f in sorted((D / "live").glob("*RSGA.txt")): r = read(f.read_text("latin1"), pd.Timestamp(f.name[:8])); bad += r is None; R += [r] if r else []
    A = pd.DataFrame(R).drop_duplicates("d", keep="last").sort_values("d"); A = A[(A.od == A.d.dt.day) & A.obs.between(60, 500)]; A.to_parquet(D / "flux.parquet"); print("reports", len(A), "unreadable", bad, "newest", str(A.d.max())[:10])


def archive(a=1996, b=2025):
    """The yearly archives from NOAA, once."""
    D.mkdir(parents=True, exist_ok=True)
    for y in range(int(a), int(b) + 1):
        f = D / f"{y}_RSGA.tar.gz"
        if not f.exists(): subprocess.run(["curl", "-s", "-f", "-m", "600", "-A", "ResearchClient/1.0", "-o", str(f), f"ftp://ftp.swpc.noaa.gov/pub/warehouse/{y}/{y}_RSGA.tar.gz"]); print(y, f.exists(), flush=True)


def fresh():
    """This year's reports, only those not stored yet, one listing and one connection."""
    now = pd.Timestamp.now("UTC"); c = ["curl", "-s", "-m", "900", "-A", "ResearchClient/1.0"]; L, new = [], []; (D / "live").mkdir(parents=True, exist_ok=True)
    for y in sorted({now.year, (now - pd.Timedelta(days=10)).year}):      # the evening of December 31 is already January 1 there; soon after, the old year is packed into one archive (2026-12-25)
        if 2026 <= y < now.year: archive(y, y)
        u = f"ftp://ftp.swpc.noaa.gov/pub/warehouse/{y}/RSGA/"; l = [w.split()[-1] for w in subprocess.run(c + [u], capture_output=True, text=True).stdout.splitlines() if w.strip().endswith("RSGA.txt")]; L += l; new += [(u, f) for f in l if not (D / "live" / f).exists()]
    if new: k = D / "live/get.txt"; k.write_text("\n".join(f'url = "{u + f}"\noutput = "{(D / "live" / f).as_posix()}"' for u, f in new)); subprocess.run(c + ["-K", str(k)])
    print("listed", len(L), "new", len(new)); load()


def table(live=False):
    A = pd.read_parquet(D / "flux.parquet").set_index("d"); o = A.obs.reindex(pd.date_range(A.index[0], A.index[-1])).astype(float); L = []
    for h in (1, 2, 3):
        x = pd.DataFrame(index=A.index); x["h"], x["f"], x["now"] = h, A[f"f{h}"], A.obs; x["a"] = o.shift(-h).reindex(x.index)
        for k in (1, 2, 3, 5, 7, 14): x[f"r{k}"] = (o / o.shift(k) - 1).reindex(x.index)
        for k in (26, 27, 28): x[f"turn{k}"] = (o.shift(k - h) / o.shift(k) - 1).reindex(x.index)      # what the sun did over the same step one turn ago
        x["mean90"], x["top30"], x["low30"] = A.mean90 / A.obs - 1, (o.rolling(30, min_periods=15).max() / o - 1).reindex(x.index), (o.rolling(30, min_periods=15).min() / o - 1).reindex(x.index); x["step"], x["f1"], x["f3"] = x.f / x.now - 1, A.f1 / A.obs - 1, A.f3 / A.obs - 1; x["flare"], x["level"], x["month"] = A.m1, A.obs, A.index.month
        e = (o - A[f"f{h}"].reindex(o.index).shift(h)) / o; x["lean28"] = e.rolling(28, min_periods=14).median().reindex(x.index); x["last"] = e.reindex(x.index); x["size28"] = e.abs().rolling(28, min_periods=14).mean().reindex(x.index); L.append(x.reset_index(names="d"))
    T = pd.concat(L, ignore_index=True); T = T[T.a.between(60, 500) | live & (T.d == T.d.max())]; T["y"] = T.a / T.f - 1; return T


def run(years=range(2003, 2026), name="solarflux", clean=False):
    import lightgbm as lgb
    T = table(); T = T[(T.f / T.now).between(.6, 1.6)] if clean else T; fe = [c for c in T if c not in ("d", "a", "y", "f", "now")]; P = []      # clean: without the official number's typing errors (5 for 105)
    for y in years:
        A, B = T[T.d < f"{y}-01-01"], T[T.d.dt.year == y]; A = A[A.d < A.d.max() - pd.Timedelta(days=4)]
        if len(B): m = lgb.LGBMRegressor(objective="l1", **PAR).fit(A[fe], A.y.clip(-.4, .6)); P.append(B.assign(ours=B.f * (1 + m.predict(B[fe]))))
    Q = pd.concat(P); Q["less its lean"] = Q.f * (1 + Q.lean28.fillna(0)); Q["today's value"] = Q.now; Q["average"] = (Q.f + Q.now) / 2; Q["official"] = Q.f; Q.to_parquet(D / f"scored_{name}.parquet"); R = {}
    for h, g in Q.groupby("h"):
        blk = ((g.d - pd.Timestamp("2003-01-01")).dt.days // 27).values; rng = np.random.default_rng(2); W = rng.poisson(1, (2000, blk.max() + 1)); s = {k: (g[k] - g.a).abs() for k in ("ours", "official", "less its lean", "today's value", "average")}; b = {k: np.bincount(blk, v, blk.max() + 1) for k, v in s.items()}; r = dict(n=len(g), miss={k: round(float(v.mean()), 3) for k, v in s.items()}, percent={k: round(float((v / g.a).mean() * 100), 2) for k, v in s.items()})
        r["closer"] = {k: [round(float(1 - s["ours"].sum() / s[k].sum()), 4)] + [round(float(x), 4) for x in np.quantile(1 - (W @ b["ours"]) / (W @ b[k]), [.025, .975])] for k in s if k != "ours"}; r["pass"] = all(v[1] > 0 for v in r["closer"].values()); z = g.assign(o=s["ours"], f=s["official"]).groupby(g.d.dt.year)[["o", "f"]].sum(); r["years closer"] = f"{int((z.o < z.f).sum())} of {len(z)}"; big = (g.official - g.ours).abs() >= .05 * g.a; r["when 5%+ apart"] = dict(n=int(big.sum()), ours_closer=round(float((s["ours"] < s["official"])[big].mean()), 3)); R[f"day_{h}"] = r; print(h, json.dumps(r))
    g = Q[Q.h == 3].assign(w=lambda x: (x.official - x.a).abs() - (x.ours - x.a).abs()); R["cases"] = dict(best=[[str(r.d + pd.Timedelta(days=3))[:10], int(r.official), round(r.ours), int(r.a)] for r in g.nlargest(8, "w").itertuples()], worst=[[str(r.d + pd.Timedelta(days=3))[:10], int(r.official), round(r.ours), int(r.a)] for r in g.nsmallest(6, "w").itertuples()]); print(R["cases"]); (OUT / f"{name}.json").write_text(json.dumps(R, indent=1))


def final(): run(range(2026, 2027), "solarflux_2026")
def attack(): run(name="solarflux_clean", clean=True)


def call():
    """Seal the next three days beside the newest official report, the same evening."""
    import lightgbm as lgb
    fresh(); T = table(live=True); d = T.d.max(); out = BOOK / f"{d:%Y-%m-%d}.json"; now = pd.Timestamp.now("UTC").tz_localize(None)
    if out.exists(): print("nothing new: sealed already", out.name); return
    if now > d + pd.Timedelta(hours=24 + 16): print("nothing new: the newest report is of", str(d)[:10]); return      # the next noon reading in Penticton is near 20:00 UTC
    fe = [c for c in T if c not in ("d", "a", "y", "f", "now")]; A = T[(T.d < d - pd.Timedelta(days=4)) & T.y.notna()]; B = T[T.d == d]; M = {k: lgb.LGBMRegressor(**o, **PAR).fit(A[fe], A.y.clip(-.4, .6)) for k, o in (("ours", dict(objective="l1")), ("lo", dict(objective="quantile", alpha=.1)), ("hi", dict(objective="quantile", alpha=.9)))}
    R = [dict(day=str(r.d + pd.Timedelta(days=int(r.h)))[:10], ahead=int(r.h), official=int(r.f), today=int(r.now)) for r in B.itertuples()]
    for k, m in M.items(): [q.__setitem__(k, round(float(v), 1)) for q, v in zip(R, B.f * (1 + m.predict(B[fe])))]
    BOOK.mkdir(parents=True, exist_ok=True); h = hashlib.sha256(json.dumps(R, sort_keys=True).encode()).hexdigest(); out.write_text(json.dumps(dict(sealed_utc=str(now)[:19], report=str(d)[:10], unit="solar flux units, Penticton noon reading", rows=R, sha256=h), indent=1)); print("sealed", out.name, R, h[:12])


def score():
    o = pd.read_parquet(D / "flux.parquet").set_index("d").obs; L = [dict(q, sealed=j["report"]) for p in sorted(BOOK.glob("*.json")) for j in [json.loads(p.read_text())] for q in j["rows"]] if BOOK.exists() else []
    if not L: print("nothing sealed yet"); return None
    X = pd.DataFrame(L); X["a"] = o.reindex(pd.to_datetime(X.day)).values; X = X[X.a.notna()]
    if X.empty: print("sealed, but none of it is over yet"); return None
    print("over", len(X), "miss ours", round((X.ours - X.a).abs().mean(), 2), "official", round((X.official - X.a).abs().mean(), 2), "inside the 80% range", round(X.a.between(X.lo, X.hi).mean(), 3)); return X


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
