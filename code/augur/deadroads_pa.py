"""The same question with serious injuries counted: Pennsylvania, 2006 to 2025 (PennDOT).   python -m augur.deadroads_pa table | exam"""
import sys, json, zipfile
import numpy as np, pandas as pd
from pathlib import Path
from .paths import DATA
from .deadroads import cells, heat, caught, KM, OUT
P = DATA / "penndot"


def year(y):
    z = zipfile.ZipFile(P / f"{y}.zip"); c = pd.read_csv(z.open(f"CRASH_{y}.csv"), usecols=["CRN", "CRASH_YEAR", "COUNTY", "DEC_LATITUDE", "DEC_LONGITUDE", "FATAL_COUNT", "SUSP_SERIOUS_INJ_COUNT"], low_memory=False); a = len(c); c = c[(c.FATAL_COUNT.fillna(0) > 0) | (c.SUSP_SERIOUS_INJ_COUNT.fillna(0) > 0)]
    r = pd.read_csv(z.open(f"ROADWAY_{y}.csv"), usecols=["CRN", "STREET_NAME", "RDWY_SEQ_NUM"], low_memory=False); r = r[r.CRN.isin(c.CRN) & r.STREET_NAME.notna()].sort_values("RDWY_SEQ_NUM"); r["STREET_NAME"] = r.STREET_NAME.astype(str).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True); r = r[r.STREET_NAME != ""].drop_duplicates(["CRN", "STREET_NAME"]); c["roads"] = c.CRN.map(r.groupby("CRN").STREET_NAME.agg(list)); c["all"] = a; return c


def table():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: d = pd.concat(ex.map(year, range(2006, 2026)), ignore_index=True)
    d = d.rename(columns=dict(CRASH_YEAR="year", COUNTY="county", DEC_LATITUDE="lat", DEC_LONGITUDE="lon", FATAL_COUNT="dead", SUSP_SERIOUS_INJ_COUNT="serious")); d["ok"] = d.lat.between(39.6, 42.4) & d.lon.between(-80.7, -74.6); d.to_parquet(P / "points.parquet"); print(d.groupby("year").agg(crashes=("ok", "size"), deadly=("dead", lambda s: (s > 0).sum()), placed=("ok", "mean"), reported=("all", "first")).round(3).T.to_string())


def exam(T=2020, lists=(300, 1000, 3000)):
    d = pd.read_parquet(P / "points.parquet"); d = d[d.ok].copy(); d["c"] = cells(d, .5); H = d[d.year <= T]; F = d[d.year.between(T + 1, T + 5)]; g = H.groupby("c"); f = pd.DataFrame(dict(all=g.size(), five=H[H.year > T - 5].groupby("c").size(), county=g.county.first())).fillna(0)
    e = H.explode("roads").dropna(subset=["roads"]); e["k"] = e.county.astype(str) + "|" + e.roads; e["n"] = e.k.map(e.groupby("k").CRN.nunique()); f["road"] = e.groupby("c").n.max(); f["road"] = f.road.fillna(1); r = f.index.values // 100000; q = np.c_[(r + .5) * .5, (f.index.values % 100000 + .5) * .5]
    from scipy.spatial import cKDTree
    R = np.floor(H.lat * KM / .5); f["near"] = cKDTree(np.c_[H.lat * KM, (H.lon + 180) * KM * np.cos(np.radians((R + .5) * .5 / KM))]).query_ball_point(q, 4., return_length=True); S = {f"{k}_{b}": heat(d, f, T, y, b) for k, y in (("heat5", 5), ("heatall", 99)) for b in (.25, .5, 1.)}; S.update(five_count=f.five.values, all_count=f["all"].values, recipe=S["heatall_0.25"] * (f.near.values - f["all"].values).clip(0).__add__(1) ** .3 * f.road.values ** .3); f["y"] = F.groupby("c").size().reindex(f.index).fillna(0); f["dead"] = F[F.dead > 0].groupby("c").size().reindex(f.index).fillna(0)
    J = dict(history=len(H), to_find=len(F), squares=len(f)); phl = (f.county == 67).values
    for name, m, Ns in (("state", np.ones(len(f), bool), lists), ("philadelphia", phl, (100, 200, 400))):
        for what in ("y", "dead"): A = {N: {k: round(float(caught(v[m], f[what].values[m], N)), 1) for k, v in S.items()} for N in Ns}; J[f"{name}_{'all' if what == 'y' else 'deadly'}"] = {N: dict(best_five=max(a[f"heat5_{b}"] for b in (.25, .5, 1.)), best_all=max(a[f"heatall_{b}"] for b in (.25, .5, 1.)), recipe=a["recipe"], five_count=a["five_count"], all_count=a["all_count"]) for N, a in A.items()}
    five = f.five; J["three_or_more"] = {k: dict(squares=int(m.sum()), before=round(float(five[m].mean()), 2), after=round(float(f.y[m].mean()), 2)) for k, m in {"3+": five >= 3, "5+": five >= 5, "8+": five >= 8}.items()}; (OUT / "pennsylvania.json").write_text(json.dumps(J, indent=1)); print(json.dumps(J, indent=1))


if __name__ == "__main__": dict(table=table, exam=exam)[sys.argv[1]]()
