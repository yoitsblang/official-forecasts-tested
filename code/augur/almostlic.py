"""F713: started toward a Connecticut license and never got it (plan research/almostlic/PLAN.md).  python -m augur.almostlic"""
import json
import numpy as np, pandas as pd
F = "AUGUR_DATA/liqwait/ct_apps.parquet"; A = pd.Timestamp("2027-01-01")


def load():
    d = pd.read_parquet(F); d["rf"] = pd.to_datetime(d.recordrefreshedon, errors="coerce"); d["iss"] = pd.to_datetime(d.issuedate, errors="coerce"); return d


def ended(d, a="2024-01-01", b="2027-01-01", show=False):
    """licenses first issued and applications run out between a and b, by kind; mass updates (a day with over 5% of a kind's run-out rows of the year and 20 or more) taken out"""
    e = d[(d.status == "EXPIRED APPLICATION") & (d.rf >= a) & (d.rf < b)].copy(); n = e.groupby(["credentialtype", e.rf.dt.year, e.rf.dt.normalize()]).size().rename("n").reset_index(name="n", level=2, allow_duplicates=True) if False else None
    e["y"] = e.rf.dt.year; e["day"] = e.rf.dt.normalize(); day = e.groupby(["credentialtype", "day"]).credentialid.transform("size"); yr = e.groupby(["credentialtype", "y"]).credentialid.transform("size"); mass = (day > .05 * yr) & (day >= 20)
    if show: print("mass days", e[mass].groupby(["credentialtype", "day"]).size().sort_values(ascending=False).head(15).to_dict())
    return d[(d.iss >= a) & (d.iss < b)], e[~mass], e[mass]


def main():
    d = load(); I, E, M = ended(d, show=True); O = {}
    for k in ("RES",):
        i, e, m = I[I.credentialtype == k], E[E.credentialtype == k], M[M.credentialtype == k]; got = set(d[(d.credentialtype == k) & d.iss.notna()].who); got2 = set(d[(d.credentialtype == k) & d.iss.notna() & (d.iss >= "2024-01-01")].who)
        O["real estate"] = dict(licenses=len(i), run_out=len(e), mass=len(m), by_year=pd.DataFrame(dict(issued=i.iss.dt.year.value_counts(), out=e.rf.dt.year.value_counts())).sort_index().to_dict("index"), people_run_out=int(e.who.nunique()), of_them_licensed=int(len(set(e.who) & got)),
                                people_licensed=int(i.who.nunique()), share_people_licensed=round(len(set(i.who) | (set(e.who) & got2)) / len(set(i.who) | set(e.who)), 3), reasons=e.statusreason.fillna("none").value_counts().to_dict(), with_all_mass=round(len(set(i.who)) / len(set(i.who) | set(e.who) | set(m.who)), 3))
    x = d[(d.credentialtype == "RES") & (d.statusreason == "ELIGIBLE FOR LICENSE ISSUANCE")]; age = (A - x.rf).dt.days; O["eligible"] = dict(n=len(x), over_2y=int((age > 730).sum()), within_90=int(age.between(640, 730).sum()), d91_to_365_left=int(age.between(366, 639).sum()), by_half_year=pd.cut(age, [-1, 182, 365, 547, 730, 2000]).value_counts(sort=False).tolist())
    r = d[(d.credentialtype == "RES") & d.iss.notna()]; O["eligible"]["issued_same_half_years"] = [int(((A - r.iss).dt.days.between(a, b)).sum()) for a, b in ((0, 182), (183, 365), (366, 547), (548, 730))]
    T = pd.DataFrame(dict(issued=I.groupby("credentialtype").size(), out=E.groupby("credentialtype").size(), mass=M.groupby("credentialtype").size())).fillna(0).astype(int); nm = d.groupby("credentialtype").credential.agg(lambda s: s.mode().iloc[0] if len(s.mode()) else ""); T["name"] = nm.reindex(T.index); T["ended"] = T.issued + T.out; T["lost"] = (T.out / T.ended).round(3)
    T = T[T.ended >= 100].sort_values("lost", ascending=False); print(T.head(45).to_string()); T.to_csv("research/almostlic/kinds.csv"); json.dump(O, open("research/almostlic/result.json", "w"), indent=1, default=str); print(json.dumps(O, indent=1, default=str))


if __name__ == "__main__": main()
