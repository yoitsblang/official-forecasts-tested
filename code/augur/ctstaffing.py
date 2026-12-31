"""F657, finding 191. How often are Connecticut's nursing homes under the state's 3.0 hours of hands-on care a resident a day, by the hours they send to Medicare?
python -m augur.ctstaffing count   (ct657.parquet: Payroll Based Journal Daily Nurse Staffing, July 2025 to June 2026, CT MA RI NJ NY, from data.cms.gov)"""
import json
import pandas as pd
F = "AUGUR_DATA/nursing/ct657.parquet"; HANDS = ["Hrs_RN", "Hrs_LPN", "Hrs_CNA", "Hrs_NAtrn", "Hrs_MedAide"]; OFFICE = ["Hrs_RNDON", "Hrs_RNadmin", "Hrs_LPNadmin"]

def days():
    d = pd.read_parquet(F)
    for c in HANDS + OFFICE + ["MDScensus"]: d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["day"] = pd.to_datetime(d.WorkDate.astype(str)); d = d.drop_duplicates(["PROVNUM", "WorkDate"]); d = d[d.MDScensus >= 10].copy()
    d["hands"] = d[HANDS].sum(axis=1) / d.MDScensus; d["all"] = d.hands + d[OFFICE].sum(axis=1) / d.MDScensus; return d[d.hands.between(1, 12)]

def count():
    d = days(); out = {}
    for s, x in d.groupby("STATE"):
        w = x.day.dt.weekday >= 5; h = x.assign(u=x.hands < 3, a=x["all"] < 3).groupby("PROVNUM")[["u", "a"]].sum()
        out[s] = dict(homes=len(h), days=len(x), under=round(float((x.hands < 3).mean()), 4), weekday=round(float((x[~w].hands < 3).mean()), 4), weekend=round(float((x[w].hands < 3).mean()), 4), under_27=round(float((x.hands < 2.7).mean()), 4), under_with_office=round(float((x["all"] < 3).mean()), 4),
                      never=int((h.u == 0).sum()), days_30=int((h.u >= 30).sum()), days_90=int((h.u >= 90).sum()), office_30=int((h.a >= 30).sum()), office_90=int((h.a >= 90).sum()), quarters={str(q): round(float((g.hands < 3).mean()), 4) for q, g in x.groupby(x.day.dt.to_period("Q"))})
    json.dump(out, open("research/ctstaffing/count.json", "w"), indent=1); print(json.dumps(out["CT"]))

if __name__ == "__main__": count()
