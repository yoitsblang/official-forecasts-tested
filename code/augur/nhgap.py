"""F489: time since each nursing home's last standard survey. Rules: research/nhgap/PLAN.md. python -m augur.nhgap count"""
import collections, csv, datetime as dt, glob, json, re, statistics as st
O = "AUGUR_DATA/nursing/old/"; ST = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())

def day(s):
    s = (s or "").strip()
    for f in ("%Y-%m-%d", "%m/%d/%Y"):
        try: return dt.datetime.strptime(s, f).date()
        except ValueError: pass

def load(path):
    out = []
    with open(path, encoding="latin-1", newline="") as h:
        r = csv.DictReader(h); c = r.fieldnames; pick = lambda *w: next((x for x in c if all(y.lower() in x.lower() for y in w)), None)
        d1 = pick("Cycle 1", "Survey", "Date"); d2 = pick("Cycle 2", "Survey", "Date"); fp = next((x for x in c if x in ("State", "Provider State")), None); cc = next(x for x in c if "CCN" in x or "Federal Provider Number" in x or "CMS Certification" in x); ap = pick("First Approved"); pr = pick("Processing"); fo = pick("Cycle 1", "Footnote")
        for x in r: out.append(dict(id=x[cc], s=x[fp], d=day(x[d1]), d2=day(x[d2]) if d2 else None, a=day(x[ap]), p=day(x[pr]), f=x[fo] if fo else ""))
    return out

def share(R, asof, lim=484):
    """rows with a date; newly certified homes left out"""
    t = collections.defaultdict(list)
    for x in R:
        if x["s"] not in ST or not x["d"] or (x["a"] and (asof - x["a"]).days < 487): continue
        d = x["d"] if x["d"] <= asof else x["d2"]
        if d: t[x["s"]].append((asof - d).days)
    return t

def count():
    F = {re.search(r"_(\w{3}20\d\d)", f)[1]: f for f in glob.glob(O + "NH_ProviderInfo_*.csv")}
    R = load(F["Nov2026"]); P = R[0]["p"]; print("homes", len(R), "processed", P, "no date", sum(not x["d"] for x in R), "footnotes", collections.Counter(x["f"] for x in R).most_common(6), "latest survey", max(x["d"] for x in R if x["d"]))
    out = {}
    for name, asof in (("at processing", P), ("July 31", dt.date(2026, 7, 31))):
        t = share(R, asof); a = [g for v in t.values() for g in v]; pc = lambda v, l: round(100 * sum(g > l for g in v) / len(v), 1)
        print("\n" + name, asof, "homes", len(a), {l: (sum(g > l for g in a), pc(a, l)) for l in (456, 484, 730, 1096)}, "median days", st.median(a))
        k = sorted(((pc(v, 484), s, len(v), round(st.mean(v) / 30.44, 1), sum(g > 1096 for g in v)) for s, v in t.items() if len(v) >= 20), reverse=True); print("worst", k[:12]); print("best", k[-8:]); print("CT", [x for x in k if x[1] == "CT"], "rank", [x[1] for x in k].index("CT") + 1, "of", len(k), {l: pc(t["CT"], l) for l in (456, 484, 730, 1096)}); out[name] = k
    print("\nCT and nation over time")
    for m, f in sorted(F.items(), key=lambda z: dt.datetime.strptime(z[0], "%b%Y")):
        r = load(f); p = r[0]["p"]; t = share(r, p); a = [g for v in t.values() for g in v]; c = t["CT"]; print(m, p, "CT", len(c), round(100 * sum(g > 484 for g in c) / len(c), 1), "nation", round(100 * sum(g > 484 for g in a) / len(a), 1))
    json.dump(out, open("research/nhgap/audit.json", "w"), indent=0)

if __name__ == "__main__": count()

def history():
    """All standard survey dates of each home, from every file at hand; a home counts from its first to its last file."""
    H = collections.defaultdict(set); life = {}; S = {}; A = {}
    for f in glob.glob(O + "NH_ProviderInfo_*.csv"):
        for x in load(f):
            H[x["id"]] |= {d for d in (x["d"], x["d2"]) if d}; S[x["id"]] = x["s"]; A[x["id"]] = x["a"]; a, b = life.get(x["id"], (x["p"], x["p"])); life[x["id"]] = (min(a, x["p"]), max(b, x["p"]))
    for f in glob.glob(O + "NH_SurveySummary_*.csv"):
        with open(f, encoding="latin-1", newline="") as h:
            r = csv.DictReader(h); cc = next(x for x in r.fieldnames if "CCN" in x or "Federal Provider Number" in x)
            for x in r:
                if x[cc] in S and (d := day(x["Health Survey Date"])): H[x[cc]].add(d)
    return H, life, S, A

def trend(states=("CT", "AL", "VA", "NY", "US")):
    H, life, S, A = history(); out = {}
    for asof in [dt.date(y, m, 31 if m == 7 else 1) for y, m in ((2019, 7), (2021, 7), (2022, 7), (2023, 7), (2024, 7), (2025, 7), (2026, 7))]:
        t = collections.defaultdict(list)
        for i, ds in H.items():
            a, b = life[i]
            if S[i] not in ST or b < asof or (asof > dt.date(2021, 3, 1) and a > asof) or (A[i] and (asof - A[i]).days < 487): continue
            d = [x for x in ds if x <= asof]
            if d: t[S[i]].append((asof - max(d)).days); t["US"].append((asof - max(d)).days)
        out[str(asof)] = {s: (len(v), round(100 * sum(g > 484 for g in v) / len(v), 1), sum(g > 1096 for g in v)) for s, v in t.items()}
        print(asof, {s: out[str(asof)].get(s) for s in states})
    pace = {}
    for s in ("AL", "VA", "NY", "CT"):
        pace[s] = {}
        for y in range(2022, 2027): pace[s][y] = sum(1 for i, ds in H.items() if S[i] == s for d in ds if dt.date(y - 1, 8, 1) <= d <= dt.date(y, 7, 31))
    print("standard surveys in the 12 months to July 31:", pace); json.dump({"trend": out, "pace": pace}, open("research/nhgap/trend.json", "w"), indent=0)
