"""F477: which fire and service districts get the state's car-tax-cap grant? Rules: research/cartaxcap/PLAN.md.
python -m augur.cartaxcap"""
import json, sys
import numpy as np, pandas as pd
D = "AUGUR_DATA/cartaxcap/"; CAP = 32.46

def tables():
    m = pd.read_csv(D+"emyx-j53e.csv").rename(columns={"mill_rate_real_personal": "r", "mill_rate_motor_vehicle": "v", "fiscal_year": "fy"})
    m["r"] = m.r.fillna(m.mill_rate); m["v"] = m.v.fillna(0)
    s = m.municipality.str.split(" - ", n=1); m["town"] = s.str[0].str.strip(); m["dist"] = s.str[1]
    t = m[m.dist.isna()].drop_duplicates(["town", "fy"]).set_index(["town", "fy"]).r
    d = m[m.dist.notna() & m.r.notna()].copy(); d["tr"] = [t.get((a, b), np.nan) for a, b in zip(d.town, d.fy)]
    l = pd.read_csv(D+"levy.csv").rename(columns={"municipality_district": "municipality", "fiscal_year": "fy", "net_motor_vehicle_tax_levy": "mv", "supplemental_mv": "sup"})
    d = d.merge(l[["municipality", "fy", "mv", "sup"]].drop_duplicates(["municipality", "fy"]), on=["municipality", "fy"], how="left")
    g = pd.read_csv(D+"webp-fgt3.csv").set_index(["town_name", "year"]).total_net_motor_vehicle
    return d, l, g

# one short key per district; names differ between years and files
KEY = [("Middletown - City Fire", "Middletown City Fire", "MIDDLETOWN CITY FD"), ("Middletown - South", "Middletown South Fire", "SOUTH FIRE DISTRICT"), ("Middletown - Westfield", "Middletown Westfield Fire", "WESTFIELD FIRE"),
  ("Bloomfield - Blue", "Bloomfield Blue Hills Fire", "BLUE HILLS"), ("Bloomfield - Center", "Bloomfield Center Fire", "BLOOMFIELD CENTER"), ("Simsbury - Simsbury", "Simsbury Fire", "SIMSBURY FIRE"),
  ("Stafford - Town Of", "Stafford Springs", "STAFFORD SPRINGS"), ("Norwich - City", "Norwich City Consolidated", "NORWICH - CCD"), ("Norwich - Town", "Norwich Town Consolidated", "NORWICH - TCD"),
  ("Windham - Willim", "Windham District 2", "WINDHAM SPECIAL SERVICES DISTRICT 2"), ("Windham - Windham District #2", "Windham District 2", ""), ("Windham - Windham First", "Windham First", "WINDHAM FIRST"),
  ("West Haven - Fire District 2", "West Haven West Shore", "WEST SHORE"), ("West Haven - Fire District 3", "West Haven Allingtown", "ALLINGTOWN"), ("West Haven - First", "West Haven First", "FIRST FIRE TAX"),
  ("Barkhamsted - Bark", "Barkhamsted Fire", "BARKHAMSTED FIRE"), ("Cromwell - Crom", "Cromwell Fire", "CROMWELL FIRE"), ("Enfield - #1", "Enfield No. 1", "ENFIELD FIRE DISTRICT NO 1"), ("Enfield - #2", "Enfield Thompsonville", "THOMPSONVILLE FIRE DEPT"),
  ("Enfield - #3", "Enfield Hazardville", "HAZARDVILLE"), ("Enfield - #4", "Enfield North Thompsonville", "NORTH THOMPSONVILLE"), ("Enfield - #5", "Enfield Shaker Pines", "SHAKER PINES"), ("Putnam - Putnam Sp", "Putnam Special Services", "PUTNAM SPECIAL")]
# paid to the town, shown under the district's name on the aid list (2024: West Haven's second payment)
def paid():
    p = {}
    for y in range(2024, 2028):
        a = pd.read_csv(D+f"mvp{y}.csv")
        for _, k, v in KEY:
            if not v: continue
            q = a[a.vendor.str.startswith(v)].amount.sum()
            if q > 0: p[k, y] = float(q)
    s = pd.read_csv(D+"sdcm-adr4.csv"); s["mv"] = pd.to_numeric(s.motor_vehicle_tax, errors="coerce").fillna(0)
    for n, k in (("Middletown City FD", "Middletown City Fire"), ("Norwich - CCD", "Norwich City Consolidated"), ("Norwich - TCD", "Norwich Town Consolidated"), ("Windham Special Services District 2", "Windham District 2")):
        for r in s[s.grantee == n].itertuples():
            if r.mv > 0: p[k, int(r.fiscal_year)] = float(r.mv)
    for r in s[s.grantee.astype(str).str.contains("Allingtown")].itertuples():
        if r.mv > 0: p["West Haven Allingtown", int(r.fiscal_year)] = float(r.mv)
    p["West Haven Allingtown", 2024] = 1302848.66
    return p

def main():
    d, l, g = tables(); p = paid()
    once = set(l[(l.fy.between(2019, 2025)) & (l.mv > 0)].municipality)
    d["k"] = [next((k for a, k, _ in KEY if x.startswith(a)), None) for x in d.municipality]
    ever = set(d[d.municipality.isin(once)].k.dropna()); other = sorted({x for x in once if " - " in x and not any(x.startswith(a) for a, _, _ in KEY)})
    d["ex"] = d.r-(CAP-d.tr).clip(lower=0); d["touch"] = d.tr+d.r > CAP+1e-9
    k = d[d.k.isin(ever)].copy(); L = lambda t, fy: float(g.get((t, fy-2), np.nan))
    rows = []
    for a in k.itertuples():
        G = int(a.fy)+1; rows.append(dict(k=a.k, town=a.town, G=G, tr=a.tr, r=a.r, v=a.v, ex=a.ex, touch=bool(a.touch), paid=p.get((a.k, G), 0.0), mv=a.mv, sup=a.sup))
    R = pd.DataFrame(rows).sort_values(["k", "G"]).drop_duplicates(["k", "G"], keep="last"); by = {(x.k, x.G): x for x in R.itertuples()}
    def base(key, G):          # taxable cars from an earlier year, moved with the town's car list
        for h in range(G-1, 2021, -1):
            x = by.get((key, h))
            if x is None: continue
            b = x.paid/x.ex*1000 if x.paid > 0 and x.ex > 0 else ((x.mv or 0)/x.v*1000*1.12 if x.v > 0 and x.mv == x.mv and x.mv > 0 else None)
            if b: return b*L(x.town, G-1)/L(x.town, h-1), h, x.paid > 0
        return None
    out = dict(other_once_taxed=other, years={}, missing=[], test=[])
    for G in range(2024, 2029):
        q = R[(R.G == G) & R.touch]
        out["years"][G] = dict(touched=len(q), car_rate=int((q.v > 0).sum()), car_rate_paid=int(((q.v > 0) & (q.paid > 0)).sum()), zero=int((q.v == 0).sum()), zero_paid=int(((q.v == 0) & (q.paid > 0)).sum()), paid=round(q.paid.sum()))
        for x in q.itertuples():
            b = base(x.k, G)
            if x.paid == 0: out["missing"].append(dict(k=x.k, G=G, v=x.v, diff=round(x.ex, 3), cars=round(b[0]) if b else None, est=round(b[0]*x.ex/1000) if b else None, base_year=b[1] if b else None))
            elif b and b[2]: out["test"].append(dict(k=x.k, G=G, paid=round(x.paid), est=round(b[0]*x.ex/1000), ratio=round(b[0]*x.ex/1000/x.paid, 3)))
    # the state's own arithmetic, found by the second count: (car levy + supplemental levy) / car rate x difference
    q = R[(R.paid > 0) & R.G.between(2024, 2027) & R.v.gt(0)]; f = (q.mv.fillna(0)+q["sup"].fillna(0))/q.v*q.ex
    out["formula"] = dict(paid=len(q), within_a_dollar=int(((f-q.paid).abs() < 1).sum()), paid_dollars=round(q.paid.sum(), 2), formula_dollars=round(f.sum(), 2))
    print(out["formula"]); print(q.assign(f=f)[((f-q.paid).abs() >= 1)][["k", "G", "paid", "f"]].to_string())
    unt = R[(~R.touch) & (R.paid > 0)]; out["paid_not_touched"] = [[x.k, x.G, x.paid] for x in unt.itertuples()]
    json.dump(out, open("research/cartaxcap/audit.json", "w"), indent=1)
    for G, v in out["years"].items(): print(G, v, "missing est", sum(z["est"] or 0 for z in out["missing"] if z["G"] == G))
    for z in out["missing"]: print(z)
    t = [z["ratio"] for z in out["test"]]; print("test", len(t), "median", np.median(t), "10-90", np.quantile(t, [.1, .9]).round(3), "sum", sum(z["est"] for z in out["test"])/sum(z["paid"] for z in out["test"]))
    print("other", other); print("paid not touched", out["paid_not_touched"])

if __name__ == "__main__": main()
