"""Finding 206: in four public tables, is one year exactly another year again?   python -m augur.copiedyears"""
import json, sys, urllib.request
from pathlib import Path
import pandas as pd
SRC = {"wa": ("data.wa.gov", "9bjy-hi93"), "ct": ("data.ct.gov", "kf75-36tt"), "pa_schools": ("data.pa.gov", "7ir8-hmn5"), "pa_births": ("data.pa.gov", "4y4s-y2hd")}
KEY = {"wa": ["county"], "ct": ["library"], "pa_schools": ["educating_aun", "cip_location", "cip_code"], "pa_births": ["geographic_name"]}
SKIP = {"to_sort_by_county_and_year", "to_sort_by_year_and_county", "state_and_county_fips_code", "county_code_number", "educating_aun", "cip_location", "cip_code", "location", "latitude", "longitude"}

def num(s): return pd.to_numeric(s.astype(str).str.replace(r"[,$%]", "", regex=True), errors="coerce")

def load(k, folder):
    f = Path(folder) / f"{k}.csv"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve(f"https://{SRC[k][0]}/resource/{SRC[k][1]}.csv?$limit=200000", f)
    d = pd.read_csv(f, dtype=str, low_memory=False)
    if k == "pa_births": d = d[(d.geographic_area == "County") & d.time_period.str.contains("Annual")]
    y = next(c for c in ("year", "fiscal_year", "school_year") if c in d); d["y"] = d[y].str[:4].astype(int)
    return d[d[KEY[k]].notna().all(axis=1)].drop_duplicates()

def pairs(d, key):
    d = d.assign(k=d[key].agg("|".join, axis=1)); out = []
    for c in d.columns:
        if c in SKIP or c in key or c in ("y", "k") or "year" in c or "code" in c: continue
        v = num(d[c])
        if v.notna().sum() < 60: continue
        p = d.assign(v=v).drop_duplicates(["k", "y"]).pivot(index="k", columns="y", values="v")
        for a, b in zip(p.columns, p.columns[1:]):
            m = p[a].notna() & p[b].notna() & ((p[a] != 0) | (p[b] != 0))
            if b - a == 1 and m.sum() >= 20 and p[a][m].nunique() >= 15:
                out.append(dict(column=c, years=[int(a), int(b)], places=int(m.sum()), same=int((p[a] == p[b])[m].sum()), sum_a=round(float(p[a].sum()), 1), sum_b=round(float(p[b].sum()), 1)))
    return out

def main(folder="data/copiedyears"):
    R = {}
    for k in SRC:
        o = pairs(load(k, folder), KEY[k]); hit = [x for x in o if x["same"] >= .9 * x["places"]]; rest = sorted(x["same"] / x["places"] for x in o if x not in hit)
        R[k] = dict(table="/".join(SRC[k]), pairs=len(o), repeats=hit, normal_median=round(rest[len(rest) // 2], 3), normal_highest=round(rest[-1], 3))
        print(k, len(o), "pairs, normal", R[k]["normal_median"], "highest", R[k]["normal_highest"])
        for h in hit: print("   ", h)
    d = load("pa_births", folder).assign(v=lambda x: num(x.total_number_of_deliveries)); R["pa_births"]["county_sums"] = {int(a): int(b) for a, b in d.groupby("y").v.sum().items()}
    Path("research/copiedyears").mkdir(parents=True, exist_ok=True); Path("research/copiedyears/count.json").write_text(json.dumps(R, indent=1), encoding="utf-8")

if __name__ == "__main__": main(*sys.argv[1:])
