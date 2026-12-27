"""F360: the bedbug form for new tenants in New York against the city's own record.
python -m augur.bedbugs get|practice|exam      plan: research/bedbugs/PLAN.md"""
import json
import subprocess
import sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "bedbugs"
DATA = DATA / "bedbugs"
YEARS = {"practice": [2022, 2023], "exam": [2024, 2025]}  # the year from November 1 before to October 31
SIZE = [3, 6, 10, 20, 50, 100, 100000]


def fetch(name, view, select, where):
    f = DATA / name
    subprocess.run(["curl", "-sS", "--fail", "-m", "600", "-A", "ResearchClient/1.0", "-G", f"https://data.cityofnewyork.us/resource/{view}.csv", "--data-urlencode", f"$select={select}",
                    "--data-urlencode", f"$where={where}", "--data-urlencode", "$limit=3000000", "-o", str(f)], check=True)
    print(name, sum(1 for _ in open(f, encoding="utf-8")) - 1, flush=True)


def get(part):
    a, b = {"practice": ("2021-11-01", "2024-10-31"), "exam": ("2023-11-01", "2026-10-31")}[part]
    fetch(f"{part}_v.csv", "wvxf-dwi5", "violationid,buildingid,apartment,ordernumber,inspectiondate,currentstatus,currentstatusdate,certifieddate",
          f"ordernumber in ('566','570') and inspectiondate between '{a}' and '{b}' and novdescription like '%BEDBUG%'")
    if part == "exam":
        fetch("exam.csv", "wz6d-d3jb", "building_id,borough,community_board,of_dwelling_units,infested_dwelling_unit_count,filing_date,filing_period_start_date,filling_period_end_date", "filing_date >= '2024-11-01'")


def load(part):
    f = pd.concat([pd.read_csv(DATA / f"{p}.csv") for p in (["practice"] if part == "practice" else ["practice", "exam"])])
    f.columns = ["b", "boro", "cb", "units", "inf", "filed", "a", "e"]
    f["filed"], f["e"] = pd.to_datetime(f.filed), pd.to_datetime(f.e)
    f["y"] = (f.e + pd.Timedelta("15D")).dt.year.where(f.e.dt.month.isin([10, 11]))
    v = pd.read_csv(DATA / f"{part}_v.csv", dtype={"apartment": str})
    v.columns = ["id", "b", "apt", "code", "seen", "status", "sdate", "cert"]
    v["seen"] = pd.to_datetime(v.seen)
    v["y"] = v.seen.dt.year + (v.seen.dt.month >= 11)
    v["apt"] = v.apt.fillna("?").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    return f[f.y.isin(YEARS[part])].copy(), v


def on_time(f):
    """the last filing for the year made by the end of the following March"""
    f = f[f.filed <= pd.to_datetime((f.y + 1).astype(int).astype(str) + "-03-31")]
    return f.sort_values("filed").drop_duplicates(["b", "y"], keep="last")


def panel(part):
    f, v = load(part)
    p = on_time(f)
    p = p[p.units >= 3].copy()
    p["one"] = p.inf >= 1
    n = v.groupby(["b", "y"]).apt.nunique()
    k = pd.MultiIndex.from_arrays([p.b, p.y.astype(int)])
    p["city"] = n.reindex(k).fillna(0).values
    p["next"] = n.reindex(pd.MultiIndex.from_arrays([p.b, p.y.astype(int) + 1])).fillna(0).values
    p["size"] = pd.cut(p.units, SIZE, right=False, labels=["3-5", "6-9", "10-19", "20-49", "50-99", "100+"]).astype(str)
    p["cell"] = p["size"] + "/" + p.boro.astype(str) + p.cb.astype(str)
    return p, f, v


def complaints():
    import pyarrow.parquet as pq
    c = pq.read_table("AUGUR_DATA/repairs/c.parquet", columns=["b", "code", "rec", "dup"], filters=[("rec", ">=", pd.Timestamp("2021-11-01")), ("rec", "<", pd.Timestamp("2026-11-01"))]).to_pandas()
    c = c[(c.code.astype(str) == "BED BUGS") & ~c.dup.astype(bool)].copy()
    c["y"] = c.rec.dt.year + (c.rec.dt.month >= 11)
    return c


def like(d, flag, y):
    """share of y with the flag, and in buildings of the same size and district without it"""
    g = d.groupby(["cell", flag])[y].agg(["mean", "size"]).unstack().dropna()
    w = g["size"][True]
    return [round(float((g["mean"][z] * w).sum() / w.sum()), 4) for z in (True, False)] + [int(w.sum())]


def study(part):
    p, f, v = panel(part)
    c = complaints()
    k = lambda o=0: pd.MultiIndex.from_arrays([p.b, p.y.astype(int) + o])
    has = lambda d, o=0: (d.groupby(["b", "y"]).size().reindex(k(o)).fillna(0).values > 0)
    p["rec"], p["cmp"] = p.city > 0, has(c)
    p["nv"] = has(v[v.seen.dt.month.between(2, 10)], 1).astype(float)
    p["nc"] = has(c[c.rec.dt.month.between(2, 10)], 1).astype(float)
    p["zero"] = p.inf == 0
    r, z = p[p.rec], p[p.zero]
    R = {"forms in time": {int(y): len(g) for y, g in p.groupby("y")}, "with 1 and more": round(float(p.one.mean()), 4), "with a record": len(r)}
    R["record, form 0"] = round(float(r.zero.mean()), 4)
    R["record, form 0, by year"] = {int(y): [round(float(g.zero.mean()), 4), len(g)] for y, g in r.groupby("y")}
    R["record, form 0, by size"] = {s: [round(float(g.zero.mean()), 4), len(g)] for s, g in r.groupby("size")}
    q = p[has(v[v.seen.dt.month != 10])]
    R["record without October, form 0"] = {"all": round(float(q.zero.mean()), 4), **{int(y): round(float(g.zero.mean()), 4) for y, g in q.groupby("y")}}
    R["complaint, form 0"] = [round(float(p[p.cmp].zero.mean()), 4), int(p.cmp.sum())]
    R["form 0: record or not, violation"], R["form 0: record or not, complaint"] = like(z, "rec", "nv"), like(z, "rec", "nc")
    R["form 0: complaint or not, violation"], R["form 0: complaint or not, complaint"] = like(z, "cmp", "nv"), like(z, "cmp", "nc")
    R["record: form 1+ and 0, violation"] = [round(float(r[r.one].nv.mean()), 4), round(float(r[r.zero].nv.mean()), 4)]
    R["record: form 1+ and 0, complaint"] = [round(float(r[r.one].nc.mean()), 4), round(float(r[r.zero].nc.mean()), 4)]
    R["no record: form 1+ against 0, violation"] = like(p[~p.rec], "one", "nv")
    R["filed"] = {}
    for y in YEARS[part]:
        w = v[v.y == y].b.unique()
        R["filed"][y] = [round(float(np.isin(w, d[d.y == y].b).mean()), 4) for d in (on_time(f), f)] + [len(w)]
    n = sum(z[2] for z in R["filed"].values())
    share = sum(z[0] * z[2] for z in R["filed"].values()) / n
    R["two lists"] = {int(y): [int(g.one.sum()), int(g.rec.sum()), int((g.one & g.rec).sum()), round(float(g.one.sum() * g.rec.sum() / (g.one & g.rec).sum() / len(g)), 4)] for y, g in p.groupby("y")}
    rng = np.random.default_rng(1)
    zz = r.zero.values
    R["range of form 0"] = [round(float(x), 4) for x in np.quantile([rng.choice(zz, len(zz)).mean() for _ in range(2000)], [.025, .975])]
    s = r["size"]
    small, large = r[s.isin(["3-5", "6-9", "10-19"])].zero.mean(), r[s == "100+"].zero.mean()
    R["small, large"] = [round(float(small), 4), round(float(large), 4)]
    a, b, d, e, m, o = R["form 0: record or not, violation"], R["form 0: record or not, complaint"], R["form 0: complaint or not, violation"], R["no record: form 1+ against 0, violation"], R["record: form 1+ and 0, violation"], R["record without October, form 0"]
    R["claims"] = {1: .33 <= R["record, form 0"] <= .52, 2: min(x[0] for x in R["record, form 0, by year"].values()) >= .3 and min(o.values()) >= .3, 3: bool(small >= 1.5 * large), 4: a[0] >= .08 and a[0] >= 5 * a[1],
                   5: b[0] >= .14 and b[0] >= 5 * b[1], 6: d[0] >= 4 * d[1], 7: abs(m[0] - m[1]) < .07, 8: e[0] >= 2 * e[1], 9: .60 <= share <= .76 and .75 <= R["filed"][YEARS[part][0]][1] <= .92,
                   10: bool(p.one.sum() >= 5 * p.rec.sum()) and all(.05 <= x[3] <= .11 for x in R["two lists"].values())}
    for i, j in R.items():
        print(i, j)
    (OUT / f"{part}.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] in ("practice", "exam"):
        study(sys.argv[1])
    if sys.argv[1] == "get":
        get(sys.argv[2])
