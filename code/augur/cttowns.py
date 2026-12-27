"""F378: Connecticut's two public files on town finances: do the books balance, are years copies, who is missing? Log: research/cttowns/PLAN.md. python -m augur.cttowns"""
import json, time
from pathlib import Path
import pandas as pd, requests

S = requests.Session(); S.headers["User-Agent"] = "ResearchClient/1.0"; OUT = Path(__file__).resolve().parents[1] / "research/cttowns/audit.json"
q = lambda i, s: pd.DataFrame(S.get(f"https://data.ct.gov/resource/{i}.json", params={"$query": s}, timeout=110).json())


def main():
    L = "fdjf-7z7f"; d = q(L, "select fiscalyear,municipality,count(*) as n,sum(debit) as d,sum(credit) as c group by fiscalyear,municipality limit 5000")
    for k in "ndc": d[k] = pd.to_numeric(d[k]).fillna(0)
    d["off"] = pd.concat([(d.d + d.c).abs(), (d.d - d.c).abs()], axis=1).min(axis=1) / d[["d", "c"]].abs().max(axis=1)      # some towns write credits with a minus, some without
    R = dict(checked=time.strftime("%Y-%m-%d"), town_years=len(d), towns_by_year=d.groupby("fiscalyear").municipality.nunique().to_dict(), balanced_within_1_percent=int((d.off <= .01).sum()), off_over_1=int((d.off > .01).sum()), off_over_10=int((d.off > .1).sum()), off_over_10_by_year=d[d.off > .1].groupby("fiscalyear").size().to_dict())
    def rows(t, y): x = q(L, f"select * where municipality='{t}' and fiscalyear='{y}' limit 50000").drop(columns="fiscalyear").fillna(""); return sorted(map(tuple, x[sorted(x)].astype(str).values)), list(sorted(x))
    k = d.sort_values(["municipality", "fiscalyear"]); R["pairs"] = []
    for (t, g) in k.groupby("municipality"):
        g = g.to_dict("records")
        for a, b in zip(g, g[1:]):
            if a["n"] == b["n"] and abs(a["d"] - b["d"]) < 1:
                x, cx = rows(t, a["fiscalyear"]); y, cy = rows(t, b["fiscalyear"]); R["pairs"].append(dict(town=t, years=[a["fiscalyear"], b["fiscalyear"]], rows=len(x), all_rows_identical=x == y and cx == cy))
    R["stamford"] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in d[d.municipality == "Stamford"].to_dict("records")]
    e = q("e2qt-k238", "select * limit 50000"); n = e.groupby("year").entity_name.unique(); R["newer_file"] = dict(rows=len(e), towns={y: len(v) for y, v in n.items()}, in_2022_not_2023=sorted(set(n["2022"]) - set(n["2023"])))
    s = e[(e.entity_name.str.upper() == "STAMFORD") & (e.function_description == "Total Expenditures")]; R["newer_file"]["stamford_total"] = dict(zip(s.year, s.total)); json.dump(R, open(OUT, "w", encoding="utf8", newline="\n"), indent=1); print(json.dumps(R, indent=1)[:3500])


if __name__ == "__main__": main()
