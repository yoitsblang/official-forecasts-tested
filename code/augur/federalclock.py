"""Are federal checks done as often as the rule asks?

python -m augur.federalclock water      full on-site checks of drinking water systems (EPA, ECHO download, sdwa.zip)
python -m augur.federalclock crossings  records of public railroad crossings (data.transportation.gov)
No water system, town or railroad is named in the output.
"""
import io
import json
import sys
import zipfile
from pathlib import Path
from .paths import DATA

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
ZIP = DATA / "sdwa26/sdwa.zip"
API = "https://data.transportation.gov/resource/"


def years(end, x):
    return (end - x).dt.days / 365.25


def water():
    end, z = pd.Timestamp("2026-06-30"), zipfile.ZipFile(ZIP)
    s = pd.read_csv(z.open("SDWA_PUB_WATER_SYSTEMS.csv"), dtype=str, encoding="latin1", usecols=[
        "PWSID", "PRIMACY_AGENCY_CODE", "PWS_ACTIVITY_CODE", "PWS_TYPE_CODE", "POPULATION_SERVED_COUNT", "FIRST_REPORTED_DATE", "SUBMISSION_STATUS_CODE"])
    last, other = {}, {}
    for v in pd.read_csv(z.open("SDWA_SITE_VISITS.csv"), dtype=str, encoding="latin1",
                         usecols=["PWSID", "VISIT_DATE", "VISIT_REASON_CODE"], chunksize=400_000):
        v["d"] = pd.to_datetime(v.VISIT_DATE, errors="coerce", format="%m/%d/%Y")
        v = v[v.d <= end]
        for store, x in ((last, v[v.VISIT_REASON_CODE.isin(["SNSV", "L1SS", "L2SS"])]), (other, v)):
            for k, d in x.groupby("PWSID").d.max().items():
                store[k] = max(d, store.get(k, d))
    first = pd.to_datetime(s.FIRST_REPORTED_DATE, errors="coerce", format="%m/%d/%Y")
    s = s[(s.PWS_ACTIVITY_CODE == "A") & (years(end, first) > 6)].copy()
    stale = s.SUBMISSION_STATUS_CODE == "U"  # the state no longer reports these systems: probably dead entries
    left_out, s = int(stale.sum()), s[~stale].copy()
    age = years(end, pd.to_datetime(s.PWSID.map(last)))
    s["late5"], s["late10"], s["never"] = ~(age <= 5.25), ~(age <= 10.25), age.isna()
    s["people"] = pd.to_numeric(s.POPULATION_SERVED_COUNT, errors="coerce").fillna(0)
    late = s[s.late5]
    seen = years(end, pd.to_datetime(late.PWSID.map(other))) <= 5.25
    g = s.groupby("PRIMACY_AGENCY_CODE").late5.agg(["sum", "size", "mean"])
    g = g[g["size"] >= 100]
    kinds = {k: [len(x), int(x.late5.sum()), round(x.late5.mean(), 4), int(x.late10.sum()), int(x.never.sum()),
                 int(x[x.late5].people.sum())] for k, x in [("all", s), *s.groupby("PWS_TYPE_CODE")]}
    return {"systems, no full check in 5.25 years, share, in 10.25 years, never, people": kinds,
            "entries left out, state no longer reports them": left_out,
            "late but another kind of visit": int(seen.sum()),
            "agencies with 100+ systems": len(g), "of these under 2 percent": int((g["mean"] < 0.02).sum()),
            "agencies, share": {k: [int(r["sum"]), int(r["size"]), round(r["mean"], 3)] for k, r in
                                g.sort_values("sum", ascending=False).iterrows()}}


def get(name, **q):
    r = requests.get(API + name + ".csv", params=q, headers={"User-Agent": "ResearchClient/1.0"}, timeout=320)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text), dtype=str)


def crossings():
    end = pd.Timestamp("2026-12-31")
    c = get("m2f8-22s6", **{"$limit": 600000, "$select": "crossingid,revisiondate,statename,reporting_railroad_class,"
                            "reportingagencytype,totaldaylightthrutrains,totalnighttimethrutrains,totalswitchingtrains,"
                            "annualaveragedailytrafficyear", "$where": "crossingclosed='No' AND crossingtype='Public' AND "
                            "crossingposition='At Grade' AND crossingpurpose='Highway'"}).drop_duplicates("crossingid")
    h = get("vhwz-raag", **{"$select": "crossingid,max(revisiondate) as rail", "$group": "crossingid",
                            "$where": "reportingagencytype='Railroad'", "$limit": 900000})
    c = c.merge(h, on="crossingid", how="left")
    # the history file holds only replaced records: the current one counts too, if a railroad sent it
    own = c.revisiondate.where(c.reportingagencytype.str.contains("Railroad", na=False))
    c["rail"] = pd.concat([pd.to_datetime(c.rail, errors="coerce"), pd.to_datetime(own, errors="coerce")], axis=1).max(axis=1)
    c["revisiondate"] = pd.to_datetime(c.revisiondate, errors="coerce")
    for k in ("revisiondate", "rail"):
        c[k] = years(end, c[k])
    c["none"] = ~(c.revisiondate <= 3.25)
    c["late"] = ~(c.rail <= 3.25)
    trains = c[["totaldaylightthrutrains", "totalnighttimethrutrains", "totalswitchingtrains"]].apply(pd.to_numeric, errors="coerce").sum(axis=1) > 0
    t = c[trains]
    y = pd.to_numeric(c.annualaveragedailytrafficyear, errors="coerce")
    y = y[y.between(1960, 2026)]
    s = c.groupby("statename").late.agg(["sum", "size", "mean"]).round(3)
    return {"crossings": len(c),
            "no railroad renewed it in 3.25, 5, 10 years": [[int((~(c.rail <= k)).sum()), round((~(c.rail <= k)).mean(), 4)] for k in (3.25, 5, 10)],
            "nobody renewed it in 3.25, 5, 10 years": [[int((~(c.revisiondate <= k)).sum()), round((~(c.revisiondate <= k)).mean(), 4)] for k in (3.25, 5, 10)],
            "with trains: crossings, no railroad, share, nobody, share": [len(t), int(t.late.sum()), round(t.late.mean(), 3), int(t.none.sum()), round(t.none.mean(), 3)],
            "by size of railroad, no railroad and nobody": {k: [int(x.late.sum()), len(x), round(x.late.mean(), 3), round(x.none.mean(), 3)] for k, x in c.groupby("reporting_railroad_class")},
            "by state": {k: [int(r["sum"]), int(r["size"]), r["mean"]] for k, r in s.sort_values("mean").iterrows()},
            "car count: share with a year, middle year, 2016 or older, 2006 or older, 1996 or older":
                [round(len(y) / len(c), 3), int(y.median()), *(round((y <= k).mean(), 3) for k in (2016, 2006, 1996))]}


if __name__ == "__main__":
    for what in sys.argv[1:] or ["water", "crossings"]:
        out = {"water": water, "crossings": crossings}[what]()
        f = ROOT / {"water": "research/watersurvey/count.json", "crossings": "research/crossbooks/count.json"}[what]
        f.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(what, json.dumps(out)[:3500])
