"""F609: are New York's cooling towers tested for Legionella every 31 days? Plan: research/towers/PLAN.md
python -m augur.towers count | silent | night"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "towers"; OUT = Path(__file__).resolve().parents[1] / "research/towers"; A, B = pd.Timestamp("2026-06-15"), pd.Timestamp("2026-09-15"); LAW = pd.Timestamp("2026-05-08")


def load(day="2026-12-30"):
    t = pd.read_csv(D / f"towers_{day}.csv", dtype=str); s = t.groupby("system_id").agg(boro=("borough", "first"), units=("activeequipment", lambda x: pd.to_numeric(x).max()), reg=("date_registered", "min"), rows=("bin", "size")); s["reg"] = pd.to_datetime(s.reg); e = t.assign(d=t.sampledates.fillna("").str.findall(r"\d{2}/\d{2}/\d{4}")).explode("d").dropna(subset="d"); e["d"] = pd.to_datetime(e.d); e = e[["system_id", "d"]].drop_duplicates().sort_values(["system_id", "d"]); return s, e


def gaps(e, a=A, b=B):
    """longest stretch of days without a test that touches the season a..b, measured between tests (the test before a and the one after b included)"""
    o = {}
    for i, g in e.groupby("system_id"):
        d = g.d.values; k = np.flatnonzero((d[1:] > np.datetime64(a)) & (d[:-1] < np.datetime64(b))); o[i] = ((d[1:] - d[:-1])[k] / np.timedelta64(1, "D")).max() if len(k) else np.nan
    return pd.Series(o)


def shareon(e, ids, day, k=31): x = e[e.d.le(day) & e.d.gt(pd.Timestamp(day) - pd.Timedelta(days=k + 1)) & e.system_id.isin(ids)].system_id.nunique(); return round(100 * x / len(ids), 1)


def count():
    s, e = load(); J = {"systems": len(s), "with a test in 12 months": e.system_id.nunique()}; old = s.index[s.reg < LAW]; ran = e[(e.d >= LAW) & (e.d <= "2026-10-31")].system_id.unique(); J["with a test May 8 to October 31"] = len(ran)
    J["share within 31 days"] = {str(d.date()): dict(all=shareon(e, s.index[s.reg <= d], d), tested=shareon(e, ran, d), all36=shareon(e, s.index[s.reg <= d], d, 36)) for d in pd.date_range("2026-06-08", "2026-12-21", freq="14D")}; J["August 28"] = dict(all=shareon(e, s.index[s.reg <= "2026-08-28"], "2026-08-28"), tested=shareon(e, ran, "2026-08-28")); J["July 1"] = dict(all=shareon(e, s.index[s.reg <= "2026-07-01"], "2026-07-01")); J["July 28"] = dict(all=shareon(e, s.index[s.reg <= "2026-07-28"], "2026-07-28"))
    f = e.groupby("system_id").d.agg(["min", "max"]); g = gaps(e); f["gap"] = g; both = e[(e.d >= LAW) & (e.d <= A)].system_id.unique(); late = e[e.d >= B].system_id.unique(); grp = f.loc[sorted(set(both) & set(late))]; J["season group"] = len(grp)
    for k in (31, 35, 38, 45, 62, 93): J[f"longest gap over {k} days"] = [int((grp.gap > k).sum()), round(100 * (grp.gap > k).mean(), 1)]
    J["middle longest gap"] = float(grp.gap.median()); J["by borough, over 31 / 45 / 62"] = {b: [len(x), *[round(100 * (x.gap > k).mean(), 1) for k in (31, 45, 62)]] for b, x in grp.join(s).groupby("boro") if len(x) > 30}; J["one unit / several, over 45"] = [round(100 * (x.gap > 45).mean(), 1) for _, x in grp.join(s).groupby(lambda i: s.units[i] > 1)]
    n = e[(e.d >= A) & (e.d <= B)].groupby("system_id").size().reindex(grp.index).fillna(0); J["tests in the 93 days"] = n.clip(upper=7).value_counts().sort_index().astype(int).to_dict()
    print(json.dumps(J, indent=1, default=float)); (OUT / "count.json").write_text(json.dumps(J, indent=1, default=float)); return s, e, grp


def silent():
    """towers sorted by what the table showed before July 1, 2026, then the visits from that day on; faults other than testing and reporting counted apart"""
    s, e = load(); s = s[s.reg < LAW].copy(); i = pd.read_csv(D / "inspections_2026-12-30.csv", dtype=str); i["d"] = pd.to_datetime(i.inspection_date.str[:10]); T = ["AH8S", "AHK0", "AHK2", "AH8X"]; J = {}
    for c in ("2026-06-15", "2026-07-01", "2026-08-01"):
        p, q = i[i.d < c], i[i.d >= c]; l = p.groupby("system_id").d.max(); k = p[p.d.eq(p.system_id.map(l)) & p.violation_code.notna()]; has = lambda x: s.index.isin(x.system_id); s["silent"] = ~has(e[e.d < c]); s["bad"] = has(k); s["seen"] = has(q); s["test"] = has(q[q.violation_code.isin(T)]); s["other"] = has(q[q.violation_code.notna() & ~q.violation_code.isin(T)]); v = s[s.seen]
        f = lambda m: dict(systems=int(m.sum()), visited=int(s.seen[m].sum()), visited_share=round(100 * s.seen[m].mean(), 1), testing_fault=round(100 * v.test[m].mean(), 1), other_fault=round(100 * v.other[m].mean(), 1), nothing_found=round(100 * (~v.test & ~v.other)[m].mean(), 1)); J[c] = {"silent": f(s.silent), "heard": f(~s.silent), "violation at the last visit": f(s.bad), "none at the last visit": f(~s.bad), "silent and violation at the last visit": f(s.silent & s.bad)}
    J["silent all 12 months, not visited since May 8"] = int((~s.index.isin(e.system_id) & ~s.index.isin(i[i.d >= LAW].system_id)).sum()); J["last visit in the table"] = str(i.d.max().date()); print(json.dumps(J, indent=1)); (OUT / "silent.json").write_text(json.dumps(J, indent=1))


def night():
    """keeps every test date with the day it first showed up (the city drops dates after 12 months), every system and every inspection row"""
    import datetime as dt, io, requests
    now = dt.datetime.now(); day = str(now.date()); g = lambda i, n: requests.get(f"https://data.cityofnewyork.us/resource/{i}.csv", params={"$limit": n, "$order": ":id"}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=170); out = {}
    r = g("y4fw-iqfr", 60000); r.raise_for_status(); t = pd.read_csv(io.StringIO(r.text), dtype=str)
    if len(t) < 5000: raise RuntimeError(f"only {len(t)} rows")
    e = t[["system_id", "sampledates"]].assign(d=t.sampledates.fillna("").str.findall(r"\d{2}/\d{2}/\d{4}")).explode("d").dropna(subset="d")[["system_id", "d"]].drop_duplicates(); e["seen"] = day; f = D / "tests_seen.parquet"; old = pd.read_parquet(f) if f.exists() else e.iloc[:0]; new = e.merge(old[["system_id", "d"]], how="left", on=["system_id", "d"], indicator=True); new = new[new._merge.eq("left_only")].drop(columns="_merge"); pd.concat([old, new], ignore_index=True).to_parquet(f.with_suffix(".tmp"), index=False); f.with_suffix(".tmp").replace(f); out["new test dates"] = len(new) if len(old) else f"first run, {len(new)}"
    k = t.drop(columns="sampledates"); k["row"] = k.fillna("").agg("|".join, axis=1); f = D / "systems_seen.parquet"; old = pd.read_parquet(f) if f.exists() else None; k["first"] = k["last"] = day
    if old is not None: k["first"] = k.row.map(old.drop_duplicates("row").set_index("row")["first"]).fillna(day); gone = old[~old.row.isin(k.row)]; out["rows new"], out["rows gone"] = int(k["first"].eq(day).sum()), int((gone["last"] == old["last"].max()).sum()); k = pd.concat([gone, k], ignore_index=True)
    k.to_parquet(f.with_suffix(".tmp"), index=False); f.with_suffix(".tmp").replace(f)
    r = g("f9wb-g8mb", 600000); r.raise_for_status(); i = pd.read_csv(io.StringIO(r.text), dtype=str); i = i[["system_id", "inspection_date", "inspection_type", "violation_code", "status", "active_equip", "borough"]]; i["first"] = day; f = D / "inspections_seen.parquet"; old = pd.read_parquet(f) if f.exists() else None; key = ["system_id", "inspection_date", "inspection_type", "violation_code"]; i = i.drop_duplicates(key)
    if old is not None: n = i.fillna("").merge(old[key].fillna(""), how="left", on=key, indicator=True); n = n[n._merge.eq("left_only")].drop(columns="_merge"); out["new inspection rows"] = len(n); i = pd.concat([old, n], ignore_index=True)
    i.to_parquet(f.with_suffix(".tmp"), index=False); f.with_suffix(".tmp").replace(f); out["newest inspection"] = i.inspection_date.max()[:10]; print(now.strftime("%Y-%m-%d %H:%M"), len(t), out)


if __name__ == "__main__": dict(count=count, silent=silent, night=night)[sys.argv[1]]()
