"""The checks behind finding 211. python -m augur.cachecks <folder> <out.json>  (run augur.caaudit first)"""
import sys, json, re, numpy as np, pandas as pd
from pathlib import Path


def same(D):
    P = lambda k: pd.read_parquet(D / f"{k}.pq", columns=["entityname", "fiscalyear", "path", "linedescription", "value"]); C = lambda k: pd.read_csv(D / f"{k}.csv"); O = {}
    for t, led, col in (("ykhf-vfsr", "cityexp", "total_expenditures"), ("ky7j-fsk5", "cityrev", "total_revenues"), ("miui-wb29", "couexp", "total_expenditures"), ("da2q-agh9", "courev", "total_revenues")):
        a = C(t).groupby(["entity_name", "fiscal_year"])[col].sum(); b = P(led).groupby(["entityname", "fiscalyear"]).value.sum(); j = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna(); d = j.a - j.b; O[led] = dict(compared=len(j), differ=int((d.abs() > 1).sum()), dollars=float(d.sum()))
    r = P("cityrev"); r = r[r.fiscalyear >= 2017]
    for t, col, w in (("w8wj-pebu", "transient_occupancy_tax", "Transient"), ("v3bn-nbih", "utility_users_taxes", "Utility User")):
        a = C(t).groupby(["city_name", "fiscal_year"])[col].sum(); a = a[a != 0]; b = r[r.linedescription.str.contains(w, na=False)].groupby(["entityname", "fiscalyear"]).value.sum(); j = pd.concat([a, b], axis=1, keys=["a", "b"]).loc[a.index].fillna(0); O[w] = dict(compared=len(j), differ=int(((j.a - j.b).abs() > 1).sum()))
    return O


def fuel(D):
    s = pd.read_parquet(D / "strrev.pq"); a = pd.read_csv(D / "ykhf-vfsr.csv"); a["n"] = a.entity_name.str.lower().replace({"angels": "angels camp"}); pop = a.drop_duplicates(["n", "fiscal_year"]).set_index(["n", "fiscal_year"]).estimated_population; s["n"] = s.entityname.str.lower()
    k = s.linedescription.str.extract(r"^Section (2103|2105|2107), Streets and Highways Code$")[0].where(lambda v: v.notna(), s.linedescription.isin(["Road Maintenance and Rehabilitation Account (SB 1)", "Road Maintenance and Rehabilitation Program (RMRP)"]).map({True: "SB1", False: None})); v = s.assign(k=k).dropna(subset=["k"]).groupby(["n", "fiscalyear", "k"]).value.sum()
    base = s[["n", "fiscalyear"]].drop_duplicates(); T = pd.concat([base.assign(k=q) for q in ("2103", "2105", "2107", "SB1")]); T["usd"] = [v.get((n, y, q), 0.) for n, y, q in zip(T.n, T.fiscalyear, T.k)]; T["pop"] = [pop.get((n, y), np.nan) for n, y in zip(T.n, T.fiscalyear)]; T = T[T["pop"] > 0]; T["pc"] = T.usd / T["pop"]; m = T[T.usd > 0].groupby(["fiscalyear", "k"]).pc.median(); T["exp"] = T["pop"] * [m[(y, q)] for y, q in zip(T.fiscalyear, T.k)]; T.to_parquet(D / "fuel.pq"); g = T.groupby("n")[["usd", "exp"]].sum(); r = g.usd / g.exp
    return dict(cities=len(g), received=float(g.usd.sum()), formula=float(g.exp.sum()), within15=int(((r - 1).abs() <= .15).sum()), within5=int(((r - 1).abs() <= .05).sum()), outside=r[(r - 1).abs() > .15].round(2).to_dict())


def late(D):
    L = pd.read_parquet(D / "late.pq"); L["failed"] = L.status.str.contains("ail", na=False); c = L[L.kind == "Cities"]; s = L[(L.kind == "Special Districts") & L.failed]; q = s.groupby(["county", "name"]).fy.nunique()
    return dict(cities=c.groupby("fy").size().to_dict(), all_seven=int((c.groupby("name").fy.nunique() == 7).sum()), districts_failed=s.groupby("fy").size().to_dict(), failed_three_or_more=int((q >= 3).sum()))


if __name__ == "__main__":
    D = Path(sys.argv[1]); t = pd.read_parquet(D / "taxlevy.pq"); o = dict(same=same(D), fuel=fuel(D), late=late(D), levy_2009_share=float(t[(t.fiscalyear == 2009) & (t.entityname == "West Covina") & t.linedescription.str.contains("Levy_.*School")].value.sum() / t[t.fiscalyear == 2009].value.sum()), relief_line_2026=float(t[(t.fiscalyear == 2026) & (t.county == "San Benito") & t.linedescription.str.contains("HOPTR")].value.sum())); json.dump(o, open(sys.argv[2], "w"), indent=1, default=lambda v: int(v) if hasattr(v, "item") else str(v)); print(json.dumps(o, default=str)[:2500])
