"""F475: Connecticut's underground motor fuel tanks against the age limits in force since May 7, 2025
(RCSA 22a-449(d)-111(b)). python -m augur.fueltanks get | count.  Totals only: names of places stay private."""
import collections, csv, datetime as dt, json, os, sys, urllib.request
D = "AUGUR_DATA/ust/"; DAY = dt.date(2026, 12, 29); END = dt.date(2029, 12, 31)

def get():
    u = "https://data.ct.gov/resource/utni-rddb.csv?$limit=500000&$where=tankstatuscd='Currently%20In%20Use'"
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=300).read(); open(D + "tanks_now.csv", "wb").write(r); print(len(r))

def add(d, y):
    try: return d.replace(year=d.year + y)
    except ValueError: return d.replace(year=d.year + y, month=3, day=1)

def limit(kind, wall, easy):
    """Years allowed. easy: a fiberglass or clad tank whose monitoring isn't clear gets the 40 years it may have under conditions."""
    if kind == "steel": return 30
    if kind == "clad": return 45 if "brine" in wall else 40 if "dry" in wall or easy else 30
    return 15

def tanks():
    t = {}
    for r in csv.DictReader(open(D + "tanks_now.csv", encoding="utf-8")):
        s = r["substancecd"]
        if not (any(w in s for w in ("Gasoline", "Diesel", "Kerosene")) or s.startswith("E-")): continue
        t.setdefault((r["agencyfacilityid"], r["agencytankid"]), r)
    return t

def count():
    t = tanks(); mat = collections.Counter(r["tankconstructioncd"] for r in t.values()); print(len(t), "tanks", len({k[0] for k in t}), "places"); print(mat)
    out = collections.defaultdict(list); bad = 0
    for k, r in t.items():
        m = r["tankconstructioncd"]; wall = r["tankmodsdesc"].lower(); d = dt.date.fromisoformat(r["installationdt"][:10]) if r["installationdt"] else None
        kind = "steel" if "Cathodic" in m or "STI" in m else "bare" if "Bare" in m or "Asph" in m else "clad" if any(w in m for w in ("Fiberglass", "Composite", "Clad", "Jacket")) else "other"
        if not d or d.year <= 1950: bad += 1; continue
        for e in (True, False):
            z = add(d, limit(kind, wall, e)); w = "past" if z <= DAY else "by 2029" if z <= END else ""
            if w: out[("easy " if e else "strict ") + kind + " " + w].append((k, z))
    print("no usable date", bad)
    for k, v in sorted(out.items()): print(k, len(v), "places", len({x[0][0] for x in v}), dict(collections.Counter(x[1].year for x in v if w and x[1] > DAY)))
    for e in ("easy", "strict"): n = sum(len(v) for k, v in out.items() if k.startswith(e)); print(e, n, round(n / len(t) * 100, 1), "%")
    return t, out

if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
