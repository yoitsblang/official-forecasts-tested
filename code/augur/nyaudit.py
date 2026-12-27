"""F374: files on data.ny.gov in which whole blocks of records are entered more than once (rules: research/nyportal/PLAN.md). python -m augur.nyaudit"""
from __future__ import annotations
import io, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests

B = "https://data.ny.gov"; S = requests.Session(); S.headers["User-Agent"] = "ResearchClient/1.0"; OUT = Path(__file__).resolve().parents[1] / "research/nyportal"
# file, columns that name the period, what one record is about (without the numbers), number to add up, extra filter (column, value)
F = [("487n-fp4r", ["fall_term"], ["college_name", "enrollment_type_description"], "head_count"), ("366h-mnau", ["fall_term"], ["enrollment_type_description"], "head_count"), ("h2wd-9xfe", ["filing_year"], ["naic", "company_name"], "total_complaints"),
     ("uubd-eei2", ["year", "quarter"], ["district_cd"], "feds_total_investigated"), ("4x9s-7y8g", ["year", "month"], ["district_code"], "ta_finance"), ("9vgs-jnha", ["year"], ["county", "transaction", "group"], "number"), ("vpv5-zd4k", ["year"], ["airport_name"], "enplanements"),
     ("9hjt-526f", ["rundate"], ["branch", "asset_type"], None), ("2x8p-pewm", ["data_as_of"], ["customer_type", "nyiso_zone", "demand_price_kw"], None), ("qcf2-zajk", ["reporting_year"], ["api_well_number", "api_hole_number", "producing_formation", "completion", "sidetrack", "well_name"], "gas_mcf")]


def one(z):
    i, per, key, val = z; r = S.get(f"{B}/resource/{i}.csv", params={"$limit": 300000}, timeout=110); r.raise_for_status(); d = pd.read_csv(io.BytesIO(r.content), dtype=str, keep_default_na=False)
    m = S.get(f"{B}/api/views/{i}.json", timeout=60).json(); u = d.drop_duplicates(); num = lambda s: pd.to_numeric(s, errors="coerce").sum()
    k = d.copy(); k["at"] = range(len(k)); f = k.drop_duplicates(per + key, keep="last")      # one row for each record name: a copy with one changed field is still a copy (second count, December 27)
    t = pd.DataFrame(dict(rows=d.groupby(per).size(), records=f.groupby(per).size(), exact=d.duplicated(keep=False).groupby([d[c] for c in per]).mean().round(3)))
    if val:
        g = lambda z: z[z.enrollment_type_description == "Total"] if "enrollment_type_description" in z else z
        t["shown"], t["real"] = g(d).groupby(per)[val].agg(num), g(f).groupby(per)[val].agg(num)
    s = t[(t.rows >= 1.9 * t.records) & (t.exact >= .9)].reset_index()
    return dict(id=i, name=m["name"], office=m.get("attribution"), downloads=m.get("downloadCount"), rows=len(d), full_records_once=len(u), added_up=val, periods=len(t), doubled=[{k: (v.item() if hasattr(v, "item") else v) for k, v in x.items()} for x in s.to_dict("records")])


def same_year():
    """insurance complaints: is one filing year a copy of another?"""
    d = pd.DataFrame(S.get(f"{B}/resource/h2wd-9xfe.json", params={"$limit": 50000}, timeout=60).json()); g = {y: set(map(tuple, x.drop(columns="filing_year").fillna("").astype(str).drop_duplicates().values)) for y, x in d.groupby("filing_year")}
    return [dict(years=[a, b], records=[len(g[a]), len(g[b])], identical=len(g[a] & g[b])) for a, b in zip(sorted(g), sorted(g)[1:]) if len(g[a] & g[b]) > .5 * len(g[b])]


def tolls():
    """Thruway toll files (millions of rows, so the site counts): days that are in twice, checked against the office's other file for the same days."""
    def day(i):
        c = [k["fieldName"] for k in S.get(f"{B}/api/views/{i}.json", timeout=60).json()["columns"] if not k["fieldName"].startswith(":")]; g = ",".join(f"`{k}`" for k in c)
        r = S.get(f"{B}/resource/{i}.json", params={"$query": f"select {g},count(*) as n_ group by {g} |> select date_trunc_ymd(`date`) as d,sum(n_) as rows,count(*) as once,sum(n_*vehicle_count) as shown,sum(vehicle_count) as real group by d order by d limit 5000"}, timeout=175); r.raise_for_status()
        return i, {x["d"][:10]: [int(float(x[k])) for k in ("rows", "once", "shown", "real")] for x in r.json()}
    with ThreadPoolExecutor(3) as ex: D = dict(ex.map(day, ("u86z-3xmg", "r8tn-bjyq", "rd33-n4tx")))
    o = []
    for i, d in D.items():
        a, b = min(d), max(d); gone = [str(x.date()) for x in pd.date_range(a, b) if str(x.date()) not in d]
        for k, v in d.items():
            if v[0] > 1.5 * v[1]: o.append(dict(id=i, day=k, rows=v[0], once=v[1], vehicles_shown=v[2], vehicles_once=v[3], other_file={j: e[k][2] for j, e in D.items() if j != i and k in e}))
        o.append(dict(id=i, first=a, last=b, days=len(d), days_missing=gone))
    return o


def main():
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, F))
    for r in R:
        print(f"== {r['id']} {r['name']} | {r['office']} | downloads {r['downloads']} | rows {r['rows']} once {r['full_records_once']} | periods hit {len(r['doubled'])} of {r['periods']}"); [print("    ", x) for x in r["doubled"][:14]]
    json.dump(dict(checked=time.strftime("%Y-%m-%d"), files=R, complaint_years_that_are_copies=same_year(), thruway=tolls()), open(OUT / "audit.json", "w", encoding="utf8", newline="\n"), indent=1)


if __name__ == "__main__": main()
