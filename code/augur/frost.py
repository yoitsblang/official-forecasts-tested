"""Official frost dates (NOAA climate normals: the day after which another freeze has a chance of 10, 20 ... 90 percent) against what came. Plan: research/frost/PLAN.md

    python -m augur.frost get 1961 2026 | tables tab91 <archive.tar.gz> | tables tab81 <archive.tar.gz>     downloads (archives: ncei.noaa.gov/data/normals-annualseasonal)
    python -m augur.frost build tab81 1961 2020 | build tab91 1961 2020 | build tab91 2021 2026     one row per station and year (the last one is the exam file: opened once)
    python -m augur.frost practice | exam | attempts | seal
"""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "frost"; OUT = Path(__file__).resolve().parents[1] / "research" / "frost"; Q = [90, 80, 70, 60, 50, 40, 30, 20, 10]; JUL31, DEC31 = 212, 365
doy = lambda s: pd.to_datetime("2001/" + s.astype(str), format="%Y/%m/%d", errors="coerce").dt.dayofyear


def get(y0="1961", y1="2026"):
    """daily lowest temperatures of US stations, flagged values removed, one small file a year"""
    import io, re, urllib.request as u
    B = "https://noaa-ghcn-pds.s3.amazonaws.com/"; G = lambda x: u.urlopen(u.Request(x, headers={"User-Agent": "ResearchClient/1.0"}), timeout=60).read(); (D / "raw").mkdir(parents=True, exist_ok=True)
    for y in range(int(y0), int(y1) + 1):
        L = []
        for k in re.findall(r"<Key>([^<]+\.parquet)</Key>", G(f"{B}?list-type=2&prefix=parquet/by_year/YEAR={y}/ELEMENT=TMIN/").decode()):
            d = pd.read_parquet(io.BytesIO(G(B + k.replace("=", "%3D")))); d.columns = [c.upper() for c in d.columns]; q = d.Q_FLAG.isna() | d.Q_FLAG.astype(str).str.strip().isin(["", "None"]); L.append(d[q & d.ID.str.startswith("US")][["ID", "DATE", "DATA_VALUE"]])
        d = pd.concat(L); d["doy"] = pd.to_datetime(d.DATE.astype(str)).dt.dayofyear.astype("int16"); d["t"] = pd.to_numeric(d.DATA_VALUE).astype("int16"); d[["ID", "doy", "t"]].to_parquet(D / "raw" / f"{y}.parquet", index=False); print(y, len(d), flush=True)


def tables(w, path):
    """freeze days of one edition of the normals (w = tab91 or tab81) from the downloaded archive of station files"""
    import csv, io, tarfile
    Z, R = tarfile.open(path), []
    for m in Z:
        n = m.name.split("/")[-1]
        if not (n.startswith("US") and n.endswith(".csv")): continue
        r = list(csv.reader(io.TextIOWrapper(Z.extractfile(m), encoding="utf8", errors="replace")))
        if len(r) < 2: continue
        d = dict(zip([c.strip().strip('"').upper() for c in r[0]], r[1])); q = {k: d.get(k) for k in ("STATION", "NAME", "LATITUDE", "LONGITUDE", "ELEVATION")}
        for c, v in d.items():
            if c.startswith(("ANN-TMIN-PRBLST-T32FP", "ANN-TMIN-PRBFST-T32FP")) and "FLAG" not in c and "ATTR" not in c: q[("L" if "LST" in c else "F") + c[-2:]] = v.strip()
        R.append(q)
    pd.DataFrame(R).to_parquet(D / f"{w}.parquet"); print(w, len(R))


def table(w):
    """the official days as day numbers; only stations with all nine chances in both seasons or in one of them"""
    d = pd.read_parquet(D / f"{w}.parquet").set_index("STATION"); o = pd.DataFrame({"name": d.NAME, "lat": pd.to_numeric(d.LATITUDE), "lon": pd.to_numeric(d.LONGITUDE), "elev": pd.to_numeric(d.ELEVATION, errors="coerce")})
    for k in "LF":
        for q in Q: o[f"{k}{q}"] = doy(d[f"{k}{q}"])
        c = [f"{k}{q}" for q in Q]; bad = o[c].isna().any(axis=1) | (o[c].diff(axis=1).iloc[:, 1:] < 0).any(axis=1) if k == "L" else o[c].isna().any(axis=1) | (o[c].diff(axis=1).iloc[:, 1:] > 0).any(axis=1); o.loc[bad, c] = np.nan
    return o[(o.L50.notna() | o.F50.notna()) & o.lat.between(24, 50) & o.lon.between(-125, -66)]


def season(M, S, k):
    """M: stations x 365 days in tenths of a degree (nan = no reading). Returns day of last (first) freeze and whether the window is complete"""
    d = np.arange(1, 366)[None, :]; lo, hi = (S.L90 - 45, S.L10 + 45) if k == "L" else (S.F10 - 45, S.F90 + 45); a, b = (1, JUL31) if k == "L" else (JUL31 + 1, DEC31); lo, hi = lo.clip(a, b).to_numpy()[:, None], hi.clip(a, b).to_numpy()[:, None]
    w = (d >= lo) & (d <= hi); have = np.isfinite(M); cov = (have & w).sum(1) / w.sum(1).clip(1); run = np.zeros(len(M)); mx = np.zeros(len(M))
    for j in range(365): run = np.where(w[:, j] & ~have[:, j], run + 1, 0); mx = np.maximum(mx, run)
    f = (M <= 0) & (d >= a) & (d <= b)
    day = np.where(f.any(1), (365 - np.argmax(f[:, ::-1], axis=1)) if k == "L" else np.argmax(f, axis=1) + 1, 0 if k == "L" else 366); return day, (cov >= .9) & (mx <= 5) & S[f"{k}50"].notna().to_numpy()


def build(w, y0, y1):
    T = table(w); ix = {s: i for i, s in enumerate(T.index)}; R = []
    for y in range(int(y0), int(y1) + 1):
        r = pd.read_parquet(D / "raw" / f"{y}.parquet"); r = r[r.ID.isin(ix)]; g = r.doy.to_numpy(); g = g - ((y % 4 == 0) & (g > 59)); M = np.full((len(T), 365), np.nan, "float32"); M[r.ID.map(ix).to_numpy(), g - 1] = r.t.to_numpy(); L, a = season(M, T, "L"); F, b = season(M, T, "F")
        cold = np.nanmean(np.where(np.isfinite(M[:, :59]), M[:, :59], np.nan), axis=1); R.append(pd.DataFrame({"st": T.index, "y": y, "L": np.where(a, L, np.nan), "F": np.where(b, F, np.nan), "janfeb": cold}))
    o = pd.concat(R); o = o[o.L.notna() | o.F.notna()]; o.to_parquet(D / f"out_{w}_{y0}_{y1}.parquet", index=False); print(w, y0, y1, "stations", len(T), "rows", len(o), "spring", int(o.L.notna().sum()), "fall", int(o.F.notna().sum()))


def share(o, T, k):
    """share of station-years with a freeze after the official spring day (before the official fall day), for each official chance"""
    z = o[o[k].notna()].join(T, on="st", rsuffix="_t"); z = z[z[f"{k}50"].notna()]; H = pd.DataFrame({q: (z[k] > z[f"{k}{q}"]) if k == "L" else (z[k] < z[f"{k}{q}"]) for q in Q}); H["y"] = z.y.to_numpy(); return H, z


def practice():
    T = table("tab81"); o = pd.read_parquet(D / "out_tab81_1961_2020.parquet")
    for k, n in (("L", "spring: freeze after the day"), ("F", "fall: freeze before the day")):
        for a, b in ((1981, 2010), (2011, 2020)):
            H, z = share(o[o.y.between(a, b)], T, k); print(n, a, b, "rows", len(H), (H[Q].mean() * 100).round(1).to_dict())
        print("  by year at 10%", (H.groupby("y")[10].mean() * 100).round(1).to_dict(), " at 50%", (H.groupby("y")[50].mean() * 100).round(0).to_dict())

def kernel(T, km=250):
    """weights between stations: near ones count, far ones do not (bell of 250 km, 300 m of height count like 250 km)"""
    r = np.radians(T[["lat", "lon"]].to_numpy("float64")); x = np.c_[np.cos(r[:, 0]) * np.cos(r[:, 1]), np.cos(r[:, 0]) * np.sin(r[:, 1]), np.sin(r[:, 0])] * 6371; h = T.elev.fillna(0).to_numpy() / 300 * km; X = np.c_[x, h].astype("float32"); n = (X ** 2).sum(1)
    W = np.exp(-np.maximum(n[:, None] + n[None, :] - 2 * X @ X.T, 0) / (2 * km ** 2)); W[W < .02] = 0; return W


class Field:
    """yearly departures from the official 50% day, at every station and smoothed over its neighbours"""
    def __init__(self, T, o, k):
        self.T, self.k = T[T[f"{k}50"].notna()], k; o = o[o.st.isin(self.T.index)]; self.W = kernel(self.T); ym = o.pivot(index="st", columns="y", values=k).reindex(self.T.index); self.y = ym.columns.to_numpy(); self.obs = ym.to_numpy()
        A = np.clip(self.obs - self.T[f"{k}50"].to_numpy()[:, None], -45, 45); self.A = A; self.S = self.smooth(A); c = o.pivot(index="st", columns="y", values="janfeb").reindex(self.T.index); c = c.sub(c.loc[:, 1981:2010].mean(axis=1), axis=0) / 10; self.C = self.smooth(c.to_numpy())

    def smooth(self, A):
        m = np.isfinite(A).astype("float32"); return (self.W @ np.nan_to_num(A).astype("float32")) / np.maximum(self.W @ m, 1e-3) + np.where(self.W @ m > .5, 0, np.nan)

    def shift(self, y, how):
        """days to move the whole table for year y, from years before y only"""
        past = self.y < y; yrs, S = self.y[past], self.S[:, past]
        if how[0] == "level": u = yrs >= y - how[1]; return np.nanmean(S[:, u], axis=1) * how[2]
        u = yrs >= y - how[1]; x = yrs[u] - (y if how[0] == "trend" else y); Z = S[:, u]; ok = np.isfinite(Z); xm = np.where(ok, x, np.nan); mx = np.nanmean(xm, axis=1, keepdims=True); my = np.nanmean(Z, axis=1, keepdims=True); b = np.nansum((xm - mx) * (Z - my), axis=1) / np.maximum(np.nansum((xm - mx) ** 2, axis=1), 1); return (my[:, 0] - mx[:, 0] * b * how[2])

    def winter(self, y, base, oni, lam):
        """what January and February (and the Pacific) add on top of the base shift: one ridge line per station from its neighbourhood's earlier years"""
        past = (self.y < y) & (self.y >= 1961); t = self.y[past].astype(float); S, C = self.S[:, past], self.C[:, past]; now = self.C[:, self.y == y]
        if now.shape[1] == 0: return base
        tt = (t - t.mean()) / 10; det = lambda M: M - np.nanmean(M, axis=1, keepdims=True) - tt[None, :] * (np.nansum(M * tt, axis=1, keepdims=True) / np.sum(tt ** 2)); s, c = np.nan_to_num(det(S)), np.nan_to_num(det(C)); e = np.array([oni.get(int(v), 0) for v in t]); g = c * 0 + e
        a11, a22, a12 = (c * c).sum(1) + lam, (g * g).sum(1) + lam, (c * g).sum(1); b1, b2 = (c * s).sum(1), (g * s).sum(1); dt = a11 * a22 - a12 ** 2; w1, w2 = (a22 * b1 - a12 * b2) / dt, (a11 * b2 - a12 * b1) / dt
        M = C; m = np.nanmean(M, axis=1); sl = np.nansum((M - m[:, None]) * tt, axis=1) / np.sum(tt ** 2); cn = now[:, 0] - m - sl * (y - t.mean()) / 10; return base + np.nan_to_num(cn) * w1 + oni.get(int(y), 0) * w2


def loss(F, y, sh, cap=True):
    """mean pinball loss over the nine chances, one value per station with an outcome"""
    j = np.where(F.y == y)[0][0]; ob = F.obs[:, j]; q = F.T[[f"{F.k}{p}" for p in Q]].to_numpy() + np.asarray(sh).reshape(-1, 1); tau = np.array([1 - p / 100 if F.k == "L" else p / 100 for p in Q]); ok = np.isfinite(ob) & np.isfinite(q).all(1); e = ob[ok, None] - q[ok]
    e = np.clip(e, -60, 60) if cap else e; return np.maximum(tau * e, (tau - 1) * e).mean(1), ok


def oni():
    d = pd.read_csv(D / "oni.txt", sep=r"\s+"); return d[d.SEAS == "DJF"].set_index("YR").ANOM.to_dict()


HOWS = [("level", 10, 1), ("level", 15, 1), ("level", 20, 1), ("trend", 30, 1), ("trend", 40, 1), ("trend", 50, 1), ("trend", 30, .5), ("trend", 40, .5), ("trend", 50, .5)]


def tune():
    T = table("tab81"); o = pd.read_parquet(D / "out_tab81_1961_2020.parquet"); E = oni()
    for k in "LF":
        F = Field(T, o, k); base = {y: loss(F, y, np.zeros(len(F.T)))[0].mean() for y in range(2011, 2021)}; print(k, "official loss by year", {y: round(float(v), 2) for y, v in base.items()})
        def line(name, f): g = {y: 1 - loss(F, y, f(y))[0].mean() / base[y] for y in base}; m = 1 - np.mean([(1 - g[y]) * base[y] for y in base]) / np.mean(list(base.values())); print(f"  {name:<28} gain {m * 100:5.1f}%  years better {sum(v > 0 for v in g.values())}/10 ", {y % 100: round(float(v) * 100) for y, v in g.items()}, flush=True)
        for h in HOWS: line(str(h), lambda y: F.shift(y, h))
        for h in (("trend", 40, 1), ("trend", 50, 1)):
            for lam in ((20, 100) if k == "L" else ()): line(f"winter {h[1]} lam {lam}", lambda y: F.winter(y, F.shift(y, h), E, lam)); line(f"winter {h[1]} lam {lam} no ONI", lambda y: F.winter(y, F.shift(y, h), {}, lam))


STATE = lambda n: n.str.extract(r",\s*([A-Z]{2})(?:\s+US)?\s*$")[0]
FIX = {"F": ("trend", 40, 1), "L": ("trend", 50, 1)}


def exam():
    """one look at 2021 to 2026"""
    rng = np.random.default_rng(3); R = {}; T8, T9 = table("tab81"), table("tab91"); a, b, h = pd.read_parquet(D / "out_tab81_1961_2020.parquet"), pd.read_parquet(D / "out_tab91_2021_2026.parquet"), pd.read_parquet(D / "out_tab91_1961_2020.parquet"); E = oni()
    for k, n in (("L", "spring"), ("F", "fall")):
        H0, _ = share(a[a.y >= 2011], T8, k); H, z = share(b, T9, k); r = {"rows": len(H), "stations": int(z.st.nunique()), "share": (H[Q].mean() * 100).round(1).to_dict(), "by_year_10": (H.groupby("y")[10].mean() * 100).round(1).to_dict(), "by_year_50": (H.groupby("y")[50].mean() * 100).round(1).to_dict(), "rows_by_year": H.y.value_counts().sort_index().to_dict()}
        J = pd.concat([H0, H]); g = J.groupby("y")[Q].agg("sum"); m = J.groupby("y").size().to_numpy(); G = g.to_numpy(float); i = rng.integers(0, len(G), (4000, len(G))); B = G[i].sum(1) / m[i].sum(1)[:, None] * 100; r["years_2011_2026"] = {q: [round(float(J[q].mean() * 100), 1), *np.quantile(B[:, c], [.025, .975]).round(1).tolist()] for c, q in enumerate(Q)}
        i6 = rng.integers(0, 6, (4000, 6)); G6 = H.groupby("y")[Q].sum().to_numpy(float); m6 = H.groupby("y").size().to_numpy(); B6 = G6[i6].sum(1) / m6[i6].sum(1)[:, None] * 100; r["range_6_years"] = {q: np.quantile(B6[:, c], [.025, .975]).round(1).tolist() for c, q in enumerate(Q) if q in (10, 50, 90)}
        r["days_off_median"] = round(float((z[k] - z[f"{k}50"]).median()), 1); r["state_10"] = (H[10].groupby(STATE(z.name).to_numpy()).agg(["mean", "size"]).query("size >= 200")["mean"] * 100).round(1).sort_values().to_dict(); r["kind_10_50"] = {t: [round(float(v[10].mean() * 100), 1), round(float(v[50].mean() * 100), 1), len(v)] for t, v in H.groupby(z.st.str[:3].to_numpy())}
        F = Field(T9, pd.concat([h, b]), k); L = {}; w = {}
        for y in range(2021, 2027):
            if not np.isfinite(F.obs[:, F.y == y]).any(): continue
            sh = F.shift(y, FIX[k]); l0, ok = loss(F, y, np.zeros(len(F.T))); l1, _ = loss(F, y, sh); keep = {"official": l0, "ours": l1}
            if k == "L": keep["winter"] = loss(F, y, F.winter(y, F.shift(y, ("trend", 50, 1)), E, 20))[0]
            L[y] = {c: round(float(v[:].mean()), 3) for c, v in keep.items()}; j = np.where(F.y == y)[0][0]; ob = F.obs[ok, j]; w[y] = {q: ((ob > (F.T[f"L{q}"].to_numpy() + sh)[ok]) if k == "L" else (ob < (F.T[f"F{q}"].to_numpy() + sh)[ok])) for q in (10, 50, 90)}
        r["loss"] = L; r["ours_share"] = {q: round(float(np.concatenate([w[y][q] for y in w]).mean() * 100), 1) for q in (10, 50, 90)}; M = pd.DataFrame(L).T
        r["gain"] = {c: [round(float(1 - M[c].mean() / M.official.mean()) * 100, 1), int((M[c] < M.official).sum())] for c in M.columns if c != "official"}; R[n] = r
        for x, v in r.items(): print(n, x, v)
    (OUT / "results_exam.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf8")


SOUTH, NORTH = ["AL", "AR", "GA", "TN", "SC", "KY", "OK", "NC", "MS", "LA", "TX", "FL", "VA"], ["ME", "NH", "VT", "MA", "CT", "RI", "NY", "PA", "NJ", "MI", "WI", "MN", "IA", "IL", "IN", "OH", "ND", "SD", "NE", "KS"]


def attempts():
    """after the exam: can the result be broken? K1 definition, K2 complete stations, K3 equal areas, K4 without 2026, K5 regions with ranges by year, K6 same states in both editions, K7 simple rivals, K8 fall by month of the official day"""
    rng = np.random.default_rng(5); R = {}; T8, T9 = table("tab81"), table("tab91"); a, b, h = pd.read_parquet(D / "out_tab81_1961_2020.parquet"), pd.read_parquet(D / "out_tab91_2021_2026.parquet"), pd.read_parquet(D / "out_tab91_1961_2020.parquet"); f = lambda H: {q: round(float(H[q].mean() * 100), 1) for q in (10, 50, 90)}
    for k, n in (("L", "spring"), ("F", "fall")):
        r = {}; Hi, _ = share(h[h.y.between(1991, 2020)], T9, k); r["K1 inside 1991-2020"] = f(Hi); H, z = share(b, T9, k); H0, z0 = share(a[a.y >= 2011], T8, k); c = z.groupby("st").y.transform("nunique"); r["K2 stations with every year 2021-25"] = [f(H[(z[z.y < 2026].groupby("st").y.nunique().reindex(z.st) == 5).to_numpy()]), int((c >= 5).sum())]
        cell = (z.lat // 2).astype(int).astype(str) + "_" + (z.lon // 2.5).astype(int).astype(str); w = 1 / H.groupby([cell.to_numpy(), "y"])[10].transform("size"); r["K3 equal areas"] = {q: round(float((H[q] * w).sum() / w.sum() * 100), 1) for q in (10, 50, 90)}; r["K4 without 2026"] = f(H[H.y < 2026])
        st, s0 = STATE(z.name).to_numpy(), STATE(z0.name).to_numpy(); J, js = pd.concat([H0, H]), np.r_[s0, st]
        for nm, S in (("South", SOUTH), ("North", NORTH), ("West", None)):
            m = np.isin(js, S) if S else ~np.isin(js, SOUTH + NORTH); g = J[m].groupby("y"); G, N = g[[10, 50]].sum().to_numpy(float), g.size().to_numpy(); i = rng.integers(0, len(G), (4000, len(G))); B = G[i].sum(1) / N[i].sum(1)[:, None] * 100; r[f"K5 {nm} 2011-26"] = {q: [round(float(J[m][q].mean() * 100), 1), *np.quantile(B[:, j], [.025, .975]).round(1).tolist()] for j, q in enumerate((10, 50))}; r[f"K5 {nm} 2021-26"] = f(H[np.isin(st, S) if S else ~np.isin(st, SOUTH + NORTH)])
        x = pd.DataFrame({"a": H0[50].groupby(s0).mean(), "b": H[50].groupby(st).mean(), "n": H[50].groupby(st).size()}).query("n >= 200"); r["K6 states, old edition against new, rank correlation at 50%"] = [round(float(x.a.corr(x.b, method="spearman")), 2), len(x)]
        F = Field(T9, pd.concat([h, b]), k); L = {}
        for how in (("level", 10, 1), ("level", 15, 1), ("level", 20, 1), ("trend", 30, 1), ("trend", 40, 1), ("trend", 50, 1), ("trend", 40, .5)):
            v = {y: (loss(F, y, np.zeros(len(F.T)))[0].mean(), loss(F, y, F.shift(y, how))[0].mean()) for y in range(2021, 2027)}; L[str(how)] = [round((1 - sum(q[1] for q in v.values()) / sum(q[0] for q in v.values())) * 100, 1), sum(q[1] < q[0] for q in v.values())]
        r["K7 gain over the official table, years better of 6"] = L; r["K7 shift 2027 days (10th, 50th, 90th station)"] = np.nanquantile(F.shift(2027, FIX[k]), [.1, .5, .9]).round(1).tolist(); mo = pd.cut(z[f"{k}50"], [0, 59, 90, 120, 151, 212, 273, 304, 334, 366], labels=["Jan-Feb", "Mar", "Apr", "May", "Jun-Jul", "Aug-Sep", "Oct", "Nov", "Dec"]); r["K8 by month of the official 50% day"] = {str(m): f(v) | {"n": len(v)} for m, v in H.groupby(mo.to_numpy(), observed=True) if len(v) > 200}
        d = (z[k] - z[f"{k}50"]); r["days from the official 50% day, median by year"] = d.groupby(z.y).median().to_dict(); R[n] = r
        for x, v in r.items(): print(n, x, v)
    (OUT / "results_attempts.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf8")


day = lambda n: (pd.Timestamp("2001-01-01") + pd.Timedelta(days=int(round(n)) - 1)).strftime("%b ") + str((pd.Timestamp("2001-01-01") + pd.Timedelta(days=int(round(n)) - 1)).day)
CITY = {"USW00094846": "Chicago O'Hare", "USW00094728": "New York, Central Park", "USW00013739": "Philadelphia", "USW00003017": "Denver airport", "USW00014922": "Minneapolis", "USW00014739": "Boston", "USW00013874": "Atlanta", "USW00003947": "Kansas City", "USW00013897": "Nashville", "USW00013994": "St. Louis",
        "USW00094847": "Detroit", "USW00094823": "Pittsburgh", "USW00024233": "Seattle", "USW00014839": "Milwaukee", "USW00093819": "Indianapolis", "USW00014820": "Cleveland", "USW00024131": "Boise", "USW00013967": "Oklahoma City", "USW00024127": "Salt Lake City", "USW00014821": "Columbus", "USW00093821": "Louisville", "USW00013743": "Washington National"}


def cities():
    """first freeze of 2021 to 2026 in big cities: official 50% day, ours made before each fall, what came"""
    T9 = table("tab91"); b, h = pd.read_parquet(D / "out_tab91_2021_2026.parquet"), pd.read_parquet(D / "out_tab91_1961_2020.parquet"); F = Field(T9, pd.concat([h, b]), "F"); sh = {y: dict(zip(F.T.index, F.shift(y, FIX["F"]))) for y in range(2021, 2028)}; off = our = n = 0
    for i, nm in CITY.items():
        if i not in T9.index: print("not in table", nm); continue
        z = b[(b.st == i) & b.F.notna()].set_index("y").F; r = pd.read_parquet(D / "raw" / "2026.parquet", filters=[("ID", "==", i)]); c26 = r[(r.doy > JUL31) & (r.t <= 0)].doy.min(); e0 = [abs(v - T9.F50[i]) for v in z]; e1 = [abs(v - T9.F50[i] - sh[y][i]) for y, v in z.items()]; off += sum(e0); our += sum(e1); n += len(e0)
        print(f"{nm:<24} official {day(T9.F50[i])}  came {[day(v) if v < 366 else 'none' for v in z]} {list(z.index)}  2026 so far {day(c26) if c26 == c26 else 'none by Dec ' + str(day(r.doy.max()))}  ours 2027 {day(T9.F50[i] + sh[2027][i])}  days off: official {np.mean(e0):.1f} ours {np.mean(e1):.1f}")
    print("all cities, mean days off", round(off / n, 1), round(our / n, 1), n)


def seal():
    """first freeze of fall 2027 for every town of the table; the official spring days stand"""
    import datetime, hashlib
    T9 = table("tab91"); b, h = pd.read_parquet(D / "out_tab91_2021_2026.parquet"), pd.read_parquet(D / "out_tab91_1961_2020.parquet"); F = Field(T9, pd.concat([h, b]), "F"); sh = pd.Series(F.shift(2027, FIX["F"]), F.T.index).round(1); f = OUT.parents[1] / "ledger" / "world2027" / "frost_2027.json"; assert not f.exists()
    d = {"made": datetime.datetime.now().strftime("%Y-%m-%d %H:%M ET"), "what": "days to add to every official first-freeze day (NOAA normals 1991-2020, 32 F) for fall 2027, from the trend of 1987 to 2026 around each station; spring: the official days as they are", "score": "python -m augur.frost, station-years complete as in research/frost/PLAN.md, each January; together after the falls of 2027, 2028 and 2029 (shift made anew each December from the same rule)",
         "claims": ["falls 2027 to 2029 together: a freeze by the official 50% day in fewer than 45% of the station-years", "ours has the lower mean pinball loss over the nine chances, falls 2027 to 2029 together", "a freeze by our 50% day in 35 to 60%", "springs 2027 to 2029 together: a freeze after the official 50% day in 38 to 58%, after the 10% day in 4 to 14%"], "shift_fall_2027": {k: float(v) for k, v in sh.dropna().items()}}
    f.write_text(json.dumps(d), encoding="utf8"); x = hashlib.sha256(f.read_bytes()).hexdigest(); open(f.parent / "seals.txt", "a", encoding="utf8").write(f"{d['made']} {f.name} {x}\n"); print(x[:12], len(d["shift_fall_2027"]), "towns, median", sh.median())


def site():
    """the town finder of the predictions site: official days and ours for 2027 (from the sealed file)"""
    import re
    T = table("tab91"); J = json.loads((OUT.parents[1] / "ledger/world2027/frost_2027.json").read_text(encoding="utf8"))["shift_fall_2027"]; S = json.loads((OUT.parents[1] / "page_predictions/roads.json").read_text(encoding="utf8"))["states"]; st = STATE(T.name); R = []
    def nm(x):
        x = re.sub(r",\s*[A-Z]{2}(\s+US)?\s*$", "", x).title(); x = re.sub(r"\b(Intl|Rgnl|Muni|Municipal|Regional|International|Co|Metro)? ?(Ap|Airport|Arpt)\b", " airport", x); x = re.sub(r"\b(\d+(?:\.\d+)?) (Nne|Nnw|Ene|Ese|Sse|Ssw|Wsw|Wnw|Ne|Nw|Se|Sw|N|S|E|W)\b", lambda m: f"{m[1]} mi {m[2].upper()}", x); return re.sub(r"\s+", " ", x).strip()
    for i, r in T.iterrows():
        if st[i] not in S or r.F50 != r.F50 or i not in J: continue
        L = [day(r.L50), day(r.L10)] if r.L50 == r.L50 else ["", ""]; R.append([st[i], nm(r["name"]), "", "", *L, day(r.F50), day(r.F50 + J[i]), day(r.F10), day(max(r.F10 + J[i], 213)), round(float(r.lat), 3), round(float(r.lon), 3)])
    R.sort(key=lambda q: (q[0], q[1])); f = OUT.parents[1] / "page_predictions/frost.json"; f.write_text(json.dumps({"states": {k: S[k] for k in sorted({q[0] for q in R})}, "rows": R}, separators=(",", ":"), ensure_ascii=False), encoding="utf8"); print(len(R), f.stat().st_size, [q for q in R if q[0] == "CT"][:4], [q for q in R if "Hare" in q[1]])



if __name__ == "__main__":
    a = sys.argv[1]; globals()[a](*sys.argv[2:])
