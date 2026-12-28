"""New homes allowed in Connecticut, town by town: the federal Building Permits Survey against the state's own survey (2026-12-28).

python -m augur.ctpermits get | audit          Rules in research/ctpermits/PLAN.md. Sources: census.gov place files; data.ct.gov stm9-38x4 (by town, from 1990), wmfh-25km (by building size, from 2018)."""
from __future__ import annotations
import csv, json, re, sys, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA

D = DATA / "ctpermits"; OUT = Path("research/ctpermits"); Y = range(2018, 2026); UA = {"User-Agent": "ResearchClient/1.0"}
num = lambda v: int(float(v)) if v not in (None, "") else 0; key = lambda t: re.sub("[^a-z]", "", t.lower())


def get():
    D.mkdir(parents=True, exist_ok=True); B = "https://www2.census.gov/econ/bps/Place/Northeast%20Region/ne"; C = "https://data.ct.gov/resource/"
    L = [(f"{y}.txt", f"{B}{y}a.txt") for y in Y] + [("2026_11.txt", B + "2611y.txt"), ("towns.json", C + "stm9-38x4.json?$limit=400"), ("types.json", C + "wmfh-25km.json?" + urllib.parse.urlencode({"$where": "year>='2018'", "$limit": 5000}))]
    def one(a):
        with urllib.request.urlopen(urllib.request.Request(a[1], headers=UA), timeout=60) as r: (D / a[0]).write_bytes(r.read())
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, L))


def federal(f, towns):
    """{town: [months reported by its main office, homes in 1, 2, 3-4, 5+ unit buildings]}; boroughs go to their town where the name says so."""
    o = {}
    for r in csv.reader(open(D / f, encoding="latin1")):
        if len(r) < 41 or r[1].strip() != "09": continue
        t = towns.get(key(re.sub(r"\s+(town|city|borough|village)$", "", r[16].strip(), flags=re.I)))
        if not t: continue                                       # Fenwick and Groton Long Point, 0 to 5 homes a year
        v = o.setdefault(t, [12, 0, 0, 0, 0]); v[0] = min(v[0], num(r[15].strip()))
        for j, i in enumerate((18, 21, 24, 27)): v[j + 1] += num(r[i].strip())
    return o


def audit():
    J = json.load(open(D / "towns.json")); towns = {key(r["towns"]): r["towns"] for r in J if r["towns"] != "Connecticut"}; hist = {r["towns"]: {y: num(r.get(f"_{y}")) for y in range(1990, 2026)} for r in J}
    typ = {(towns[key(r["places"])], int(r["year"][:4])): r for r in json.load(open(D / "types.json")) if key(r["places"]) in towns}; years, list_ = {}, []
    for y in Y:
        F = federal(f"{y}.txt", towns); g = defaultdict(lambda: [0, 0, 0]); big = small = full50 = over50 = same = 0
        for t, v in F.items():
            s = hist[t][y]; f = sum(v[1:]); a = g["all" if v[0] == 12 else "none" if v[0] == 0 else "some"]; a[0] += 1; a[1] += f; a[2] += s
            b = num(typ[(t, y)]["_5_or_more_units"]) - v[4]; big += b; small += s - f - b
            if v[0] == 12: full50 += s - f >= 50; over50 += f - s >= 50; same += s == f
            if y == 2025: list_.append(dict(town=t, months_reported=v[0], federal=f, state=s, gap=s - f, federal_in_5plus=v[4], state_in_5plus=num(typ[(t, y)]["_5_or_more_units"])))
        fs = sum(a[1] for a in g.values()); ss = sum(a[2] for a in g.values())
        years[y] = dict(federal=fs, state=ss, gap=ss - fs, gap_share=round((ss - fs) / ss, 3), by_months_reported={k: dict(towns=a[0], federal=a[1], state=a[2], gap=a[2] - a[1]) for k, a in g.items()}, gap_in_5plus_buildings=big, gap_in_smaller=small,
                        full_reporters_50_or_more_short=full50, full_reporters_50_or_more_over=over50, full_reporters_equal=same, state_source=typ[("Stamford", y)]["data_source"])
    N = federal("2026_11.txt", towns); st = hist["Stamford"]
    out = dict(years=years, stamford=dict(state={y: st[y] for y in range(1990, 2026)}, jan_nov_2026_federal=sum(N["Stamford"][1:]), months_reported_2026=N["Stamford"][0], in_5plus_2026=N["Stamford"][4], share_of_state_2025=round(st[2025] / hist["Connecticut"][2025], 3), any_town_any_year_higher=sum(v > st[2025] for t, h in hist.items() if t != "Connecticut" for v in h.values())),
               west_hartford=dict(federal={y: sum(federal(f"{y}.txt", towns)["West Hartford"][1:]) for y in (2023, 2024, 2025)}, jan_nov_2026=sum(N["West Hartford"][1:]), months_2026=N["West Hartford"][0], state={y: hist["West Hartford"][y] for y in (2023, 2024, 2025)}),
               jan_nov_2026=dict(federal=sum(sum(v[1:]) for v in N.values()), towns_with_11_months=sum(v[0] == 11 for v in N.values()), towns_with_0=sum(v[0] == 0 for v in N.values())))
    OUT.mkdir(parents=True, exist_ok=True); json.dump(out, open(OUT / "audit.json", "w"), indent=1); list_.sort(key=lambda r: -r["gap"])
    with open(OUT / "list_2025.csv", "w", newline="", encoding="utf8") as fh: w = csv.DictWriter(fh, list_[0]); w.writeheader(); w.writerows(list_)
    print(json.dumps(out["years"][2025], indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "years"})[:1500])


if __name__ == "__main__": {"get": get, "audit": audit}[sys.argv[1]]()
