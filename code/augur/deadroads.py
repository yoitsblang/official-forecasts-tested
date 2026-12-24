"""Where the next deadly crash comes: 24 years of US road deaths on a map (FARS 2001-2024).   python -m augur.deadroads table"""
import sys, zipfile, json
import numpy as np, pandas as pd
from pathlib import Path
from .paths import DATA
D = DATA / "fars"; OUT = Path("research/deadroads"); KM = 111.32


def year(y):
    z = zipfile.ZipFile(D / f"{y}.zip"); f = {x.lower().split("/")[-1]: x for x in z.namelist()}; a = pd.read_csv(z.open(f["accident.csv"]), encoding="latin1", low_memory=False); a.columns = [c.upper().replace("ï»¿".upper(), "").replace("ï»¿", "").strip("\"") for c in a]
    v = pd.read_csv(z.open(f["vehicle.csv"]), encoding="latin1", low_memory=False, usecols=lambda c: c.upper().replace("ï»¿".upper(), "").strip("\"") in ("ST_CASE", "VSPD_LIM", "VNUM_LAN", "SP_LIMIT", "NO_LANES")); v.columns = [c.upper().replace("ï»¿".upper(), "").strip("\"") for c in v]; o = pd.DataFrame(dict(year=y, case=a.ST_CASE, state=a.STATE, county=a.COUNTY, city=a.CITY, lat=pd.to_numeric(a.LATITUDE, errors="coerce"), lon=pd.to_numeric(a.LONGITUD, errors="coerce"), deaths=a.FATALS, peds=a.PEDS, road=a.TWAY_ID.astype(str).str.upper().str.strip(), route=a.ROUTE, hour=a.HOUR, light=a.LGT_COND, junction=a.get("REL_JUNC", a.get("RELJCT2"))))
    if "ROAD_FNC" in a: o["urban"] = a.ROAD_FNC.between(11, 19).astype(int); o["klass"] = a.ROAD_FNC.map({1: 1, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 11: 1, 12: 2, 13: 3, 14: 4, 15: 5, 16: 7})
    else: o["urban"] = (a.RUR_URB == 2).astype(int); o["klass"] = a.FUNC_SYS.where(a.FUNC_SYS <= 7)
    if "VSPD_LIM" in v: s = v[v.VSPD_LIM < 90].groupby("ST_CASE").VSPD_LIM.max(); l = v[v.VNUM_LAN.between(1, 7)].groupby("ST_CASE").VNUM_LAN.max(); o["limit"] = o.case.map(s); o["lanes"] = o.case.map(l)
    else: o["limit"] = a.SP_LIMIT.where(a.SP_LIMIT < 90); o["lanes"] = a.NO_LANES.where(a.NO_LANES.between(1, 7))
    return o


def table():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex: d = pd.concat(ex.map(year, range(2001, 2025)), ignore_index=True)
    d["ok"] = d.lat.between(17.5, 72) & d.lon.between(-180, -60) & ~((d.lat % 1 == 0) & (d.lon % 1 == 0)); d.to_parquet(D / "points.parquet"); print(d.groupby("year").agg(crashes=("ok", "size"), deaths=("deaths", "sum"), placed=("ok", "mean"), limit=("limit", lambda s: s.notna().mean()), klass=("klass", lambda s: s.notna().mean())).round(3).to_string()); return d


def cells(d, km):
    """grid squares km wide; the width in degrees follows the latitude row"""
    r = np.floor(d.lat * KM / km).astype("int64"); w = np.cos(np.radians((r + .5) * km / KM)); return r * 100000 + np.floor((d.lon + 180) * KM * w / km).astype("int64") % 100000


def feats(d, T, km=.5):
    """one row per square with a deadly crash since 2001 and up to T; only crashes up to T are used"""
    H = d[d.ok & (d.year <= T)].copy(); H["c"] = cells(H, km); H["age"] = T - H.year; n = T - 2000; g = H.groupby("c"); f = pd.DataFrame(dict(years=n, all=g.size() / n)); one = lambda m: H[m].groupby("c").size().reindex(f.index).fillna(0)
    for a, b in ((0, 0), (1, 2), (3, 4), (5, 7), (8, 11)): f[f"a{a}_{b}"] = one(H.age.between(a, b)) / (b - a + 1)
    f["old"] = one(H.age >= 5) / max(n - 5, 1); f["five"] = one(H.age < 5); f["count"] = f["all"] * n; w = .5 ** (H.age / 8); f["decay"] = w.groupby(H.c).sum() / (.5 ** (np.arange(n) / 8)).sum(); f["last"] = g.age.min(); f["dpc"] = g.deaths.mean()
    H["ped"] = (H.peds > 0).astype(float); H["night"] = (H.light != 1).astype(float)
    for c in ("ped", "night", "urban"): f[c] = g[c].mean()
    f["klass"] = g.klass.min(); f["limit"] = g.limit.max(); f["lanes"] = g.lanes.max(); r = f.index.values // 100000; k = f.index.values % 100000; f["row"] = r; f["lat"] = (r + .5) * km / KM
    # neighbours: squares 1, 2 to 3 and 4 to 8 steps away, all years and the last five
    from scipy.spatial import cKDTree
    x = np.c_[r * km, (k + .5) * km]; tr = cKDTree(np.c_[H.lat * KM, (H.lon + 180) * KM * np.cos(np.radians((np.floor(H.lat * KM / km) + .5) * km / KM))]); q = np.c_[(r + .5) * km, x[:, 1]]; new = cKDTree(tr.data[(H.age < 5).values]); own = f["count"].values
    for R in (.75, 1.5, 4.): f[f"near{R}"] = (tr.query_ball_point(q, R, return_length=True) - own) / n; f[f"near5_{R}"] = (new.query_ball_point(q, R, return_length=True) - f.five.values) / 5
    # the same named road in the same county: deadly crashes per square touched
    H["rk"] = H.state * 1000 + H.county; H["rn"] = H.rk.astype(str) + "|" + H.road.str.replace(r"[^A-Z0-9]", "", regex=True); q = H.groupby("rn").agg(n=("c", "size"), m=("c", "nunique")); H["rint"] = H.rn.map(q.n / q.m); H["rn_n"] = H.rn.map(q.n); f["road_rate"] = H.groupby("c").rint.max(); f["road_n"] = H.groupby("c").rn_n.max() / n
    cy = H.groupby("rk").size() / n; c5 = H[H.age < 5].groupby("rk").size() / 5; f["cty"] = g.rk.first(); f["cty_rate"] = f.cty.map(cy); f["cty_trend"] = f.cty.map(c5).fillna(0) / f.cty_rate; f["state"] = f.cty // 1000; return f


def answers(d, f, T, km=.5, n=5):
    F = d[d.ok & d.year.between(T + 1, T + n)]; c = cells(F, km); return pd.Series(1, c.values).groupby(level=0).size().reindex(f.index).fillna(0), len(F)


def caught(score, y, N):
    """how many crashes the first N squares catch; ties are shared out evenly, so no order can win by luck"""
    score, y = np.asarray(score, float), np.asarray(y, float); o = np.argsort(-score, kind="stable"); s = score[o]; c = np.r_[0, np.cumsum(y[o])]; k = min(int(N), len(s)); v = s[k - 1]; a = np.searchsorted(-s, -v, "left"); b = np.searchsorted(-s, -v, "right"); return c[a] + (c[b] - c[a]) * (k - a) / (b - a)


COLS = [*"years all old five count decay last dpc ped night urban klass limit lanes lat near0.75 near5_0.75 near1.5 near5_1.5 near4.0 near5_4.0 road_rate road_n cty_rate cty_trend".split(), "a0_0", "a1_2", "a3_4", "a5_7", "a8_11"]


def fit(Ts, d, threads=3, seeds=3):
    import lightgbm as lgb
    X, Y = [], []
    for T in Ts: f = feats(d, T); X.append(f[COLS]); Y.append(answers(d, f, T)[0].values)
    X = pd.concat(X); Y = np.concatenate(Y); return [lgb.train(dict(objective="poisson", learning_rate=.05, num_leaves=31, min_data_in_leaf=400, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=20, num_threads=threads, seed=s, verbose=-1), lgb.Dataset(X, Y), 300) for s in range(seeds)]


def say(M, f): return np.mean([m.predict(f[COLS]) for m in M], 0)


def heat(d, f, T, years, bw, km=.5):
    """the usual heat map: every deadly crash of the last `years` years, weighted by distance (normal curve, bw km wide)"""
    from scipy.spatial import cKDTree
    H = d[d.ok & (d.year <= T) & (d.year > T - years)]; R = np.floor(H.lat * KM / km); t = cKDTree(np.c_[H.lat * KM, (H.lon + 180) * KM * np.cos(np.radians((R + .5) * km / KM))]); r = f.index.values // 100000; q = np.c_[(r + .5) * km, (f.index.values % 100000 + .5) * km]; o = np.zeros(len(q))
    for i in range(0, len(q), 40000): m = cKDTree(q[i:i + 40000]).sparse_distance_matrix(t, 3 * bw, output_type="coo_matrix"); o[i:i + 40000] = np.bincount(m.row, np.exp(-.5 * (m.data / bw) ** 2), minlength=len(q[i:i + 40000]))
    return o


NS = (200, 1000, 5000, 10000, 20000, 50000)


def model():
    import joblib
    d = pd.read_parquet(D / "points.parquet"); d = d[d.year <= 2019]; joblib.dump(fit([2010, 2012, 2014], d), D / "model.joblib"); print("trained on answers up to 2019")


def exam(T=2019, model_file="model.joblib"):
    """the one look: history up to 2019, deadly crashes of 2020 to 2024"""
    import joblib
    d = pd.read_parquet(D / "points.parquet"); f = feats(d, T); f["ours"] = say(joblib.load(D / model_file), f); f["y"], tot = answers(d, f, T); S = dict(five_count=f.five, all_count=f["all"], ours=f.ours, **{f"heat5_{b}": heat(d, f, T, 5, b) for b in (.25, .5, 1.)}, **{f"heatall_{b}": heat(d, f, T, 99, b) for b in (.25, .5, 1.)})
    for k, v in S.items(): f[k] = np.asarray(v)
    f.to_parquet(D / f"exam_{T}.parquet"); A = {N: {k: round(float(caught(v, f.y, N)), 1) for k, v in S.items()} for N in NS}; best = {N: max(A[N][f"heat5_{b}"] for b in (.25, .5, 1.)) for N in NS}; J = dict(to_find=tot, squares=len(f), in_known_squares=int(f.y.sum()), caught=A, best_five_year_map=best, lead={N: round(A[N]["ours"] / best[N] - 1, 3) for N in NS}, simple_lead={N: round(max(A[N][f"heatall_{b}"] for b in (.25, .5, 1.)) / best[N] - 1, 3) for N in NS})
    # each county its own list, 5,000 squares in all, shared out by its last five years
    c5 = f.five.groupby(f.cty).sum(); c5 = c5[c5 >= 10]; K = (5000 * c5 / c5.sum()).round().clip(lower=1).astype(int); g = {c: x for c, x in f[f.cty.isin(c5.index)].groupby("cty")}; C = pd.DataFrame({k: {c: caught(x[k], x.y, K[c]) for c, x in g.items()} for k in S}); C["state"] = C.index // 1000; b5 = max((f"heat5_{b}" for b in (.25, .5, 1.)), key=lambda k: C[k].sum()); st = C.groupby("state")[["ours", b5, "five_count"]].sum(); rng = np.random.default_rng(1); W = rng.multinomial(len(C), np.ones(len(C)) / len(C), 2000); lead = (W @ C.ours.values) / (W @ C[b5].values) - 1
    J["county_lists"] = dict(counties=len(C), squares=int(K.sum()), **{k: round(float(C[k].sum())) for k in S}, best_five=b5, lead=round(float(C.ours.sum() / C[b5].sum() - 1), 3), lead_95=[round(float(x), 3) for x in np.quantile(lead, [.025, .975])], states_ahead=int((st.ours > st[b5]).sum()), states=len(st))
    five = f.five.round()      # already a count (the first run multiplied it by five here and in the county cut-off; main table not touched)
    age_last = f["last"]; J["memory"] = {k: dict(squares=int(m.sum()), next_five=round(float(f.y[m].mean()), 4)) for k, m in dict(one_crash_1_to_5_years_ago=(f["count"] == 1) & (age_last < 5), one_crash_6_to_10=(f["count"] == 1) & age_last.between(5, 9), one_crash_11_to_19=(f["count"] == 1) & (age_last >= 10)).items()}
    J["fall_without_cause"] = {int(k): dict(squares=int((five == k).sum()), next_five=round(float(f.y[five == k].mean()), 3)) for k in range(1, 8)}; m = five >= 3; J["three_or_more"] = dict(squares=int(m.sum()), before=round(float(five[m].mean()), 3), after=round(float(f.y[m].mean()), 3), fall=round(1 - float(f.y[m].mean() / five[m].mean()), 3))
    OUT.mkdir(exist_ok=True); (OUT / f"exam_{T}.json").write_text(json.dumps(J, indent=1)); print(json.dumps(J, indent=1))


def simple(d, f, T):
    """the one-line recipe: all-year heat map at 0.25 km x (deadly crashes within 4 km + 1)^0.3 x (on the same named road in the county)^0.3"""
    n = T - 2000; return heat(d, f, T, 99, .25) * (f["near4.0"].values * n + 1) ** .3 * (f.road_n.fillna(1 / n).values * n) ** .3


# The model learned from 2020-2024, a surge; deadly crashes have fallen every year since 2021. Known squares held 33.6% of the next five years' crashes
# from 2014 and 41.8% from 2019, about 48% now; 34,500 crashes a year x 5 x 48% = 82,800 against 104,697 said. The order does not change.
LEVEL = .79


def seal(dry=False, T=2024):
    """the list for 2025 to 2029: trained on all answers to 2024, every known square ranked, next to the five-year heat map"""
    import hashlib, joblib, datetime
    d = pd.read_parquet(D / "points.parquet"); g = D / "model_2024.joblib"
    if not g.exists(): joblib.dump(fit([2011, 2014, 2017, 2019], d), g)
    f = feats(d, T); f["ours"] = say(joblib.load(g), f) * LEVEL; f["map5"] = heat(d, f, T, 5, .5); f["recipe"] = simple(d, f, T); f["rank"] = f.ours.rank(ascending=False, method="first").astype(int)
    for k in ("map5", "recipe"): f[f"rank_{k}"] = f[k].rank(ascending=False, method="first").astype(int)
    H = d[d.ok].copy(); H["c"] = cells(H, .5); m = H.groupby("c"); f["la"], f["lo"], f["killed"] = m.lat.mean(), m.lon.mean(), m.deaths.sum(); f.to_parquet(D / "sealed_2025_2029.parquet"); t = f.sort_values("rank").head(20000)
    J = dict(made=datetime.datetime.now().isoformat(timespec="minutes"), what="Half-kilometre squares of the US ranked by how many deadly crashes to expect from 2025 to 2029, from FARS 2001 to 2024 alone", how="python -m augur.deadroads seal; model trained on answers up to 2024; rival: heat map of 2020-2024, 0.5 km wide", square="row = floor(lat x 111.32 / 0.5); column = floor((lon + 180) x 111.32 x cos(middle latitude of the row) / 0.5); number = row x 100000 + column",
             squares=len(f), expected_five_years={str(n): round(float(f.ours.nlargest(n).sum())) for n in (100, 1000, 5000, 20000)}, claims=["In the 2025 file the first 5,000 squares catch at least 15% more deadly crashes than the first 5,000 of the five-year heat map", "The same over 2025 to 2029", "At least 85 of the first 100 squares have another deadly crash by the end of 2029"],
             first_20000=t.index.tolist(), expected=[round(float(x), 3) for x in t.ours], rival_first_20000=f.map5.nlargest(20000).index.tolist(), recipe_first_20000=f.recipe.nlargest(20000).index.tolist()); J["sha256"] = hashlib.sha256(json.dumps(J, sort_keys=True).encode()).hexdigest()
    o = D / "dry.json" if dry else Path("ledger/world2027/deadroads_2025_2029.json")
    assert dry or not o.exists(), "already sealed"
    o.write_text(json.dumps(J)); print(J["made"], J["sha256"][:12], J["squares"], J["expected_five_years"], "same squares in both first 5,000:", len(set(J["first_20000"][:5000]) & set(J["rival_first_20000"][:5000])))


if __name__ == "__main__":
    dict(table=table, model=model, exam=exam, seal=seal, dry=lambda: seal(True))[sys.argv[1]]()
