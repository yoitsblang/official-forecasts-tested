"""F608: do the city's boiler permits and its energy reports agree on who burns No. 4 oil? Plan: research/no4oil/PLAN.md
python -m augur.oilfiles"""
import json, re
import pandas as pd
from augur.no4oil import burners, load, KBTU, OUT


def net(a):
    b = a[a.fuel_oil_4 > 0]; k = b[b.parent_property_id.ne(b.property_id)]; up = set(zip(k.parent_property_id, k.y)); return b[[(i, y) not in up for i, y in zip(b.property_id, b.y)]]


def main(day="2026-12-30"):
    a = burners(); W = a.set_index(["property_id", "y"]); b = net(a); T = pd.Timestamp(day); d = load(); per = dict(tuple(d.groupby("b"))); J = {"properties": b.groupby("y").size().to_dict(), "million gallons": (b.groupby("y").fuel_oil_4.sum() / KBTU / 1e6).round(1).to_dict()}; R = []
    for x in b[b.y.eq(2025)].itertuples():
        q = re.findall(r"\d{7}", str(x.nyc_building_identification)); g = [per[k] for k in q if k in per]; g = pd.concat(g) if g else d.iloc[:0]; c = g[(g.e >= T) & g.status.eq("CURRENT")]; no4 = bool(c.n4.any()); o = c[~c.n4 & c.primaryfuel.isin(["NO2FUEL", "NO2FUELB2", "NATURALGAS"])]; p = W.loc[(x.property_id, 2024)] if (x.property_id, 2024) in W.index else None
        R.append(dict(no4=no4, other=len(o) > 0 and not no4, two=bool(o.primaryfuel.str.startswith("NO2").any() or o.secondaryfuel.fillna("").str.startswith("NO2").any()), before=bool(len(o) and o.i.min() < pd.Timestamp(2025, 1, 1)), allbefore=bool(len(o) and o.i.max() < pd.Timestamp(2025, 1, 1)), infile=len(g) > 0, one=len(q) == 1, onlyfour=x.fuel_oil_2 == 0, gal=x.fuel_oil_4 / KBTU, g24=None if p is None else p.fuel_oil_4 / KBTU, ran=bool(g.n4.any()), school=x.primary_property_type == "K-12 School", issued=o.i.max() if len(o) else pd.NaT))
    r = pd.DataFrame(R); m = r[r.other & r.two]; e = m[m.allbefore]; J["2025"] = {"burners": len(r), "current No. 4 permit": int(r.no4.sum()), "current permit for No. 2 or gas only": int(r.other.sum()), "of these No. 2": len(m), "No. 2 permit issued before 2025": len(e), "of these reported no No. 2 oil at all": int(e.onlyfour.sum()), "of these one building number": int(e.one.sum()), "gallons of No. 4 these reported 2025": int(e.gal.sum()), "same ones 2024": int(e.g24.fillna(0).sum()), "reported No. 4 in 2024 too": int((e.g24 > 0).sum()), "schools": int(e.school.sum()), "had a No. 4 permit before in the file": int(e.ran.sum()), "No. 2 permits by year issued": m.issued.dt.year.value_counts().sort_index().to_dict()}
    z = r[~r.no4 & ~r.other]; J["2025"].update({"neither": len(z), "neither, No. 4 permit ran out": int((z.infile & z.ran).sum()), "neither, building not in the file": int((~z.infile).sum()), "neither, million gallons": round(z.gal.sum() / 1e6, 1), "neither, schools": int(z.school.sum()), "middle gallons": round(r.gal.median())}); w = b[b.y.eq(2024)]; n = [W.loc[(i, 2025)] for i in w.property_id if (i, 2025) in W.index]; still = sum(x.fuel_oil_4 > 0 for x in n); new = int((~b[b.y.eq(2025)].property_id.isin(w.property_id)).sum()); J["2024 burners a year later"] = dict(all=len(w), again=len(n), still=still, stopped=len(n) - still, new_or_back=new); J["forecast 2026"] = round(len(r) * still / len(w) + new * len(r) / len(w))
    c = d[d.n4 & d.status.eq("CURRENT") & (d.e >= T)]; J["No. 4 permits"] = {"buildings with a current one": c.b.nunique(), "last end": str(c.e.max())[:10], "issue date after June 30, 2024": int((d.n4 & (d.i > "2024-06-30")).sum())}; new = d[d.primaryfuel.isin(["NO2FUEL"]) & (d.i >= "2024-01-01")]; J["rows per building with several requests"] = round(float((d.groupby("b").size() > 1).mean()), 3)
    print(json.dumps(J, indent=1, default=str)); (OUT / "files.json").write_text(json.dumps(J, indent=1, default=str)); return r


if __name__ == "__main__": main()
