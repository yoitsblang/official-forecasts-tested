"""One row a county and day: how bad the outages got, and what was known at the evening cut (01Z = 8 pm Eastern standard time; Claude, 2026-12-22).

python -m augur.outagetab truth 2015 ...    AUGUR_DATA/outage/truth/<year>.parquet
python -m augur.outagetab tune              how strongly to smooth the usual rates (scored on 2019 to 2023 only)
python -m augur.outagetab local             each county's usual forecast wind
python -m augur.outagetab spc               the Storm Prediction Center's day-ahead outlook at each county's centre of population
python -m augur.outagetab table 2018 ...    truth + usual rates from earlier years only + the forecasts -> AUGUR_DATA/outage/tab/<year>.parquet

peak = the second highest 15-minute reading of the local standard day over the county's customers, so one stray reading counts for nothing.
A number that has not moved for 24 hours is treated as a dead feed from then on. A county-day counts only if the county had sent at least one reading in the 30 days before the cut."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from .outagedata import D, fips, zone

STUCK = 96


def customers(F):
    """Middle one of three: modelled customers (2022), the 2024 file's customers, 0.466 a resident (the national average)."""
    M = pd.read_csv(D / "eaglei/MCC/MCC.csv", encoding="utf-8-sig"); M.columns = ["fips", "mcc"]; M = M.apply(pd.to_numeric, errors="coerce").dropna().astype({"fips": "int64"}); T = {int(k): v for k, v in json.loads((D / "grid/customers_2024.json").read_text()).items()}
    m, c, h = F.fips.map(M.set_index("fips").mcc).astype(float), F.fips.map(T).astype(float), .466 * F["pop"]; two = m.isna() | c.isna(); return np.where(two, np.clip(m.fillna(c).fillna(h), .3 * F["pop"], 1.5 * F["pop"]), np.nanmedian(np.c_[m, c, h], 1))


def unstick(g):
    """From the 97th equal reading in a row on, nothing."""
    e = np.flatnonzero(np.diff(g) != 0) + 1; a = np.r_[0, e]; b = np.r_[e, len(g)]; dead = np.zeros(len(g), bool)
    for s, t in zip(a, b):
        if t - s > STUCK and g[s] > 0: dead[s + STUCK:t] = True
    return dead


def second(x): return np.partition(x, x.shape[-1] - 2, axis=-1)[..., -2]


def truth(y):
    F = fips(); F["off"] = zone(F); N = customers(F); G = np.load(D / f"grid/{y}.npy", mmap_mode="r"); pr = D / f"grid/{y - 1}.npy"; nx = D / f"grid/{y + 1}.npy"; back = 96 * 31; ahead = 96 * 2
    P = np.load(pr, mmap_mode="r")[:, -back:] if pr.exists() else np.full((len(F), back), -1, "int32"); X = np.load(nx, mmap_mode="r")[:, :ahead] if nx.exists() else np.full((len(F), ahead), -1, "int32"); nd = G.shape[1] // 96; ref = pd.Timestamp(f"{y}-01-01"); L = []
    live = np.concatenate([(np.asarray(A) != -1).sum(0) for A in (P, G, X)]); live = live >= .25 * np.median(live[back:-ahead])       # slots when the whole collection worked
    for c in range(len(F)):
        g = np.concatenate([P[c], G[c], X[c]]); row = g != -1
        if not row.any(): continue
        dead = unstick(g); v = np.where(dead | (g < 0), 0, g).astype("float32") / N[c]; o = 4 * int(F.off[c]); a = back + o; day = v[a:a + 96 * nd].reshape(nd, 96); s = back + np.arange(nd) * 96 + 5      # s: first slot after 01:00Z
        cr = np.r_[0, np.cumsum(row)]; w24 = np.lib.stride_tricks.sliding_window_view(v, 96)[s - 96]; w7 = np.lib.stride_tricks.sliding_window_view(v, 96 * 7)[s - 96 * 7]; last = np.maximum.accumulate(np.where(row, np.arange(len(g)), -99999))[s - 1]
        L.append(pd.DataFrame(dict(fips=np.int32(F.fips[c]), day=ref + pd.to_timedelta(np.arange(nd), "D"), peak=second(day), one=day.max(1), slots=(day >= .05).sum(1).astype("int16"), now=v[s[:, None] - np.arange(1, 6)].max(1), h6=v[s[:, None] - np.arange(1, 25)].max(1), today=second(w24), week=second(w7), rows30=(cr[s] - cr[s - 96 * 30]).astype("int16"), idle=np.minimum((s - 1 - last) / 96, 99).astype("float32"), dead=dead[a:a + 96 * nd].reshape(nd, 96).mean(1).astype("float32"), ok=live[a:a + 96 * nd].reshape(nd, 96).mean(1).astype("float32"), rows=row[a:a + 96 * nd].reshape(nd, 96).sum(1).astype("int16"))))
    T = pd.concat(L, ignore_index=True); (D / "truth").mkdir(exist_ok=True); T.to_parquet(D / f"truth/{y}.parquet"); k = T[(T.rows30 > 0) & (T.ok >= .8) & (T.dead < .5)]
    print(y, "county-days", len(T), "counted", len(k), "counties", k.fips.nunique(), "| 5%:", round(100 * (k.peak >= .05).mean(), 2), "20%:", round(100 * (k.peak >= .2).mean(), 3), "| quiet evenings: 5%", round(100 * (k.peak[k.now < .02] >= .05).mean(), 2), "20%", round(100 * (k.peak[k.now < .02] >= .2).mean(), 3), "| collection down days", int((T.groupby("day").ok.first() < .8).sum()), flush=True)


def counted(T): return (T.rows30 > 0) & (T.ok >= .8) & (T.dead < .5) & ~((T.fips // 1000 == 9) & (T.day >= "2025-05-15"))


LEV = {1: .01, 5: .05, 20: .2}; FIRST = 2015


def counts(y):
    """{level: hits, 0: days} by county and month, counted days only."""
    p = D / f"truth/agg_{y}.npz"
    if p.exists(): z = np.load(p); return {int(k): z[k] for k in z.files}
    f = fips().fips.values; T = pd.read_parquet(D / f"truth/{y}.parquet", columns=["fips", "day", "peak", "rows30", "ok", "dead"]); T = T[counted(T)]; i, m = np.searchsorted(f, T.fips), T.day.dt.month.values - 1; R = {}
    for l in (0, *LEV): A = np.zeros((len(f), 12)); np.add.at(A, (i, m), 1. if l == 0 else (T.peak.values >= LEV[l]).astype(float)); R[l] = A
    np.savez(p, **{str(k): v for k, v in R.items()}); return R


SMOOTH = {1: (100, 100), 5: (300, 300), 20: (1000, 1000)}      # days of evidence the state (first) and the county's own year (second) are worth; replaced by tune()


def usual(y, l, a=None, b=None):
    """The county's yearly rate and its rate for each month, from the years before y."""
    if a is None: q = D / "truth/smooth.json"; a, b = json.loads(q.read_text())[str(l)] if q.exists() else SMOOTH[l]
    C = [counts(k) for k in range(FIRST, y)]; n, k = sum(c[0] for c in C), sum(c[l] for c in C); st = fips().fips.values // 1000; u, s = np.unique(st, return_inverse=True); S = np.zeros((len(u), len(st))); S[s, np.arange(len(st))] = 1
    nat = k.sum() / n.sum(); sn, sk = S @ n, S @ k; rs = (sk.sum(1) + 2000 * nat) / (sn.sum(1) + 2000); w3 = lambda A: A + np.roll(A, 1, 1) + np.roll(A, -1, 1); nm = w3(k.sum(0)[None]) / w3(n.sum(0)[None]) / nat; f = (w3(sk) + 3000 * rs[:, None] * nm) / (w3(sn) + 3000) / rs[:, None]      # season of the state, one month either side
    rc = (k.sum(1) + a * rs[s]) / (n.sum(1) + a); return rc, np.clip((w3(k) + b * rc[:, None] * f[s]) / (w3(n) + b), 1e-6, .9)


def local():
    """What is normal here: each county's middle, 1-in-20-days and 1-in-100-days forecast wind and gust (forecasts of 2018-07 to 2023-12, no outcomes)."""
    X = pd.concat([pd.read_parquet(p, columns=["fips", "g_c", "g_x", "w_x", "p_m"]) for p in sorted((D / "wx").glob("20*.parquet")) if p.stem < "2024"], ignore_index=True); g = X.groupby("fips"); L = pd.concat([g[k].quantile(q).rename(f"n_{k}_{int(100 * q)}") for k in ("g_c", "g_x", "w_x", "p_m") for q in (.5, .95, .99)], axis=1).astype("float32").reset_index(); L.to_parquet(D / "geo/local.parquet"); print(L.describe().round(1).to_string())


def lastyear(y, l):
    """Last year's rate alone (300 to 1,000 days of weight on the longer rate)."""
    C = counts(y - 1); a, _ = json.loads((D / "truth/smooth.json").read_text())[str(l)]; return (C[l].sum(1) + a * usual(y, l)[0]) / (C[0].sum(1) + a)


def tune():
    f = fips().fips.values; out = {}
    for l in LEV:
        best = []
        for a in (30, 100, 300, 1000, 3000):
            for b in (100, 300, 1000, 3000, 10000):
                L = n = 0
                for y in range(2019, 2024): C = counts(y); p = usual(y, l, a, b)[1]; L -= (C[l] * np.log(p) + (C[0] - C[l]) * np.log(1 - p)).sum(); n += C[0].sum()
                best.append((L / n, a, b))
        best.sort(); out[l] = best[0][1:]; print(l, "best", best[:3], "worst", best[-1])
    (D / "truth/smooth.json").write_text(json.dumps(out))


def spc():
    """Issued about 17:30Z the day before, for 12Z to 12Z."""
    import glob, shapely
    from . import officialmiss as O
    F = fips(); G = F[["lat", "lon"]]; keep = glob.glob
    try: O.glob.glob = lambda q: [p for p in keep(q) if int(p.split("C2_")[1][:4]) >= 2018]; R = O.outlooks(G, "C2", {17, 7})
    finally: O.glob.glob = keep
    ds = sorted({d for d, _ in R}); A = np.stack([R.get((d, 17), R.get((d, 7))) for d in ds]); np.savez_compressed(D / "geo/spc2.npz", day=np.array(ds, "datetime64[D]"), a=A[:, :, [0, 1, 2, 4]].astype("float32")); print("days", len(ds), "with a late issue", sum((d, 17) in R for d in ds), str(ds[0])[:10], str(ds[-1])[:10])


def around(F, km, w=None):
    """Matrix that averages the counties within km (weights w)."""
    from scipy.spatial import cKDTree
    from scipy.sparse import csr_matrix
    from .officialmiss import chord, xyz
    x = xyz(F.lat.values, F.lon.values); L = cKDTree(x).query_ball_point(x, chord(km)); ix = np.concatenate(L).astype(int); pt = np.r_[0, np.cumsum([len(a) for a in L])]; v = np.ones(len(ix)) if w is None else w[ix]; M = csr_matrix((v.astype("float32"), ix, pt), shape=(len(F),) * 2); return M.multiply(1 / np.asarray(M.sum(1))).tocsr().astype("float32")


def table(y):
    from scipy.spatial import cKDTree
    from .officialmiss import xyz
    F = fips(); f = F.fips.values; N = customers(F); T = pd.read_parquet(D / f"truth/{y}.parquet"); days = pd.DatetimeIndex(np.sort(T.day.unique())); nd, C = len(days), len(f); r, c = ((T.day - days[0]).dt.days.values, np.searchsorted(f, T.fips)); Q = {}
    def cube(v, fill=0.): A = np.full((nd, C), fill, "float32"); A[r, c] = v; return A
    S = {k: cube(T[k].values) for k in ("peak", "one", "slots", "now", "h6", "today", "week", "rows30", "idle", "rows")}; use = np.zeros((nd, C), bool); use[r, c] = counted(T).values; near, wide = around(F, 100), around(F, 150, N); M = lambda W, A: np.asarray((W @ A.T).T, "float32"); Q.update(S)
    Q["nb_now"], Q["nb_h6"], Q["nb_today"] = M(wide, S["now"]), M(wide, S["h6"]), M(wide, S["today"])
    for l in LEV:
        rc, rm = usual(y, l); lo = lambda p: np.log(np.clip(p, 1e-6, .9) / (1 - np.clip(p, 1e-6, .9))); Q[f"ra{l}"] = np.broadcast_to(lo(rc).astype("float32"), (nd, C)); Q[f"rm{l}"] = lo(rm)[:, days.month - 1].T.astype("float32")
    X = pd.concat([pd.read_parquet(p) for p in sorted((D / "wx").glob(f"{y}-*.parquet"))], ignore_index=True); X = X[X.day.isin(days)]; a, b = (X.day - days[0]).dt.days.values, np.searchsorted(f, X.fips)
    for k in X.columns.drop(["fips", "day"]): A = np.full((nd, C), np.nan, "float32"); A[a, b] = X[k].values; Q[k] = A
    del X
    for k in ("w_x", "w_m", "g_m", "g_18", "w_14", "l_sum", "l_x", "p_m", "ice_m", "sn_m"): Q["nb_" + k] = M(near, np.nan_to_num(Q[k])); Q["nb_" + k][np.isnan(Q["g_m"])] = np.nan
    G = pd.read_parquet("AUGUR_DATA/misses/grid.parquet"); dist, ne = cKDTree(xyz(G.lat, G.lon)).query(xyz(F.lat, F.lon)); far = dist * 6371 > 80; P = sorted(p for p in (D.parent / "misses/hrrr").glob(f"{y}-*.parquet"))
    if P:
        H = pd.concat([pd.read_parquet(p, columns=["cell", "d", "uh_max", "uh_75", "hail_max", "hail_0.0254", "stp24_max", "srh24_mean", "sh24_mean"]) for p in P], ignore_index=True); H = H[H.d.isin(days)]
        for k in H.columns.drop(["cell", "d"]): A = np.full((nd, len(G)), np.nan, "float32"); A[(H.d - days[0]).dt.days, H.cell] = H[k]; B = A[:, ne]; B[:, far] = np.nan; Q["s_" + k] = B
    z = np.load(D / "geo/spc2.npz"); q = pd.DatetimeIndex(z["day"]); j = q.get_indexer(days)
    for i, k in enumerate(("spcT", "spcW", "spcH", "spcC")): Q[k] = np.where(j[:, None] >= 0, z["a"][j, :, i], np.nan).astype("float32")
    L = pd.read_parquet(D / "geo/land.parquet").set_index("fips").loc[f]; dens = np.log10(N / (L.px.values * 9)); one = lambda v: np.broadcast_to(np.asarray(v, "float32"), (nd, C))
    for k, v in dict(forest=L.forest, wood=L.wood, town=L.town, farm=L.farm, height=L.height, off=L.off, size=np.log10(N), dens=dens, lat=F.lat, lon=F.lon).items(): Q[k] = one(v)
    w = 2 * np.pi * days.day_of_year.values / 365.25; row = lambda v: np.broadcast_to(np.asarray(v, "float32")[:, None], (nd, C)); Q["sin"], Q["cos"], Q["weekend"], Q["v4"] = row(np.sin(w)), row(np.cos(w)), row(days.day_of_week >= 5), row(days >= "2020-12-02")
    use &= ~np.isnan(Q["g_m"]); out = {"fips": np.broadcast_to(f.astype("int32"), (nd, C))[use], "day": np.broadcast_to(np.arange(nd, dtype="int16")[:, None], (nd, C))[use]}; out.update({k: v[use] for k, v in Q.items()}); T = pd.DataFrame(out); T["cust"] = np.broadcast_to(N.astype("float32"), (nd, C))[use]; T["day"] = days[0] + pd.to_timedelta(T.day, "D"); (D / "tab").mkdir(exist_ok=True); T.to_parquet(D / f"tab/{y}.parquet"); print(y, T.shape, "days", T.day.nunique(), "5%", round((T.peak >= .05).mean(), 4), "20%", round((T.peak >= .2).mean(), 5), flush=True)


if __name__ == "__main__":
    a = sys.argv[2:]; dict(truth=lambda: [truth(int(y)) for y in a], tune=tune, local=local, spc=spc, table=lambda: [table(int(y)) for y in a])[sys.argv[1]]()
