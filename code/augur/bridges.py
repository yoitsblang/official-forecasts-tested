"""Which US highway bridges will be closed in next year's federal record? Against the government's own condition label.
   python -m augur.bridges build A B | prep A B | exam | older | dry | seal | two      plan: research/bridges/PLAN.md
Data: BridgeSpan (CC BY 4.0, Zenodo 24915907), a yearly copy of the National Bridge Inventory, checked against the official 2024 and 2025 files."""
import json, sys, time
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "bridges"; OUT = Path("research/bridges"); OUT.mkdir(parents=True, exist_ok=True)
OPEN = ["OPEN", "POSTED", "POSTING_NEEDED"]
NUM = "deck superstructure substructure channel culvert year_built year_reconstructed adt aadt_truck spans_main max_span_ft length_ft deck_width_ft skew_deg inv_rf opr_rf insp_interval_months lanes_on detour_mi scour_critical functional_class".split()
CAT = "owner material_class design_class deck_type wearing_surface posting_class".split()


def year(t, raw=False):
    d = pd.read_parquet(D / f"panel/bridgespan_panel_{t}.parquet", columns=["bridge_uid", "state_fips", "county", "nhs", "urban", "routine_insp_ym", "dup_id_in_year", "lat", "lon"] + NUM + CAT)
    d = d[~d.dup_id_in_year.fillna(False).astype(bool)].drop_duplicates("bridge_uid").set_index("bridge_uid").drop(columns="dup_id_in_year")
    for c in NUM + ["nhs", "urban", "state_fips", "county", "lat", "lon"]: d[c] = pd.to_numeric(d[c], errors="coerce").astype("float32")
    if t == 2026 and not raw:  # new record format: details missing for many bridges and impossible dates; take the same bridge's entry of 2025
        q = year(2025, True).reindex(d.index); i = pd.to_numeric(d.routine_insp_ym, errors="coerce"); bad = i.isna() | (i < 201801) | (i > 202612); d["routine_insp_ym"] = i.where(~bad, pd.to_numeric(q.routine_insp_ym, errors="coerce"))
        n = d.posting_class.isna() | (d.posting_class == "OTHER"); d["posting_class"] = d.posting_class.where(~n, q.posting_class); print("2026: status blank, taken from 2025:", int(n.sum()), d.state_fips[n].value_counts().head(3).to_dict())  # nearly all in Michigan
        for c in ["insp_interval_months", "inv_rf", "opr_rf", "aadt_truck", "scour_critical", "functional_class", "urban", "lanes_on", "detour_mi", "channel", "adt"]: d[c] = d[c].fillna(q[c])
        d["deck_width_ft"] = d.deck_width_ft.where(q.deck_width_ft.notna() | ~d.index.isin(q.index[q.closed.notna()]))  # culverts had no width before
        d["insp_interval_months"] = d.insp_interval_months.where(d.insp_interval_months > 0, q.insp_interval_months)
    d["r"] = d[["deck", "superstructure", "substructure", "culvert"]].min(axis=1); d["cty"] = (d.state_fips * 1000 + d.county.fillna(0)).astype("int32"); d["closed"] = (d.posting_class == "CLOSED"); return d


def feats(t, L):
    """what the record of year t and the five before it say; L holds those years"""
    d = L[t]; x = d[NUM + ["r", "nhs", "urban", "state_fips", "cty"]].copy(); x["age"] = t - x.year_built; x["since_work"] = t - np.where(x.year_reconstructed > 0, x.year_reconstructed, x.year_built); x = x.drop(columns=["year_built", "year_reconstructed"])
    ym = pd.to_numeric(d.routine_insp_ym, errors="coerce"); x["since_insp"] = ((t - ym // 100) * 12 + 3 - ym % 100).astype("float32")
    for c in CAT: x[c] = d[c].astype("category")
    for k in (1, 3, 5):
        if t - k in L:
            p = L[t - k]; x[f"dr{k}"] = x.r - p.r.reindex(x.index); x[f"dinv{k}"] = x.inv_rf - p.inv_rf.reindex(x.index)
            if k < 5: x[f"dint{k}"] = x.insp_interval_months - p.insp_interval_months.reindex(x.index); x[f"dadt{k}"] = np.log1p(x.adt) - np.log1p(p.adt.reindex(x.index))
        else:
            for c in [f"dr{k}", f"dinv{k}"] + ([f"dint{k}", f"dadt{k}"] if k < 5 else []): x[c] = np.nan
    was = np.zeros(len(x)); posted = np.zeros(len(x)); cc = 0; cn = 0; sc = 0; sn = 0; own = 0
    for k in range(5):
        if t - k not in L: continue
        p = L[t - k]; was += p.closed.reindex(x.index, fill_value=False).values.astype(float); posted += (p.posting_class.reindex(x.index) == "POSTED").values.astype(float)
        if t - k - 1 in L:
            q = L[t - k - 1]; o = q[q.posting_class.isin(OPEN)]; n = p.closed.reindex(o.index, fill_value=False).astype(float); g = n.groupby(o.cty).agg(["sum", "size"]); cc = g["sum"].add(cc, fill_value=0); cn = g["size"].add(cn, fill_value=0)
            if k < 3: g = n.groupby(o.state_fips).agg(["sum", "size"]); sc = g["sum"].add(sc, fill_value=0); sn = g["size"].add(sn, fill_value=0)
    x["was_closed"] = was; x["posted5"] = posted; sr = (sc / sn); x["state_rate"] = x.state_fips.map(sr).values; b = x.state_fips.map(sr).fillna(.0016).values
    x["cty_rate"] = (x.cty.map(cc).fillna(0).values + 200 * b) / (x.cty.map(cn).fillna(0).values + 200); x["cty_n"] = x.cty.map(d.cty.value_counts()).values; x["cty_poor"] = x.cty.map((d.r <= 4).groupby(d.cty).mean()).values; x["cty_int"] = x.cty.map(d.insp_interval_months.groupby(d.cty).mean()).values
    f = x.select_dtypes("float64").columns; x[f] = x[f].astype("float32"); return x[d.posting_class.isin(OPEN)]


def build(a=2001, b=2018):
    """features of year t with next year's answer and the answer within five years (only up to 2019 while exploring)"""
    (D / "feat").mkdir(exist_ok=True); L = {}; T0 = time.time()
    for s in range(a - 6, a): L[s] = year(s)
    top = max(int(p.stem[-4:]) for p in (D / "panel").glob("*.parquet"))
    for t in range(a, b + 1):
        L[t] = year(t); L.pop(t - 7, None); x = feats(t, L); x["y1"] = np.nan
        if t + 1 <= min(b + 1, top): n = year(t + 1); x["y1"] = n.closed.reindex(x.index, fill_value=False).astype("float32"); x["gone1"] = ~x.index.isin(n.index)
        x.to_parquet(D / f"feat/f{t}.parquet"); print(t, len(x), int(np.nansum(x.y1)), round(time.time() - T0), "s", flush=True)


PAR = dict(num_leaves=15, min_child_samples=100, learning_rate=.05, n_estimators=350, colsample_bytree=.5, subsample=.8, subsample_freq=1, reg_lambda=10, n_jobs=6, verbose=-1, cat_smooth=50, random_state=1)


def closings(t0, t1):
    """bridges newly closed in the files of t0 to t1, with place and owner"""
    C = []
    for t in range(t0, t1 + 1):
        y = pd.read_parquet(D / f"feat/f{t-1}.parquet", columns=["y1"]).y1; a = pd.read_parquet(D / f"panel/bridgespan_panel_{t}.parquet", columns=["bridge_uid", "lat", "lon", "county", "state_fips", "owner"]).drop_duplicates("bridge_uid").set_index("bridge_uid"); b = a.reindex(y.index[y == 1]); b["yc"] = t; C.append(b)
    C = pd.concat(C); C["co"] = (C.state_fips * 1000 + C.county.fillna(0)).astype(int).astype(str) + C.owner.astype(str); return C


def prep(t):
    """features of year t with the clues from closings of the last three years; answers beside them"""
    from sklearn.neighbors import BallTree
    x = pd.read_parquet(D / f"feat/f{t}.parquet"); C = closings(max(2002, t - 2), t); L = pd.read_parquet(D / f"panel/bridgespan_panel_{t}.parquet", columns=["bridge_uid", "lat", "lon"]).drop_duplicates("bridge_uid").set_index("bridge_uid").astype("float32").reindex(x.index)
    k = x.cty.astype(int).astype(str) + x.owner.astype(str); x["own3"] = k.map(C.co.value_counts()).fillna(0).values.astype("float32"); x["own_n"] = k.map(k.value_counts()).values.astype("float32")
    q = C.dropna(subset=["lat", "lon"]); ok = L.lat.notna().values; tr = BallTree(np.radians(q[["lat", "lon"]].values.astype(float)), metric="haversine"); w = np.radians(L.values[ok].astype(float))
    for c, v in (("near", tr.query(w, k=1)[0][:, 0] * 6371), ("near15", tr.query_radius(w, 15 / 6371, count_only=True))): d = np.full(len(x), np.nan, dtype="float32"); d[ok] = v; x[c] = d
    x["due"] = x.insp_interval_months - x.since_insp; x["short"] = x.adt / (x.length_ft + 1); x["t"] = t; x.to_parquet(D / f"feat/g{t}.parquet"); return t, len(x)


def five(t):
    """closed in any of the next five files, for the bridges open in t"""
    x = pd.read_parquet(D / f"feat/f{t}.parquet", columns=["y1"]).y1.fillna(0)
    for k in range(1, 5): x = np.maximum(x, pd.read_parquet(D / f"feat/f{t+k}.parquet", columns=["y1"]).y1.reindex(x.index).fillna(0))
    return x


def train(years, frac=.08, horizon=1):
    """years whose answers are all known; all closings and a share of the others, weighted back"""
    import lightgbm as lgb
    rng = np.random.default_rng(1); T = []
    for t in years:
        x = pd.read_parquet(D / f"feat/g{t}.parquet"); y = x.y1 if horizon == 1 else five(t).reindex(x.index); k = (y == 1) | (rng.random(len(x)) < frac); x = x[k]; x["y"] = y[k]; x["w"] = np.where(y[k] == 1, 1, 1 / frac); T.append(x)
    T = pd.concat(T); dt = {c: pd.CategoricalDtype(sorted(set(T[c].dropna().astype(str)))) for c in CAT}
    for c in CAT: T[c] = T[c].astype(str).astype(dt[c])
    X = [c for c in T.columns if c not in ("y1", "gone1", "t", "w", "cty", "y")]; tab = T.assign(k=cell(T)).groupby("k")[["w", "y"]].apply(lambda q: (float((q.w * q.y).sum()) + .5) / (q.w.sum() + 300))
    m = lgb.LGBMClassifier(**PAR).fit(T[X], T.y, sample_weight=T.w); return dict(m=m, X=X, dt=dt, tab=tab)


def cell(x): return x.r.fillna(9).clip(0, 9) * 100 + (x.posting_class.astype(str) != "OPEN") * 10 + pd.cut(x.insp_interval_months.fillna(24), [0, 6, 12, 24, 999], labels=False).fillna(2)


def score(M, t, horizon=1):
    x = pd.read_parquet(D / f"feat/g{t}.parquet"); z = x[M["X"]].copy()
    for c in CAT: z[c] = z[c].astype(str).astype(M["dt"][c])
    rng = np.random.default_rng(t); u = rng.random(len(x)) * .3; o = pd.DataFrame(dict(t=t, st=x.state_fips.astype(int), r=x.r, ours=M["m"].predict_proba(z)[:, 1], table=cell(x).map(M["tab"]).fillna(1e-4) + u * 1e-6, rating=-x.r.fillna(9) + .5 * (x.posting_class.astype(str) != "OPEN") - u, y=(x.y1 if horizon == 1 else five(t).reindex(x.index)).fillna(0)), index=x.index); return o


def caught(o, c, n):
    """share of the closings among the first n bridges a year in the order c; n None: as many as are labelled poor"""
    k = o.groupby("t")[c].rank(ascending=False); lim = n if n else o.t.map((o.r <= 4).groupby(o.t).sum()); return o.y * (k <= lim)


def test(o, lab, R, B=2000):
    rng = np.random.default_rng(7); S = sorted(o.st.unique()); tot = o.groupby("st").y.sum().reindex(S).values; W = rng.multinomial(len(S), np.ones(len(S)) / len(S), B); r = {}
    for n in (1000, 5000, 20000, None):
        h = {c: caught(o, c, n).groupby(o.st).sum().reindex(S).values for c in ("ours", "table", "rating")}
        if n is None: h["poor label"] = (o.y * (o.r <= 4)).groupby(o.st).sum().reindex(S).values
        q = {c: round(float(v.sum() / tot.sum()), 3) for c, v in h.items()}; d = (W @ h["ours"] - W @ h.get("poor label", h["rating"])) / (W @ tot); q["ours minus official"] = [round(float(v), 3) for v in np.percentile(d, [2.5, 97.5])]; r[str(n or "as many as poor")] = q
    r["closed"] = int(o.y.sum()); r["expected"] = round(float(o.ours.sum())); k = o.groupby("t").ours.rank(ascending=False) <= 1000; kr = o.groupby("t").rating.rank(ascending=False) <= 1000; r["riskiest 1000"] = dict(said=round(float(o.ours[k].mean()), 3), closed=round(float(o.y[k].mean()), 3), rating=round(float(o.y[kr].mean()), 3)); R[lab] = r; print(lab, json.dumps(r), flush=True)


def exam():
    f = OUT / "exam.json"; assert not f.exists(), "opened once already"; R = {}; M = train(range(2002, 2019)); O = pd.concat([score(M, t) for t in range(2019, 2026)]); a = O[O.t <= 2024]
    test(a, "closed 2020 to 2025", R); test(a[a.r > 4], "not labelled poor, 2020 to 2025", R); test(O[O.t == 2025], "closed 2026, new record format", R); R["by year"] = {int(t) + 1: [int(q.y.sum()), round(float(q.ours.sum())), round(float(caught(q, "ours", 5000).sum() / q.y.sum()), 3), round(float(caught(q, "rating", 5000).sum() / q.y.sum()), 3)] for t, q in O.groupby("t")}; print(R["by year"])
    O.to_parquet(D / "scored.parquet"); M5 = train(range(2002, 2015), horizon=5); O5 = pd.concat([score(M5, t, 5) for t in (2019, 2020)]); test(O5, "closed within five years, from 2019 and 2020", R); O5.to_parquet(D / "scored5.parquet"); f.write_text(json.dumps(R, indent=1))


def sufficiency(o):
    """the federal sufficiency score, 0 to 100, from the coding guide (appendix B, feet and US tons); o has the guide's item numbers as columns"""
    n = lambda c: pd.to_numeric(o[c], errors="coerce"); z = np.zeros(len(o)); f = lambda c, a, b, d: np.select([n(c) <= 3, n(c) == 4, n(c) == 5], [a, b, d], 0.)
    lo = np.minimum(n("59").fillna(99), n("60").fillna(99)); lo = np.where(lo == 99, n("62"), lo); s1 = np.clip(55 - np.select([lo <= 2, lo == 3, lo == 4, lo == 5], [55, 40, 25, 10], 0) - np.nan_to_num(np.clip(36 - n("66"), 0, None) ** 1.5 * .2778), 0, 55)
    J = np.minimum(f("58", 5, 3, 1) + sum(f(c, 4, 2, 1) for c in ("67", "68", "69", "71", "72")), 13); L = n("28").clip(lower=1); X = n("29") / L; Y = n("51") / L; G = np.where((n("43") != 19) & (n("51") + 2 < n("32")), 5, 0)
    one = np.where(Y < 14, 15, np.where(Y < 18, 15 * (18 - Y) / 4, 0)); free = ((L == 2) & (Y >= 16)) | ((L == 3) & (Y >= 15)) | ((L == 4) & (Y >= 14)) | ((L >= 5) & (Y >= 12)); g = lambda a, b: np.where(Y < a, 15, np.where(Y < b, 15 * (b - Y) / (b - a), 0))
    H = np.where(L == 1, one, np.where(free, 0, np.select([X <= 50, X <= 125, X <= 375, X <= 1350], [np.where(Y < 9, 7.5, 0), g(10, 13), g(11, 14), g(12, 16)], g(15, 16)))); H = np.where(n("51") > 0, H, 0); I = np.where(n("53") < np.where(n("100") > 0, 16, 14), 2, 0); s2 = np.clip(30 - J - np.minimum(G + H, 15) - I, 0, 30)
    K = np.maximum((s1 + s2) / 85, 1e-6); s3 = np.clip(15 - np.clip(n("29") * n("19") * 15 / (200000 * K), 0, 15) - np.where(n("100") > 0, 2, 0), 0, 15); t = s1 + s2 + s3; k = sum((n(c) == 0).astype(int) for c in ("36a", "36b", "36c", "36d")); s4 = np.clip(n("19") ** 4 * 5.205e-8, 0, 5) + np.where(n("43").isin([10, 12, 13, 14, 15, 16, 17]), 5, 0) + np.select([k == 2, k == 3, k == 4], [1, 2, 3], 0)
    return np.clip(t - np.where(t >= 50, s4, 0), 0, 100)


def official_score(t):
    """sufficiency score per bridge of the official file of year t (2024 or 2025), under the names used here"""
    o = pd.read_csv(D / f"raw/items_{t}.csv", dtype=str); st = pd.to_numeric(o.state_code_001, errors="coerce"); st = np.where(st > 78, st // 10, st); num = lambda c, k=1: pd.to_numeric(o[c], errors="coerce") * k
    q = pd.DataFrame({"59": o.superstructure_cond_059, "60": o.substructure_cond_060, "62": o.culvert_cond_062, "66": num("inventory_rating_066", 1.10231), "58": o.deck_cond_058, "67": o.structural_eval_067, "68": o.deck_geometry_eval_068, "69": o.undclrence_eval_069, "71": o.waterway_eval_071, "72": o.appr_road_eval_072, "28": o.traffic_lanes_on_028a, "29": o.adt_029, "51": num("roadway_width_mt_051", 3.28084), "32": num("appr_width_mt_032", 3.28084), "53": num("vert_clr_over_mt_053", 3.28084), "100": o.strahnet_highway_100, "43": o.structure_type_043b, "19": num("detour_kilos_019", .621371), "36a": o.railings_036a, "36b": o.transitions_036b, "36c": o.appr_rail_036c, "36d": o.appr_rail_end_036d})
    q["s"] = sufficiency(q); q["k"] = pd.Series(st).astype(int).astype(str) + ":" + o.structure_number_008.str.strip("' ").str.lstrip("0"); d = pd.read_parquet(D / f"panel/bridgespan_panel_{t}.parquet", columns=["bridge_uid", "state_fips", "bridge_id"]).drop_duplicates("bridge_uid"); return pd.Series((d.state_fips.astype(int).astype(str) + ":" + d.bridge_id.str.strip("' ").str.lstrip("0")).map(q.drop_duplicates("k").set_index("k").s).values, d.bridge_uid)


def pair(t, frac=None):
    """the record of t-1 only, and the closings between the files of t and t+1 among bridges still open in t: every closing comes after the record used"""
    x = pd.read_parquet(D / f"feat/g{t-1}.parquet"); y = pd.read_parquet(D / f"feat/f{t}.parquet", columns=["y1"]).y1; x = x[x.index.isin(y.index)]; x["y"] = y.reindex(x.index).values; x["t"] = t
    if frac: k = (x.y == 1) | (np.random.default_rng(t).random(len(x)) < frac); x = x[k]; x["w"] = np.where(x.y == 1, 1, 1 / frac)
    return x


def train_older(years):
    import lightgbm as lgb
    T = pd.concat([pair(t, .08) for t in years]); dt = {c: pd.CategoricalDtype(sorted(set(T[c].dropna().astype(str)))) for c in CAT}
    for c in CAT: T[c] = T[c].astype(str).astype(dt[c])
    X = [c for c in T.columns if c not in ("y1", "gone1", "t", "w", "cty", "y")]; return dict(m=lgb.LGBMClassifier(**PAR).fit(T[X], T.y, sample_weight=T.w), X=X, dt=dt)


def chance(M, x):
    z = x[M["X"]].copy()
    for c in CAT: z[c] = z[c].astype(str).astype(M["dt"][c])
    return M["m"].predict_proba(z)[:, 1]


def older():
    """the test of 2020 to 2026 again with a record one year older; added after the first test, when a bridge closed in February 2023 turned out to be open in the file of 2023"""
    f = OUT / "older.json"; M = train_older(range(2003, 2019)); O, R = [], {}
    for t in range(2019, 2026): x = pair(t); u = np.random.default_rng(t).random(len(x)) * .3; o = pd.DataFrame(dict(t=t, st=x.state_fips.astype(int), r=x.r, ours=chance(M, x), rating=-x.r.fillna(9) + .5 * (x.posting_class.astype(str) != "OPEN") - u, y=x.y), index=x.index); o["table"] = o.rating; O.append(o)
    O = pd.concat(O); O.to_parquet(D / "scored_older.parquet"); a = O[O.t <= 2024]; test(a, "record one year older, closed 2020 to 2025", R); test(a[a.r > 4], "same, not labelled poor", R); test(O[O.t == 2025], "same, 2026", R); f.write_text(json.dumps(R, indent=1))


def two_years():
    """how often a bridge was closed within the next two files, by its rank on both chances together (answers to 2019 only); added 2026-12-23 18:21, after the lists were sealed"""
    A = pd.read_parquet(D / "scored.parquet"); C = pd.read_parquet(D / "scored_older.parquet"); M = train_older(range(2003, 2019)); O = []
    for t in range(2019, 2025): g = pd.read_parquet(D / f"feat/g{t}.parquet"); x = A[A.t == t][["st", "ours", "rating", "y"]].copy(); x["o2"] = pd.Series(chance(M, g), g.index).reindex(x.index); x["y2"] = C[C.t == t + 1].y.reindex(x.index).fillna(0); x["s"] = x.ours + x.o2; x["hit"] = x.y + x.y2; x["t"] = t; O.append(x)
    O = pd.concat(O); O.to_parquet(D / "two_years.parquet"); E = [0, 100, 500, 1000, 2000, 4000, 8000, 16000, 41000, 10 ** 6]; O["k"] = O.groupby("t").s.rank(ascending=False, method="first"); O["q"] = O.groupby("t").rating.rank(ascending=False, method="first"); a = O.groupby(pd.cut(O.k, E), observed=True).agg(bridges=("s", "size"), said=("s", "mean"), closed=("hit", "mean")); a["official_order_closed"] = O.groupby(pd.cut(O.q, E), observed=True).hit.mean()
    R = dict(closed=int(O.hit.sum()), expected=round(float(O.s.sum())), first_1000=[int(O.hit[O.k <= 1000].sum()), int(O.hit[O.q <= 1000].sum())], first_5000=[int(O.hit[O.k <= 5000].sum()), int(O.hit[O.q <= 5000].sum())], by_rank=[dict(up_to=e, **{c: round(float(v), 4) for c, v in r.items()}) for e, (_, r) in zip(E[1:], a.iterrows())]); (OUT / "two_years.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R)[:900])


def seal(dry=False):
    """two lists from the file of 2026, written once: closed in the file of 2027 (part of it has happened by now, but is in no federal file), and open in 2027 but closed in 2028"""
    import hashlib
    f = Path("ledger/world2027/bridges_2027.json"); assert dry or not f.exists(), "already sealed"; g = D / ("dry_2027_all.parquet" if dry else "sealed_2027_all.parquet"); o = dict(made=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"), what="US highway bridges open in the 2026 federal record: chance to be closed (posting status C) in the 2027 record, and chance to be open in 2027 and closed in the 2028 record. First 5,000 by our forecast, and first 5,000 by condition rating with weight-limited bridges first. Federal records show the state of about the winter before their year. A bridge on a list is not unsafe because of it; one off the list is not certified safe.")
    a = score(train(range(2002, 2026)), 2026); b = score(train(range(2018, 2026)), 2026); a["in_2027"] = (a.ours + b.ours) / 2; x = pd.read_parquet(D / "feat/g2026.parquet"); assert (x.index == a.index).all(); a["in_2028"] = (chance(train_older(range(2003, 2026)), x) + chance(train_older(range(2018, 2026)), x)) / 2
    a[["st", "r", "in_2027", "in_2028", "rating"]].astype({"in_2027": "float32", "in_2028": "float32", "rating": "float32"}).to_parquet(g); o["bridges"] = len(a); o["all_chances_sha256"] = hashlib.sha256(g.read_bytes()).hexdigest()
    for c in ("in_2027", "in_2028"): q = a.sort_values(c, ascending=False); o[c] = dict(expected=round(float(q[c].sum())), first_1000=round(float(q[c][:1000].sum()), 1), first_5000=round(float(q[c][:5000].sum()), 1), not_poor_among_first_5000=int((q.r[:5000] > 4).sum()), by_state={int(k): round(float(v), 1) for k, v in q.groupby("st")[c].sum().items()}, ours=[[u, round(float(v), 4)] for u, v in q[c][:5000].items()])
    o["official_order"] = list(a.sort_values("rating", ascending=False).index[:5000]); f = D / "dry_2027.json" if dry else f; f.write_text(json.dumps(o, separators=(",", ":")), encoding="utf-8"); print({k: {n: v for n, v in o[k].items() if n not in ("ours", "by_state")} for k in ("in_2027", "in_2028")}); print("dry run" if dry else "sealed", o["made"], hashlib.sha256(f.read_bytes()).hexdigest()[:12])


def main():
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k == "build": build(*[int(v) for v in sys.argv[2:4]])
    if k == "prep":
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as E: print(list(E.map(prep, range(int(sys.argv[2]), int(sys.argv[3]) + 1))))
    if k == "exam": exam()
    if k == "older": older()
    if k == "seal": seal()
    if k == "dry": seal(True)
    if k == "two": two_years()


if __name__ == "__main__": main()
