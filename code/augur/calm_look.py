"""Looks for augur/calm.py. python -m augur.calm_look q1|q2|q3 explore|closed"""
import json, sys
import numpy as np, pandas as pd
from augur import outagedata as o
from augur.calm import O, C, OUT, dst
half = lambda f: (np.asarray(f, "int64") * 2654435761 % 2**32 >> 16) % 2  # 0 = A, 1 = B


def sunrise(lat, lon, day):
    """minutes after local-standard-less UTC midnight at which the sun comes up (within a minute or two)"""
    n = (np.asarray(day, "datetime64[D]") - np.datetime64("2000-01-01")).astype(float) + .5 - np.asarray(lon) / 360; M = np.radians((357.5291 + .98560028 * n) % 360); Cc = 1.9148 * np.sin(M) + .02 * np.sin(2 * M); L = np.radians((np.degrees(M) + Cc + 282.9372) % 360); tr = n - .5 + np.asarray(lon) / 360 + .5 - np.asarray(lon) / 360 + .0053 * np.sin(M) - .0069 * np.sin(2 * L); dec = np.arcsin(np.sin(L) * np.sin(np.radians(23.4397))); H = np.degrees(np.arccos(np.clip((np.sin(np.radians(-.833)) - np.sin(np.radians(lat)) * np.sin(dec)) / (np.cos(np.radians(lat)) * np.cos(dec)), -1, 1)))
    return (tr - H / 360 - np.floor(n - .5 + np.asarray(lon) / 360 + 1e-6)) * 1440


def calm(years, h):
    """county-days with calm weather, and the small cuts on them, in clock minutes"""
    F = o.fips(); Z = o.zone(F); ok = half(F.fips.values) == h if h is not None else np.ones(len(F), bool); DD, EE = [], []
    for y in years:
        T = pd.read_parquet(O / f"tab/{y}.parquet", columns=["fips", "day", "g_x", "p_x", "l_x", "ice_x", "sn_x", "t18", "forest", "town", "cust"]); T = T[(T.g_x < 10) & (T.p_x <= .05) & (T.l_x <= 0) & (T.ice_x <= 0) & (T.sn_x <= 0)]; T["i"] = np.searchsorted(F.fips.values, T.fips.values); T = T[ok[T.i.values]]
        T["d"] = (T.day.values.astype("datetime64[D]") - np.datetime64(f"{y}-01-01")).astype(int); T["dst"] = dst(T.day.values) * (T.fips.values // 1000 != 4); T["rise"] = sunrise(F.lat.values[T.i], F.lon.values[T.i], T.day.values) - Z[T.i] * 60 + 60 * T.dst; T["y"] = y; T["wk"] = T.day.dt.weekday >= 5; T = T.reset_index(drop=True); T["k"] = np.arange(len(T)) + (sum(map(len, DD)))
        E = pd.read_parquet(C / f"on{y}.parquet"); m = E.t.values * 15 + 7.5 - Z[E.i.values] * 60; E["d"] = np.floor(m / 1440).astype(int); E["loc"] = m - E.d * 1440; E = E.merge(T[["i", "d", "k", "dst", "cust", "rise"]], on=["i", "d"]); E = E[(E.n <= .01 * E.cust) | (E.n <= 25)]; E["clock"] = E["loc"] + 60 * E.dst; EE.append(E[["k", "clock", "n", "rise"]]); DD.append(T[["k", "i", "fips", "day", "y", "wk", "rise", "dst", "t18", "forest", "town", "cust"]])
    return pd.concat(DD, ignore_index=True), pd.concat(EE, ignore_index=True)


def lam(D, E, grid=np.arange(-.5, 1.55, .05), **k):
    R = [_lam(D, E, grid=grid, off=q, **k) for q in (0, 10, 20)]; LL = np.mean([r[1] + r[3] for r in R], 0); i = LL.argmax(); return float(grid[i]), LL - LL.max(), R[0][2]


def _lam(D, E, lo=240, hi=780, step=30, grid=np.arange(-.5, 1.55, .05), key="rise", off=0):
    """how much of the change in sunrise the pattern follows: rate of a day * H(clock - L * (sunrise - 390)); H free, days free by sunrise bin"""
    s = lambda r: np.floor(r / 5).astype(int); S = np.sort(np.unique(s(D[key]))); De = np.bincount(np.searchsorted(S, s(D[key])), minlength=len(S)).astype(float); E = E[(E.clock >= lo) & (E.clock < hi)]; es = np.searchsorted(S, s(E[key])); Ns = np.bincount(es, minlength=len(S)).astype(float); mid = S * 5 + 2.5 - 390; t = np.arange(lo + 7.5, hi, 15); LL = []
    for L in grid:
        u = ((t[None] + off - L * mid[:, None]) // step).astype(int); b0 = u.min(); u -= b0; K = u.max() + 1; ue = np.clip(((np.floor((E.clock.values - lo) / 15) * 15 + lo + 7.5 + off - L * mid[es]) // step).astype(int) - b0, 0, K - 1); n = np.bincount(ue, minlength=K).astype(float); a = Ns / np.maximum(De, 1)
        for _ in range(25): H = n / np.maximum(np.bincount(u.ravel(), np.broadcast_to((a * De)[:, None], u.shape).ravel(), K), 1e-9); a = Ns / np.maximum(De * H[u].sum(1), 1e-9)
        LL.append(float((n[n > 0] * np.log(H[n > 0])).sum() + (Ns[Ns > 0] * np.log(a[Ns > 0])).sum()))
    LL = np.array(LL); i = LL.argmax(); return float(grid[i]), LL - LL.max(), int(len(E)), LL.max()


def planted(D, seed=0):
    """made-up cuts on the real days with a known answer: does lam() find it?"""
    G = np.random.default_rng(seed); t = np.arange(7.5, 1440, 15); out = {}
    for L in (0, .3, .7, 1):
        c = 540 + L * (D.rise.values - 390); r = .004 + .03 * np.exp(-((t[None] - c[:, None]) / 70) ** 2 / 2); i, j = np.nonzero(G.random(r.shape) < r); out[L] = round(lam(D, pd.DataFrame(dict(clock=t[j], rise=D.rise.values[i])))[0], 2)
    return out


def near(D, w=21):
    """days within w of a clock change; which one"""
    d = D.day.values.astype("datetime64[D]"); q = dst(d); f = np.zeros(len(D), int)
    for k in range(1, w + 1): f = np.where((f == 0) & (dst(d + k) != q), -k, f); f = np.where((f == 0) & (dst(d - k) != q), k, f)
    return f, np.where(D.day.dt.month <= 6, "spring", "fall")


def split(D, E, lo=0, hi=1440):
    """clock part f(t) and sun part g(t - sunrise), added together, half-hour steps, by EM"""
    B = 30; r = np.round(D.rise / 15).astype(int); S = np.sort(r.unique()); De = np.bincount(np.searchsorted(S, r), minlength=len(S)).astype(float); t = np.arange(0, 1440, 15); er = np.searchsorted(S, np.round(E.rise / 15).astype(int)); N = np.zeros((len(S), 96)); np.add.at(N, (er, (E.clock.clip(0, 1439.9) // 15).astype(int)), 1); u = ((t[None] + 7.5 - S[:, None] * 15) // B).astype(int); u -= u.min(); K = u.max() + 1; zero = np.floor((t[0] + 7.5 - S.max() * 15) / B); f = np.full(48, N.sum() / De.sum() / 96 / 2); g = np.full(K, f[0]); ft = t // 30; X = De[:, None] * np.ones(96)
    for _ in range(600): m = f[ft][None] + g[u]; q = N / np.maximum(m, 1e-12); f = f * np.bincount(np.broadcast_to(ft, N.shape).ravel(), q.ravel(), 48) / np.bincount(np.broadcast_to(ft, N.shape).ravel(), X.ravel(), 48); g = g * np.bincount(u.ravel(), q.ravel(), K) / np.maximum(np.bincount(u.ravel(), X.ravel(), K), 1e-9)
    return f * 96 / 24, pd.Series(g * 96 / 24, (np.arange(K) + zero) * B / 60)


def parts(D, E, by, it=400):
    """clock part and sun part with one shape each, and a size of each for every group: N ~ days * (A[group] f(t) + B[group] g(t - sunrise))"""
    lab = sorted(D[by].dropna().unique()); gi = {v: k for k, v in enumerate(lab)}; d, e = D[D[by].notna()], E[E[by].notna()]; r = np.round(d.rise / 15).astype(int); S = np.sort(r.unique()); De = np.zeros((len(lab), len(S))); np.add.at(De, (d[by].map(gi).values, np.searchsorted(S, r)), 1); N = np.zeros((len(lab), len(S), 96)); np.add.at(N, (e[by].map(gi).values, np.searchsorted(S, np.round(e.rise / 15).astype(int)), (e.clock.clip(0, 1439.9) // 15).astype(int)), 1)
    ft = np.arange(96) // 2; u = ((np.arange(96) * 15 + 7.5 - S[:, None] * 15) // 30).astype(int); z = u.min(); u -= z; K = u.max() + 1; hr = (np.arange(K) + z) / 2; allow = ((hr >= -1) & (hr < 9)).astype(float); f = np.full(48, 1 / 96); g = allow / allow.sum(); A = B = N.sum((1, 2)) / De.sum(1) / 2; X = De[:, :, None]
    for _ in range(it):
        a = A[:, None, None] * f[ft][None, None]; b = B[:, None, None] * g[u][None]; q = N / np.maximum(X * (a + b), 1e-12); q = np.where(X > 0, q, 0); wa, wb = X * a * q, X * b * q; A = wa.sum((1, 2)) / (De.sum(1) * 2 * f.sum()); f = np.bincount(ft, wa.sum((0, 1)), 48) / np.maximum(2 * (De.sum(1) * A).sum(), 1e-9); f /= f.sum() * 2; Y = np.einsum("gs,g,sk->k", De, B, np.eye(K)[u].sum(1)); g = np.bincount(np.broadcast_to(u, N.shape[1:]).ravel(), wb.sum(0).ravel(), K) / np.maximum(Y, 1e-9) * allow; k = (g * np.eye(K)[u].sum(1).mean(0)).sum(); g = g / k; ex = np.einsum("gs,sk,k->g", De, np.eye(K)[u].sum(1), g); B = wb.sum((1, 2)) / np.maximum(ex, 1e-9)
    sun = wb.sum((1, 2)); n = N.sum((1, 2)); return pd.DataFrame(dict(days=De.sum(1).astype(int), cuts=n.astype(int), sun=(sun / De.sum(1) * 1000).round(0), clock=((n - sun) / De.sum(1) * 1000).round(0), share=(sun / n).round(3)), index=lab), pd.Series(g * 2, hr)[lambda v: v > 0]


def tag(D, E):
    from pandas.tseries.holiday import USFederalHolidayCalendar as Q
    D["month"] = D.day.dt.month; D["trees"] = pd.cut(D.forest, [-1, .02, .2, .5, 1.01], labels=False); D["homes"] = pd.cut(D.cust, [0, 8e3, 25e3, 1e5, 1e9], labels=False); D["year"] = D.y; st = D.fips // 1000; reg = dict(desert=[4, 32, 35, 49], california=[6], northwest=[41, 53, 16, 30, 56], plains=[20, 31, 38, 46, 8], texas=[48, 40], south=[1, 5, 12, 13, 22, 28, 45, 47, 37, 21], midwest=[17, 18, 19, 26, 27, 29, 39, 55], east=[9, 10, 11, 23, 24, 25, 33, 34, 36, 42, 44, 50, 51, 54]); D["region"] = st.map({v: k for k, l in reg.items() for v in l}); H = Q().holidays("2018-01-01", "2025-12-31", return_name=True).to_dict(); big = D.day.map(H).fillna("").str.contains("Christmas|Thanksgiving|New Year|Independence|Labor|Memorial"); D["free"] = np.where(big, "big holiday", np.where(D.wk, "weekend", "working day")); D["warm"] = D.groupby(["month", D.fips // 1000]).t18.transform(lambda v: np.floor(v.rank(pct=True) * 3 - 1e-9)); D["lock"] = np.where(D.y.isin([2019, 2020]) & (D.month == 4), D.y.map({2019: "April 2019", 2020: "April 2020"}), None)
    c = ["month", "trees", "homes", "year", "region", "free", "warm", "lock"]; E = E.drop(columns=[x for x in c if x in E]).merge(D[["k"] + c], on="k"); E["size"] = pd.cut(E.n, [0, 15, 30, 60, 120, 1e9], labels=["10-15", "16-30", "31-60", "61-120", "121+"]).astype(str); return D, E


def q1b(w):
    ex = w == "explore"; D, E = calm(range(2018, 2022) if ex else range(2022, 2026), 0 if ex else 1); D, E = tag(D, E)
    for by in ("free", "month", "trees", "region", "homes", "warm", "lock", "year"): T, g = parts(D, E, by); print("==", by); print(T.to_string())
    print("sun part by hours after sunrise (share of it in each half hour)", {float(k): round(float(v), 3) for k, v in g.items()})
    for z in ("10-15", "16-30", "31-60", "61-120", "121+"): T, _ = parts(D.assign(one=1), E[E["size"] == z].assign(one=1), "one", 200); print("homes per cut", z, T.iloc[0].to_dict())


def q1(w):
    ex = w == "explore"; D, E = calm(range(2018, 2022) if ex else range(2022, 2026), 0 if ex else 1); print("calm county-days", len(D), "small cuts", len(E), "a day", round(len(E) / len(D), 3)); f, s = near(D); D["near"], D["side"] = f, s; E = E.merge(D[["k", "near", "side", "wk", "fips"]], on="k")
    print("planted answers, found:", planted(D[(D.near != 0)]))
    for nm, dq, eq in (("all days", np.ones(len(D), bool), np.ones(len(E), bool)), ("clock change, spring", (D.near != 0) & (D.side == "spring"), (E.near != 0) & (E.side == "spring")), ("clock change, fall", (D.near != 0) & (D.side == "fall"), (E.near != 0) & (E.side == "fall")), ("weekdays, clock changes", (D.near != 0) & ~D.wk, (E.near != 0) & ~E.wk), ("weekends, clock changes", (D.near != 0) & D.wk, (E.near != 0) & E.wk)):
        L, ll, n = lam(D[dq], E[eq]); g = np.arange(-.5, 1.55, .05); r = g[ll > -1.92]; print(f"{nm:26s} L = {L:.2f} ({r.min():.2f} to {r.max():.2f})  cuts {n}  clock-only worse by {-ll[10]:.1f}, sun-only by {-ll[30]:.1f}")
    print("cuts per 1,000 county-days and hour, by clock hour: weekday", [int(v) for v in np.bincount((E.clock[~E.wk] // 60).astype(int).clip(0, 23), minlength=24) / (~D.wk).sum() * 1000]); print("weekend", [int(v) for v in np.bincount((E.clock[E.wk] // 60).astype(int).clip(0, 23), minlength=24) / D.wk.sum() * 1000])
    for nm, a in (("weekday", False), ("weekend", True)): f, g = split(D[D.wk == a], E[E.wk == a]); g0 = g[(g.index >= -3) & (g.index < 14)]; print(nm, "sun part per 1,000 by hours after sunrise", {float(k): int(v * 1000) for k, v in g0[::2].items()})


def q2(w):
    X = pd.read_parquet(C / "fars.parquet"); X = X[(X.y >= 2015) & (X.y % 2 == (1 if w == "explore" else 0)) & X.day.notna() & X.h.between(0, 23) & X.m.between(0, 59)].reset_index(drop=True); F = o.fips(); Z = o.zone(F); X["i"] = np.searchsorted(F.fips.values, X.fips.values).clip(0, len(F) - 1); X = X[F.fips.values[X.i] == X.fips.values].reset_index(drop=True); cu = pd.read_parquet(O / "tab/2022.parquet", columns=["fips", "cust"]).groupby("fips").cust.first().reindex(F.fips).values; X["cust"] = cu[X.i]
    ds = dst(X.day.values) * (X.st.values != 4); base = (X.h * 60 + X.m + Z[X.i.values] * 60 - 60 * ds).values; lag = [0, -7, 7, -14, 14, -21, 21]; S = np.full((len(X), 7), np.nan)
    for y in sorted(X.y.unique()):
        G = np.load(O / f"grid/{y}.npy", mmap_mode="r"); j = np.nonzero(X.y.values == y)[0]; d0 = (X.day.values[j].astype("datetime64[D]") - np.datetime64(f"{y}-01-01")).astype(int)
        for k, l in enumerate(lag): st = d0 * 96 + l * 96 + base[j] // 15 - 1; g = (st >= 0) & (st < G.shape[1]); q = np.argsort(X.i.values[j][g]); a = np.full(g.sum(), np.nan); a[q] = G[X.i.values[j][g][q], st[g][q]]; S[j[g], k] = np.where(a == -2, np.nan, np.maximum(a, 0)) / X.cust.values[j][g]
    X["free"] = X.none.astype(bool) & ~X.signal.astype(bool); print("crashes", len(X), "at lights", int(X.signal.sum())); T = dict(lights=X.signal.astype(bool), stop=X.stop.astype(bool) & ~X.signal.astype(bool), none=X.free); np.save(C / f"q2_{w}.npy", S); X.to_parquet(C / f"q2_{w}.parquet")
    for lo, hi in ((.02, .05), (.05, .1), (.1, .2), (.2, 2), (.1, 2)):
        R = {}
        for k, m in T.items(): z = S[m.values]; h = (z >= lo) & (z < hi); ok = np.isfinite(z); c = int(h[:, 0].sum()); e = h[:, 1:].sum() / np.maximum(ok[:, 1:].sum(), 1) * ok[:, 0].sum(); R[k] = (c, round(float(e), 1), round(c / max(e, .1), 2))
        print(f"homes out {lo:.0%} to {hi:.0%}: crashes, usual number, ratio", R)
    d = X[X.dark.astype(bool)]; z = S[X.dark.astype(bool).values, 0]; print("police wrote 'light not working':", len(d), "with 5%+ of homes out", int((z >= .05).sum()), "1%+", int((z >= .01).sum()))


def q3(w):
    from scipy.spatial import cKDTree
    X = pd.read_parquet(C / "fars.parquet", columns=["fips", "day", "lat", "lon", "y", "road", "h"]); X = X[X.lat.notna() & X.lon.notna() & X.day.notna() & X.lat.between(24, 50) & (half(X.fips) == (0 if w == "explore" else 1))].drop_duplicates(["lat", "lon", "day"]).sort_values("day").reset_index(drop=True); a, b = np.radians(X.lat.values), np.radians(X.lon.values); P = 6371. * np.c_[np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)]; d = X.day.values.astype("datetime64[D]").astype(int); near, ring, W = [], [], 750
    for s in range(d.min(), d.max(), 365):
        i = np.nonzero((d >= s) & (d < s + 365))[0]; j = np.nonzero((d >= s) & (d < s + 365 + W))[0]
        if not len(i): continue
        A, B = cKDTree(P[i]), cKDTree(P[j])
        for r0, r1, box in ((0, .5, near), (3, 5, ring)):
            M = A.sparse_distance_matrix(B, r1, output_type="coo_matrix"); g = d[j[M.col]] - d[i[M.row]]; k = (M.data >= r0) & (g >= 0) & (g <= W) & (j[M.col] != i[M.row]); box.append(np.bincount(g[k], minlength=W + 1)[:W + 1])
    N, Q = np.sum(near, 0).astype(float), np.sum(ring, 0).astype(float); np.save(C / f"q3_{w}.npy", np.c_[N, Q]); print("crashes", len(X), "pairs within 500 m, 1 to 728 days", int(N[1:729].sum()), "ring", int(Q[1:729].sum())); ed = [1, 8, 15, 29, 57, 85, 127, 183, 239, 295, 351, 379, 435, 547, 659, 729]; big = N[183:729].sum() / Q[183:729].sum()
    print("same day", int(N[0]), "against usual", round(N[8:29].mean(), 1))
    for x, y in zip(ed[:-1], ed[1:]): n, q = N[x:y].sum(), Q[x:y].sum(); print(f"{x:4d} to {y - 1:4d} days: {n / (y - x):7.2f} a day, ratio to the ring {n / q / big:.3f} (+-{1.96 / np.sqrt(n):.3f})")


def q1z(w):
    """the frozen claims 1 to 4"""
    from joblib import Parallel, delayed
    ex = w == "explore"; D, E = calm(range(2018, 2022) if ex else range(2022, 2026), 0 if ex else 1); D, E = tag(D, E); D["near"], _ = near(D); D = D[D.free != "working day"].copy(); D["s4"] = D.month.map({5: "May-June", 6: "May-June", 7: "July-August", 8: "July-August", 10: "Oct-Nov", 11: "Oct-Nov"}).fillna("other"); E = E.merge(D[["k", "near", "s4"]], on="k"); print("free calm county-days", len(D), "cuts", len(E))
    def one(d, e): n = lam(d[d.near != 0], e[e.near != 0]); u = (e.clock - e.rise) / 60; k = len(d); up = ((u >= 1) & (u < 3)).sum() / 2; dn = ((u >= -4) & (u < -1)).sum() / 3; T, g = parts(d, e, "s4", 200); sh = float((T["sun"] * T.days).sum() / ((T["sun"] + T["clock"]) * T.days).sum()); return [n[0], up / dn, T["sun"]["Oct-Nov"] / T["sun"]["July-August"], T["sun"]["May-June"] / T["sun"]["July-August"], sh], n[2], T
    r, n, T = one(D, E); print(T.to_string()); F = np.sort(D.i.unique()); gd, ge = D.groupby("i").indices, E.merge(D[["k", "i"]], on="k").reset_index(drop=True); ie = ge.groupby("i").indices
    def boot(s): p = np.random.default_rng(s).choice(F, len(F)); return one(D.iloc[np.concatenate([gd[i] for i in p])], ge.iloc[np.concatenate([ie[i] for i in p if i in ie])])[0]
    B = np.array(Parallel(n_jobs=4)(delayed(boot)(s) for s in range(120))); q = np.quantile(B, [.025, .975], axis=0)
    for k, v, a, b in zip(("L at the clock changes", "after / before sunrise", "Oct-Nov / July-Aug", "May-June / July-Aug", "sun share"), r, *q): print(f"{k:24s} {v:.2f} ({a:.2f} to {b:.2f})")
    print("cuts within 21 days of a clock change", n); (OUT / f"q1_{w}.json").write_text(json.dumps(dict(value=[float(x) for x in r], low=q[0].tolist(), high=q[1].tolist(), n=n, days=len(D), cuts=len(E))))


if __name__ == "__main__": dict(q1=q1, q1b=q1b, q1z=q1z, q2=q2, q3=q3)[sys.argv[1]](sys.argv[2])
