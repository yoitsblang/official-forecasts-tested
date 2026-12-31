"""F615, second question: when inspections of broken elevators are slow, the Buildings Department's complaint count falls although more people call 311.
python -m augur.elevcalls fresh (2010 to 2019) | now (2020 to 2026)"""
import json, sys
import numpy as np, pandas as pd
D = "AUGUR_DATA/skippedtests/"; OUT = "research/skippedtests/"
SUB = [(r"\bSTREET\b", "ST"), (r"\bAVENUE\b", "AVE"), (r"\bBOULEVARD\b", "BLVD"), (r"\bROAD\b", "RD"), (r"\bPLACE\b", "PL"), (r"\bDRIVE\b", "DR"), (r"\bPARKWAY\b", "PKWY"), (r"\bCOURT\b", "CT"), (r"\bTERRACE\b", "TER"), (r"\bLANE\b", "LN"),
       (r"\bEAST\b", "E"), (r"\bWEST\b", "W"), (r"\bNORTH\b", "N"), (r"\bSOUTH\b", "S"), (r"\bSAINT\b", "ST"), (r"(\d+)(ST|ND|RD|TH)\b", r"\1")]
KIND = ["Elevator - Defective/Not Working", "Elevator - Single Device On Property/No Alternate Service", "Elevator - Multiple Devices On Property"]


def norm(x):
    x = x.fillna("").str.upper().str.replace(r"[^A-Z0-9\- ]", "", regex=True)
    for a, b in SUB: x = x.str.replace(a, b, regex=True)
    return x.str.replace(r"\s+", " ", regex=True).str.strip()


def load(sr, comp, y0, end):
    s = pd.read_csv(D + sr, dtype=str).drop_duplicates("unique_key"); s = s[s.descriptor.isin(KIND)]; s["day"] = pd.to_datetime(s.created_date).dt.normalize(); s = s[(s.day >= y0) & (s.day < end)]; s["a"] = norm(s.incident_address); s = s[s.a != ""]; s["id"] = range(len(s))
    c = pd.read_csv(D + comp, dtype=str).drop_duplicates("complaint_number"); f = lambda x: pd.to_datetime(x, format="%m/%d/%Y", errors="coerce")
    c["e"], c["i"] = f(c.date_entered), f(c.inspection_date); c["a"] = norm(c.house_number.fillna("") + " " + c.house_street.fillna("")); c["w"] = (c.i - c.e).dt.days; c["stop"] = c.i.fillna(pd.Timestamp("2026-12-30")); return s, c


def run(s, c, y0, end):
    j = s[["id", "a", "day"]].merge(c[["a", "e", "stop"]], on="a"); s["wait"] = s.id.isin(j[(j.e < j.day) & (j.day <= j.stop)].id); s["new"] = s.id.isin(j[(j.e >= j.day) & (j.e <= j.day + pd.Timedelta(days=3))].id)
    k = s[s.a.isin(set(c.a))]; F = k.groupby("wait").new.agg(["mean", "size"]); c = c[(c.e >= y0) & (c.e < end)]
    R = pd.DataFrame({"calls": s.groupby(s.day.dt.to_period("Q")).size(), "records": c.groupby(c.e.dt.to_period("Q")).size(), "median_wait": c.groupby(c.e.dt.to_period("Q")).w.median(), "during": s.groupby(s.day.dt.to_period("Q")).wait.mean()}); R["per100"] = 100 * R.records / R.calls
    y = s.day.dt.year; cy = c.e.dt.year; Y = pd.DataFrame({"calls": s.groupby(y).size(), "calling_addresses": s.groupby(y).a.nunique(), "records": c.groupby(cy).size(), "median_wait": c.groupby(cy).w.median(), "over40": c.assign(o=c.w > 40).groupby(cy).o.mean().round(3), "over100": c.assign(o=c.w > 100).groupby(cy).o.mean().round(3), "while_waiting": s.groupby(y).wait.mean().round(3)})
    q = R[["median_wait", "during", "per100"]].corr(method="spearman").round(2)
    return dict(F=dict(waiting=[round(float(F["mean"][True]), 3), int(F["size"][True])], free=[round(float(F["mean"][False]), 3), int(F["size"][False])], times=round(float(F["mean"][False] / F["mean"][True]), 2)), G=float(q.loc["median_wait", "per100"]), H=float(q.loc["median_wait", "during"]), quarters=len(R)), R.round(2), Y


if __name__ == "__main__":
    a = ("sr10.csv", "comp10.csv", "2010-01-01", "2020-01-01") if sys.argv[1] == "fresh" else ("sr.csv", "comp2.csv", "2020-01-01", "2026-12-28")
    r, R, Y = run(*load(*a), *a[2:]); json.dump(r, open(OUT + f"calls_{sys.argv[1]}.json", "w"), indent=1); R.to_csv(OUT + f"calls_{sys.argv[1]}_quarters.csv"); Y.to_csv(OUT + f"calls_{sys.argv[1]}_years.csv"); print(json.dumps(r)); print(Y.to_string()); print(R.tail(9).to_string())
