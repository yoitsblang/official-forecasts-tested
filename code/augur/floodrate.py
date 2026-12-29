"""F494. Which Connecticut towns have no class in the flood insurance Community Rating System, and what would one save?
python -m augur.floodrate get | count"""
import csv, collections, json, os, sys, time, urllib.parse, urllib.request
O = "AUGUR_DATA/floodrate/"; DAY = "2026-09-30"
F = ("policyEffectiveDate policyTerminationDate cancellationDateOfFloodPolicy policyCount totalInsurancePremiumOfThePolicy iccPremium reserveFundAssessment hfiaaSurcharge "
     "federalPolicyFee policyCost fullRiskPremium crsClassCode nfipCommunityNumberCurrent nfipRatedCommunityNumber nfipCommunityName ratedFloodZone primaryResidenceIndicator rateMethod occupancyType").split()

def ask(what, **q):
    r = urllib.request.Request("https://www.fema.gov/api/open/" + what + "?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()}), headers={"User-Agent": "ResearchClient/1.0"})
    for i in range(4):
        try: return json.load(urllib.request.urlopen(r, timeout=180))
        except Exception as e: print("again", e, flush=True); time.sleep(10 * (i + 1))
    raise SystemExit("no answer")

def get(st="CT"):
    a, skip = [], 0
    while True:
        x = ask("v3/NfipPolicies", select=",".join(F), top=5000, skip=skip, filter="propertyState eq '%s' and policyEffectiveDate ge '2025-09-30T00:00:00.000Z' and policyEffectiveDate le '2026-09-30T00:00:00.000Z'" % st)["NfipPolicies"]
        a += x; skip += 5000; print(st, len(a), flush=True)
        if len(x) < 5000: break
    json.dump(a, open(O + st + ".json", "w"))

def comm():
    c = {}
    for x in csv.DictReader(open(O + "comm.csv", encoding="utf-8-sig")): c[x["communityIdNumber"].lstrip("0")] = x
    return c

def live(st="CT"):
    for p in json.load(open(O + st + ".json")):
        if p["policyEffectiveDate"][:10] <= DAY < p["policyTerminationDate"][:10] and not (p["cancellationDateOfFloodPolicy"] and p["cancellationDateOfFloodPolicy"][:10] <= DAY): yield p

def count():
    C = comm(); t = collections.defaultdict(collections.Counter); cl = collections.Counter()
    for p in live():
        k = (p["nfipCommunityNumberCurrent"] or "").lstrip("0"); x = t[k]
        x["pol"] += 1; x["units"] += p["policyCount"] or 1
        for a, b in (("prem", "totalInsurancePremiumOfThePolicy"), ("icc", "iccPremium"), ("res", "reserveFundAssessment"), ("cost", "policyCost"), ("full", "fullRiskPremium")): x[a] += p[b] or 0
        cl[(C.get(k) or {}).get("classRating") or None, p["crsClassCode"]] += 1
    print("list class against policy class", cl.most_common(20))
    R = []
    for k, x in t.items():
        c = C.get(k) or {}; R.append(dict(id=k, name=c.get("communityName"), cls=c.get("classRating") or None, sfha=c.get("sfhaDiscount"), since=(c.get("classRatingEffectiveDate") or "")[:10], **x))
    json.dump(R, open(O + "ct_towns.json", "w"), indent=0)
    for on in (True, False):
        r = [x for x in R if bool(x["cls"]) == on]; print("class" if on else "no class", len(r), {q: round(sum(x[q] for x in r)) for q in ("pol", "units", "prem", "icc", "res", "cost", "full")})
    print("CT communities with a class on the list:", [(c["communityName"], c["classRating"], c["sfhaDiscount"], c["classRatingEffectiveDate"][:10], c["originalEntryDate"][:10]) for c in C.values() if c["state"] == "CT" and c["classRating"]])
    for x in sorted((x for x in R if not x["cls"]), key=lambda x: -x["prem"])[:25]: print(x["name"], x["pol"], round(x["prem"]), round(x["prem"] * .1))

def states():
    """share of policies in a community with a class of 1 to 9, by state (counts asked from the server)"""
    w = "policyEffectiveDate ge '2025-10-01T00:00:00.000Z' and policyEffectiveDate le '2026-09-30T00:00:00.000Z'"; R = {}
    for st in [""] + "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR".split():
        f = (w + " and propertyState eq '%s'" % st) if st else w; n = []
        for g in ("", " and crsClassCode ge 1 and crsClassCode le 9"): n.append(ask("v3/NfipPolicies", select="id", top=1, count="true", filter=f + g)["metadata"]["count"])
        R[st or "US"] = n; print(st or "US", n, "%.1f%%" % (100 * n[1] / max(n[0], 1)), flush=True)
    json.dump(R, open(O + "states.json", "w"))

if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
