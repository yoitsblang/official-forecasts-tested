"""F372, an audit of Connecticut's open-data site (data.ct.gov): which files hold whole loads twice,
and which are far behind the update rhythm they promise. No forecast. Rules: research/ctportal/PLAN.md

  python -m augur.ctportal list | batches | rows | big | verify | report
"""
import os, sys, json, io, time, hashlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests

NY = os.environ.get("AUGUR_PORTAL") == "ny"      # the same scan for New York State (F374)
D = Path("AUGUR_DATA/nyportal" if NY else "AUGUR_DATA/ctportal"); D.mkdir(parents=True, exist_ok=True)
OUT = Path("research/nyportal" if NY else "research/ctportal"); S = requests.Session(); S.headers["User-Agent"] = "ResearchClient/1.0"
HOST = "data.ny.gov" if NY else "data.ct.gov"; B = "https://" + HOST
MAX_ROWS = 60000


def get(u, tries=4, **k):
    for i in range(tries):
        try:
            r = S.get(u, timeout=90, **k)
            if r.status_code in (429, 500, 502, 503, 504): raise IOError(r.status_code)
            return r
        except Exception:
            if i == tries - 1: raise
            time.sleep(4 * (i + 1))


def listing():
    out, off = [], 0
    while True:
        r = get("https://api.us.socrata.com/api/catalog/v1", params=dict(domains=HOST, search_context=HOST, only="datasets", limit=100, offset=off)).json()["results"]
        if not r: break
        for x in r:
            q, c = x["resource"], x.get("classification", {})
            out.append(dict(id=q["id"], name=q["name"], updated=q["data_updated_at"] or q["updatedAt"], downloads=q.get("download_count"),
                            meta={m["key"]: m["value"] for m in c.get("domain_metadata", [])}, link=x.get("permalink"), prov=q.get("provenance")))
        off += 100
    json.dump(out, open(D / "list.json", "w", encoding="utf8"), indent=0); print(len(out), "files listed")


def batches():
    """rows per load time: cheap, works for any size"""
    L = json.load(open(D / "list.json", encoding="utf8")); f = D / "batches.json"
    done = json.load(open(f, encoding="utf8")) if f.exists() else {}
    def one(x):
        if x["id"] in done: return
        try:
            r = get(f"{B}/resource/{x['id']}.json", params={"$select": ":created_at,count(*) as n", "$group": ":created_at", "$order": "n desc", "$limit": 3000})
            done[x["id"]] = [[a.get(":created_at"), int(a["n"])] for a in r.json()] if r.status_code == 200 else f"error {r.status_code}"
        except Exception as e: done[x["id"]] = "error " + type(e).__name__
    t = time.time()
    with ThreadPoolExecutor(3) as ex:
        for i, _ in enumerate(ex.map(one, L)):
            if i % 100 == 0: json.dump(done, open(f, "w", encoding="utf8")); print(i, round(time.time() - t), "s", flush=True)
    json.dump(done, open(f, "w", encoding="utf8")); print("done", len(done), Counter(isinstance(v, str) for v in done.values()))


def rows():
    """full download of every file up to MAX_ROWS rows: how often does each complete record appear?"""
    L = json.load(open(D / "list.json", encoding="utf8")); b = json.load(open(D / "batches.json", encoding="utf8")); f = D / "rows.json"
    done = json.load(open(f, encoding="utf8")) if f.exists() else {}
    todo = [x for x in L if x["id"] not in done and isinstance(b.get(x["id"]), list) and 20 <= sum(n for _, n in b[x["id"]]) <= MAX_ROWS]
    def one(x):
        try:
            r = get(f"{B}/resource/{x['id']}.csv", params={"$limit": MAX_ROWS + 1})
            d = pd.read_csv(io.BytesIO(r.content), dtype=str, keep_default_na=False)
            d = d[[c for c in d.columns if not c.startswith(":")]]
            geo = [c for c in d.columns if d[c].str.match(r"^(POINT|MULTI|POLYGON|LINE)", na=False).any() or c in ("location", "geocoded_column", "latitude", "longitude", "lat", "long")]
            d = d.drop(columns=geo)
            k = Counter(hashlib.md5("\x1f".join(v).encode()).hexdigest() for v in d.itertuples(index=False, name=None))
            done[x["id"]] = dict(rows=len(d), cols=d.shape[1], once=sum(v == 1 for v in k.values()), twice=sum(v == 2 for v in k.values()), more=sum(v > 2 for v in k.values()), extra=len(d) - len(k))
        except Exception as e: done[x["id"]] = dict(error=type(e).__name__)
    t = time.time()
    with ThreadPoolExecutor(3) as ex:
        for i, _ in enumerate(ex.map(one, todo)):
            if i % 50 == 0: json.dump(done, open(f, "w", encoding="utf8")); print(i, "of", len(todo), round(time.time() - t), "s", flush=True)
    json.dump(done, open(f, "w", encoding="utf8")); print("done", len(done))


def big():
    """files above MAX_ROWS: let the site itself group the complete records"""
    L = {x["id"]: x for x in json.load(open(D / "list.json", encoding="utf8"))}; b = json.load(open(D / "batches.json", encoding="utf8")); f = D / "big.json"
    done = json.load(open(f, encoding="utf8")) if f.exists() else {}
    todo = sorted((sum(n for _, n in v), i) for i, v in b.items() if isinstance(v, list) and sum(n for _, n in v) > MAX_ROWS and i not in done)
    def one(z):
        n, i = z
        try:
            m = get(f"{B}/api/views/{i}.json").json()
            c = [k["fieldName"] for k in m["columns"] if not k["fieldName"].startswith(":") and k["dataTypeName"] in ("text", "number", "calendar_date", "checkbox", "money", "percent", "date")][:60]
            q = "select " + ",".join(f"`{k}`" for k in c) + ",count(*) as n_ group by " + ",".join(f"`{k}`" for k in c) + " |> select sum(n_) as rows, count(*) as uniq, sum(case(n_=2,1,true,0)) as twice, sum(case(n_>2,1,true,0)) as more"
            r = S.get(f"{B}/resource/{i}.json", params={"$query": q}, timeout=170)
            done[i] = {k: int(v) for k, v in r.json()[0].items()} if r.status_code == 200 else dict(error=str(r.status_code) + " " + r.text[:120])
        except Exception as e: done[i] = dict(error=type(e).__name__)
        v = done[i]; print(i, L[i]["name"][:60], n, v, "loads", len(b[i]), flush=True); json.dump(dict(done), open(f, "w", encoding="utf8"))
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, todo))


# the files where a whole block is in there more than once: id, where-clause of the block, column to add up
BLOCKS = [("nahi-zqrt", "interventiondatetime between '2018-01-01T00:00:00' and '2018-12-31T23:59:59'", "recordcount", "traffic stops by police, all of 2018"),
          ("nahi-zqrt", "department_name='Stamford' and interventiondatetime between '2018-01-01T00:00:00' and '2018-12-31T23:59:59'", "recordcount", "traffic stops, Stamford police, 2018"),
          ("meyk-xprb", "1=1", "total_assessment", "state real property, assessed value"),
          ("pzq4-rqam", "sfy=2017", "total_entry", "children entering state care, fiscal 2017 (by race)"),
          ("dwa8-rgn8", "sfy=2017", "total_entry", "children entering state care, fiscal 2017 (by age)"),
          ("sjxh-skrh", "sfy=2017", "total_entry", "children entering state care, fiscal 2017 (by gender)"),
          ("8j4j-nxky", "sfy=2017", "total", "discharged children, fiscal 2017 (by age)"),
          ("cu87-7qvx", "sfy=2017", "total", "discharged children, fiscal 2017 (by gender)"),
          ("2s8m-2xqm", "sfy=2017", "total", "discharged children, fiscal 2017 (by race)"),
          ("csij-ajuj", "sfy=2013", "total_adoptions", "adoptions, fiscal 2013 (by age)"),
          ("n8x6-s299", "date='2016-12-15T00:00:00'", "total_facility_population_count", "people in state prisons, December 15, 2016"),
          ("n8x6-s299", "date='2017-06-15T00:00:00'", "total_facility_population_count", "people in state prisons, June 15, 2017"),
          ("f8ar-pgu4", "end_quarter_date='2019-09-30T00:00:00'", "average_inmate_population", "average prison population, quarter to September 30, 2019"),
          ("um73-fxm4", "download_date='2022-02-18T00:00:00'", None, "sentenced inmates, February 18, 2022"),
          ("um73-fxm4", "download_date='2025-08-24T00:00:00'", None, "sentenced inmates, August 24, 2025"),
          ("b674-jy6w", "download_date='2022-02-18T00:00:00'", None, "pre-trial inmates, February 18, 2022"),
          ("ekim-wqrr", "dateupdated='2022-07-14T00:00:00'", None, "COVID-19 vaccinations by census tract, July 14, 2022"),
          ("vjim-iz5e", "date='2021-08-12T00:00:00'", None, "COVID-19 vaccinations by age, August 12, 2021"),
          ("ybkg-w5x2", "dateupdated='2021-10-20T00:00:00'", None, "COVID-19 vaccinations by race, October 20, 2021"),
          ("iygb-ftks", "report_period='3/13/2023 - 3/19/2023'", None, "COVID-19 vaccinations in nursing homes, one week of March 2023"),
          ("a56x-q36a", "dateupdated='2022-07-14T00:00:00'", None, "COVID-19 in nursing homes, week to July 13, 2022")]


def verify():
    """ask the site itself, block by block: as the file stands, and with every full record once"""
    out = []
    for i, w, col, what in BLOCKS:
        m = get(f"{B}/api/views/{i}.json").json(); c = [k["fieldName"] for k in m["columns"] if not k["fieldName"].startswith(":") and k["dataTypeName"] in ("text", "number", "calendar_date", "checkbox")]
        if i == "meyk-xprb": c = [k for k in c if k != "exempt_code_desc"]
        g = ",".join(f"`{k}`" for k in c); q = f"select {g},count(*) as n_ where {w} group by {g} |> select sum(n_) as rows,count(*) as uniq,{f"sum(n_*`{col}`) as shown,sum(`{col}`) as once," if col else ""}min(n_) as least,max(n_) as most"
        r = get(f"{B}/resource/{i}.json", params={"$query": q}).json()[0]; o = dict(id=i, name=m["name"], what=what, col=col, **{k: int(float(v)) for k, v in r.items()}); out.append(o); print(o, flush=True)
    r = get(f"{B}/resource/fy7b-hj53.json", params={"$select": ":created_at,count(*) as n", "$group": ":created_at"}).json(); print(r)
    h = get(f"{B}/resource/6urm-da9a.json", params={"$select": ":created_at,count(*) as n,sum(total_project_cost) as cost,sum(total_project_units) as units", "$group": ":created_at"}).json(); print(h)
    m = get(f"{B}/resource/nahi-zqrt.json", params={"$query": "select date_trunc_ym(interventiondatetime) as m,count(*) as n group by m order by m"}).json(); m = {k["m"][:7]: int(k["n"]) for k in m if k.get("m")}
    al = [f"{y}-{k:02d}" for y in range(2013, 2030) for k in range(1, 13)]; al = [k for k in al if min(m) <= k <= max(m)]; yr = [k for k in al if "2014-10" <= k <= "2015-09"]
    stops = dict(first=min(m), last=max(m), empty_months=[k for k in al if k not in m], oct2014_sep2015=sum(m.get(k, 0) for k in yr), state_report_oct2014_sep2015=586849); print(stops)
    f = get(f"{B}/resource/f8ar-pgu4.json", params={"$limit": 50000}).json(); a = {}
    for k in f: a.setdefault(k["end_quarter_date"][:10], {})[k["facility_name"]] = k["average_inmate_population"]
    q = sorted(a); same = [(x, y, len(a[y])) for x, y in zip(q, q[1:]) if a[x] == a[y]]; day = {}
    for x, y in (("2019-04-01", "2019-06-30"), ("2019-07-01", "2019-09-30")):
        d = get(f"{B}/resource/n8x6-s299.json", params={"$query": f"select date,sum(total_facility_population_count) as t where date between '{x}T00:00:00' and '{y}T00:00:00' group by date |> select avg(t) as mean"}).json(); day[y] = round(float(d[0]["mean"]))
    prison = dict(quarters_equal_to_the_one_before=same, mean_of_daily_file=day); print(prison)
    json.dump(dict(blocks=out, marriages=r, housing=h, stops=stops, prison_quarters=prison, checked=time.strftime("%Y-%m-%d")), open(OUT / "audit.json", "w", encoding="utf8", newline="\n"), indent=1)


def report():
    L = {x["id"]: x for x in json.load(open(D / "list.json", encoding="utf8"))}; b = json.load(open(D / "batches.json", encoding="utf8"))
    r = json.load(open(D / "rows.json", encoding="utf8")) if (D / "rows.json").exists() else {}
    print("files", len(L), "read", len(r), "errors", sum("error" in v for v in r.values()))
    A = sorted(((v["extra"] / v["rows"], i) for i, v in r.items() if v.get("rows") and v["extra"]), reverse=True)
    print("with any repeated full record", len(A))
    for s, i in A[:45]: print(f"{s:.1%}", i, L[i]["name"][:70], r[i], "loads", len(b[i]), "downloads", L[i]["downloads"])
    print("\nequal loads (same number of rows loaded at two times)")
    for i, v in b.items():
        if isinstance(v, str) or i not in L: continue
        c = Counter(n for _, n in v if n >= 50)
        if c and max(c.values()) > 1: print(i, L[i]["name"][:70], {k: m for k, m in c.items() if m > 1}, "extra", r.get(i, {}).get("extra"))


if __name__ == "__main__":
    dict(list=listing, batches=batches, rows=rows, big=big, verify=verify, report=report)[sys.argv[1]]()
