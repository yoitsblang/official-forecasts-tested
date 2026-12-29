"""F478: Connecticut's school air quality grants, announced against paid. Rules: research/schoolair/PLAN.md.
python -m augur.schoolair [get]"""
import json, sys, urllib.parse, urllib.request
import pandas as pd
D = "AUGUR_DATA/hvac/"; LINE = "Grants for schl air qua improv"

def get():
    for i, q, f in (("i8j3-btmw", {"$limit": 5000}, "awards.csv"), ("ajdm-rvz7", {"$where": f"department='{LINE}'", "$limit": 50000}, "pay.csv")):
        urllib.request.urlretrieve(f"https://data.ct.gov/resource/{i}.csv?" + urllib.parse.urlencode(q), D + f)

REGION = {"REGION DISTRICT 18 TREASURER": "18", "REGION DISTRICT 5 TREASURER": "5", "REGION DISTRICT 13 TREASURER": "13", "REGIONAL DISTRICT 10 TREASURER": "10", "REGIONAL SCHOOL DISTRICT 8": "8"}
def town(v):
    if v in REGION: return "Regional School District " + REGION[v]
    for t in ("TOWN OF ", "CITY OF ", " TOWN TREASURER", " TREASURER"): v = v.replace(t, "")
    return v.title()

def main():
    a = pd.read_csv(D + "awards.csv"); p = pd.read_csv(D + "pay.csv"); a["town"] = a.town_or_district.str.title(); p["town"] = p.vendor.map(town)
    a["dead"] = a.general_project_description.str.contains("cancel", case=False, na=False)
    out = dict(rounds={}, canceled={}, newest=p.payment_date.max()[:10])
    for y, g in a.groupby("fiscal_year"): out["rounds"][int(y)] = dict(n=len(g), dollars=round(g.state_award.sum(), 2), canceled=int(g.dead.sum()), canceled_dollars=round(g[g.dead].state_award.sum(), 2))
    out["canceled"] = {k: [len(g), round(g.state_award.sum(), 2)] for k, g in a[a.dead].groupby("town")}
    u = p.town.str.contains("Uconn"); out["uconn"] = round(p[u].amount.sum(), 2); p = p[~u].copy(); w = (p.town == "Waterbury") & p.contract_number.astype(str).str.startswith("23"); out["paid_on_canceled"] = round(p[w].amount.sum(), 2); p = p[~w]  # Waterbury's first-round grants were all canceled
    p["round"] = 2000 + p.contract_number.astype(str).str[:2].astype(int); out["paid_by_round"] = {int(k): [round(v, 2), int(n)] for k, v, n in p.groupby("round").agg(a=("amount", "sum"), n=("contract_number", "nunique")).itertuples()}; assert set(p.town) <= set(a.town), set(p.town) - set(a.town)
    t = pd.DataFrame(dict(alive=a[~a.dead].groupby("town").state_award.sum(), first=a[~a.dead & (a.fiscal_year == 2023)].groupby("town").state_award.sum(), paid=p.groupby("town").amount.sum())).fillna(0); t["open"] = t.alive - t.paid
    z = t[(t.alive > 0) & (t.paid == 0)].sort_values("alive", ascending=False)
    out.update(alive=round(t.alive.sum(), 2), paid=round(t.paid.sum(), 2), open=round(t.open.sum(), 2), towns=len(t), nothing={k: round(v, 2) for k, v in z.alive.items()}, nothing_dollars=round(z.alive.sum(), 2), complete=int((t.open.abs() <= 100).sum()), table={k: [round(x, 2) for x in r] for k, r in zip(t.index, t.values.tolist())})
    out["paid_by_year"] = {int(k): round(v, 2) for k, v in p.groupby("fiscal_year").amount.sum().items()}
    json.dump(out, open("research/schoolair/audit.json", "w"), indent=1); print({k: v for k, v in out.items() if k != "table"})

if __name__ == "__main__": get() if "get" in sys.argv else main()
