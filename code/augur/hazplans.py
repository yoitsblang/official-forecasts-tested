"""F493: FEMA hazard mitigation plans that have run out. Rules: research/hazplans/PLAN.md. python -m augur.hazplans get|count"""
import collections, csv, json, sys, urllib.request
O = "AUGUR_DATA/hazplans/"; T = "2026-12-29"
GOV = {"City", "Town", "Township", "Village", "County/Parish/Municipio", "Organized Borough", "Borough"}
def get(): open(O + "plans.csv", "wb").write(urllib.request.urlopen(urllib.request.Request("https://www.fema.gov/api/open/v1/HazardMitigationPlanStatuses.csv", headers={"User-Agent": "ResearchClient/1.0"}), timeout=300).read())
def rows(): return list(csv.DictReader(open(O + "plans.csv", encoding="utf8")))

def places(R=None):
    """one entry per community: valid / not adopted / expired, whether a new plan is under way, last expiry date"""
    g = collections.defaultdict(list)
    for x in R or rows():
        if x["jurisdictionType"] in ("State/District/Territory", "Tribal", "Alaska Native Village") or x["planType"].split()[0] in ("Standard", "Enhanced"): continue
        g[x["mppGeoid"]].append(x)
    out = {}
    for k, v in g.items():
        live = [x for x in v if x["planExpirationDate"][:10] > T and x["planStatus"] in ("Approved", "Amending")]; old = [x for x in v if x["planExpirationDate"] and x["planExpirationDate"][:10] <= T]; new = [x for x in v if not x["planExpirationDate"]]
        st = "valid" if any(x["jurisdictionStatus"] in ("Approved", "Amending") for x in live) else "not adopted" if live else "expired" if old else "never"
        d = max((x["planExpirationDate"][:10] for x in (live or old)), default=""); b = max(v, key=lambda x: x["planExpirationDate"]); o = {x["planStatus"] for x in new}
        nxt = next((s for s in ("Approvable Pending Adoption", "In Review", "Awaiting Revisions", "Plan in Progress") if s in o), "")
        out[k] = dict(s=v[0]["stateAbbreviation"], name=b["placeName"] or b["countyName"], county=b["countyName"], gov=b["jurisdictionType"] in GOV, typ=b["jurisdictionType"], st=st, exp=d, nxt=nxt, plan=b["planTitle"], pop=int(float(b["population"] or 0)))
    return out

def count():
    P = places(); C = collections.Counter; res = {}
    for lab, f in (("towns, cities, counties", lambda p: p["gov"]), ("everything local", lambda p: True)):
        v = [p for p in P.values() if f(p)]; c = C(p["st"] for p in v); had = len(v) - c["never"]; ex = [p for p in v if p["st"] == "expired"]
        print(lab, len(v), dict(c), "expired of those that ever had one %.1f%%" % (100 * c["expired"] / had), "| next plan of the expired", C(p["nxt"] for p in ex).most_common(), "| expired by year", sorted(C(p["exp"][:4] for p in ex).items())); print("   run out in 2027:", sum(p["st"] in ("valid", "not adopted") and p["exp"][:4] == "2027" for p in v), "by June 30:", sum(p["st"] in ("valid", "not adopted") and p["exp"][:7] <= "2027-06" for p in v), "| expired in the last 12 months", sum(p["exp"] > "2025-12-29" for p in ex))
        t = collections.defaultdict(C)
        for p in v: t[p["s"]][p["st"]] += 1
        k = sorted(((round(100 * q["expired"] / (sum(q.values()) - q["never"]), 1), s, q["expired"], sum(q.values()) - q["never"]) for s, q in t.items() if sum(q.values()) - q["never"] >= 30), reverse=True); print("   worst", k[:14]); print("   best", k[-8:]); print("   CT", [x for x in k if x[1] == "CT"], "rank", [x[1] for x in k].index("CT") + 1, "of", len(k)); res[lab] = k
    ct = [p for p in P.values() if p["s"] == "CT"]
    for (a, b, c, d, e), n in sorted(C((p["st"], p["exp"], p["nxt"], p["plan"][:70], "gov" if p["gov"] else p["typ"]) for p in ct).items()): print("  CT", n, a, b, c, "|", d, "|", e)
    for w in ("Western Connecticut", "Northeastern"): print(w, sorted(p["name"] for p in ct if w in p["plan"] and p["st"] == "expired"))
    json.dump(res, open("research/hazplans/audit.json", "w"), indent=0)
def waiting():
    """open project applications of Connecticut communities whose plan has expired; one line per project"""
    import re
    d = json.load(open(O + "ctapps.json", encoding="utf8"))["HmaSubapplications"]; E = {p["name"].rsplit(" ", 1)[0].lower(): p for p in places().values() if p["s"] == "CT" and p["gov"]}
    names = sorted(E, key=len, reverse=True); seen = {}; out = collections.defaultdict(list)
    for x in d:
        if x["status"] not in ("Submitted to FEMA", "Pending") or x["subapplicationType"] == "Plan": continue
        n = (x["subapplicantName"] or "").lower(); t = next((k for k in names if re.search(r"\b" + re.escape(k) + r"\b", n)), None); st = E[t]["st"] if t else "?"
        a = re.search(r"\d+ [A-Z][a-z]+", x["subapplicationTitle"] or ""); k = (t, a[0]) if a and "Elevation" in x["subapplicationTitle"] else x["subapplicationIdentifier"]
        if k in seen: continue
        seen[k] = 1; out[st, t or n].append((x["program"][:34], x["fiscalYear"], x["status"], x["subapplicationType"], round(float(x["federalShareAmount"] or 0))))
    for (st, t), v in sorted(out.items()): print(st, t, len(v), sum(q[-1] for q in v), v)
    for st in sorted({k[0] for k in out}): print(st, "projects", sum(len(v) for k, v in out.items() if k[0] == st), "federal share", sum(q[-1] for k, v in out.items() if k[0] == st for q in v), "places", sum(k[0] == st for k in out))

if __name__ == "__main__": globals()[sys.argv[1]]()
