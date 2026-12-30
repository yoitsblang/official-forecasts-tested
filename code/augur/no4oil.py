"""F608: who still has a permit to burn No. 4 heating oil in New York before the ban of July 1, 2027. Plan: research/no4oil/PLAN.md
python -m augur.no4oil count | second"""
import sys, json
from pathlib import Path
from .paths import DATA
import pandas as pd
D = DATA / "no4oil"; OUT = Path(__file__).resolve().parents[1] / "research/no4oil"


def load():
    d = pd.read_csv(D / "permits.csv", dtype=str)
    for a, b in (("i", "issuedate"), ("e", "expirationdate")): d[a] = pd.to_datetime(d[b].str[:10], errors="coerce")
    d["one"], d["two"] = d.primaryfuel.eq("NO4FUEL"), d.secondaryfuel.eq("NO4FUEL"); d["n4"] = d.one | d.two; ok = d.bin.fillna("").str.match(r"^[1-5]\d{6}$") & ~d.bin.fillna("").str.match(r"^[1-5]0{6}$"); d["b"] = d.bin.where(ok, "adr:" + d.house.fillna("") + d.street.fillna("") + d.borough.fillna("")); return d


def count(day="2026-12-30"):
    d = load(); T = pd.Timestamp(day); J = {}; cur = d[d.n4 & d.status.eq("CURRENT") & (d.e >= T)]; g = cur.groupby("b"); J["current permits naming No. 4"] = len(cur); J["buildings"] = g.ngroups; J["as main fuel"] = int(g.one.any().sum()); J["only as second fuel"] = int((~g.one.any()).sum()); J["main fuel of those"] = cur[~cur.one].primaryfuel.value_counts().to_dict(); J["end"] = {str(k): int(v) for k, v in cur.e.dt.strftime("%Y-%m").value_counts().sort_index().items()}; J["boroughs"] = g.borough.first().value_counts().to_dict(); J["issued"] = {str(k): int(v) for k, v in cur.i.dt.year.value_counts().sort_index().items()}
    other = d[~d.n4 & d.primaryfuel.notna() & d.primaryfuel.ne("NONE")]; last4 = d[d.n4].groupby("b").i.max(); o = other.merge(last4.rename("l4"), left_on="b", right_index=True); o = o[o.i > o.l4].sort_values("i").drop_duplicates("b"); J["buildings that ever had No. 4 in this file"] = d[d.n4].b.nunique(); J["newer permit for another fuel"] = len(o); J["still a current No. 4 permit as well"] = int(o.b.isin(cur.b).sum()); J["changed, by year"] = {str(k): int(v) for k, v in o.i.dt.year.value_counts().sort_index().items()}; r = o[o.i >= "2024-01-01"]; J["new fuel since 2024"] = r.primaryfuel.value_counts().to_dict(); J["changed in the last 12 months"] = int((o.i > T - pd.DateOffset(months=12)).sum())
    x = d[d.n4 & ~d.b.isin(cur.b) & ~d.b.isin(o.b)]; J["last known No. 4, ran out, nothing newer"] = x.b.nunique(); l = x.groupby("b").e.max(); J["of these ran out since 2024"] = int((l >= "2024-01-01").sum()); J["by year of end"] = {str(k): int(v) for k, v in l.dt.year.value_counts().sort_index().tail(8).items()}
    print(json.dumps(J, indent=1)); (OUT / "result.json").write_text(json.dumps(J, indent=1)); return d, cur, o, x


KBTU = 146.0  # thousand Btu in a gallon of No. 4 oil (EPA Portfolio Manager)


def burners():
    a = pd.read_csv(D / "ll84.csv", dtype=str); a.columns = [c.replace("_use_kbtu", "") for c in a.columns]
    for c in ("fuel_oil_2", "fuel_oil_4", "natural_gas", "district_steam", "property_gfa_self_reported"): a[c] = pd.to_numeric(a[c].fillna("").str.replace(",", ""), errors="coerce").fillna(0)
    a["y"] = a.report_year.astype(int); a["same"] = a.year_ending.str[:4].eq(a.report_year); a = a.sort_values("fuel_oil_4", ascending=False).drop_duplicates(["property_id", "y"]); a["kid"] = a.parent_property_id.str.fullmatch(r"\d+") & a.parent_property_id.ne(a.property_id); return a


def second():
    a = burners(); J = {"rows": len(a), "year ending in the report year": round(a.same.mean(), 3)}; b = a[a.fuel_oil_4 > 0]; J["properties"] = b.groupby("y").size().to_dict(); J["without parts of a bigger property"] = b[~b.kid].groupby("y").size().to_dict(); J["million gallons"] = (b[~b.kid].groupby("y").fuel_oil_4.sum() / KBTU / 1e6).round(1).to_dict(); J["all properties reporting"] = a.groupby("y").size().to_dict(); W = a.set_index(["property_id", "y"])
    for y in (2022, 2023, 2024):
        n = b[b.y.eq(y)].property_id; w = [W.loc[(i, y + 1)] if (i, y + 1) in W.index else None for i in n]; r = [x for x in w if x is not None]; s = [x for x in r if x.fuel_oil_4 == 0]; new = b[b.y.eq(y + 1) & ~b.property_id.isin(n)]; J[f"{y} burners a year later"] = dict(all=len(n), no_report=len(n) - len(r), still=len(r) - len(s), stopped=len(s), share_stopped=round(len(s) / len(r), 3), to_no2=sum(x.fuel_oil_2 > 0 for x in s), gas_only=sum(x.fuel_oil_2 == 0 and x.natural_gas > 0 for x in s), steam_or_none=sum(x.fuel_oil_2 == 0 and x.natural_gas == 0 for x in s), new_or_back=len(new))
    z = b[b.y.eq(2025)].copy(); z["gal"] = z.fuel_oil_4 / KBTU; J["2025"] = dict(n=len(z), gallons_middle=round(z.gal.median()), over_10000=int((z.gal > 10000).sum()), under_1000=int((z.gal < 1000).sum()), borough=z.borough.str.upper().value_counts().to_dict(), type=z.primary_property_type.value_counts().head(5).to_dict(), also_gas=int((z.natural_gas > 0).sum()), also_no2=int((z.fuel_oil_2 > 0).sum())); d = load(); cur = set(d[d.n4 & d.status.eq("CURRENT") & (d.e >= "2026-12-30")].b); ran = set(d[d.n4].b); oth = d[~d.n4 & d.primaryfuel.notna() & d.primaryfuel.ne("NONE") & (d.i >= "2025-01-01")]; bins = z.nyc_building_identification.fillna("").str.findall(r"\d{7}"); J["2025"]["with a current No. 4 permit"] = int(sum(any(q in cur for q in x) for x in bins)); J["2025"]["ever a No. 4 permit in the file"] = int(sum(any(q in ran for q in x) for x in bins)); J["2025"]["permit for another fuel since 2025"] = int(sum(any(q in set(oth.b) for q in x) for x in bins)); print(json.dumps(J, indent=1, default=int)); (OUT / "result2.json").write_text(json.dumps(J, indent=1, default=int)); return a, z


if __name__ == "__main__": dict(count=count, second=second)[sys.argv[1]]()
