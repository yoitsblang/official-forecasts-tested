"""Drug shortages: do the makers' dates on the FDA list hold? Plan: research/drugshort/PLAN.md.   get = fetch the archived copies (slowly, one at a time)"""
import calendar, csv, io, re, subprocess, sys, time
from datetime import date, datetime, timedelta
from pathlib import Path
from .paths import DATA
D = DATA / "drugshort"; U = "https://www.accessdata.fda.gov/scripts/drugshortages/Drugshortages.cfm"


def curl(u, out, m=90): return subprocess.run(["curl", "-s", "-f", "-L", "--compressed", "-m", str(m), "-o", str(out), u]).returncode == 0
def good(p): return p.exists() and p.stat().st_size > 100_000 and b"Generic Name" in p.read_bytes()[:200]


def copies():
    """first copy of every different content, oldest first"""
    seen = {}
    for x in (D / "cdx.txt").read_text().split("\n"):
        w = x.split()
        if len(w) == 5 and w[1] == "200" and w[2] == "text/csv": seen.setdefault(w[3], w[0])
    return sorted(seen.values())


def get():
    D.mkdir(parents=True, exist_ok=True); bad = 0
    if not (D / "cdx.txt").exists(): curl(f"https://web.archive.org/cdx/search/cdx?url={U[12:]}&fl=timestamp,statuscode,mimetype,digest,length&limit=3000", D / "cdx.txt")
    C = copies(); print(len(C), "copies listed", flush=True)
    for t in C:
        p = D / f"{t}.csv"
        if good(p): continue
        for k in range(3):
            if curl(f"https://web.archive.org/web/{t}id_/{U}", p) and good(p): bad = 0; break
            time.sleep(10 * (k + 1))
        else:
            bad += 1; p.unlink(missing_ok=True); print("missed", t, flush=True)
            if bad >= 4: print("four in a row failed, stopping"); break
        time.sleep(2)
    print("here:", sum(good(D / f"{t}.csv") for t in C), "of", len(C))


MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}; M_ = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
eom = lambda y, m: date(y, m, calendar.monthrange(y, m)[1])
WHEN = [(rf"{M_}\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(20\d\d)", lambda g: date(int(g[2]), MON[g[0][:3]], int(g[1]))),
        (r"(?<!\d)(\d{1,2})/(\d{1,2})/(20\d\d|\d\d)(?!\d)", lambda g: date(int(g[2]) % 100 + 2000, int(g[0]), int(g[1]))),
        (rf"{M_}[\s,-]+(?:of\s+)?(20\d\d)", lambda g: eom(int(g[1]), MON[g[0][:3]])),
        (r"(?<![\d/])(\d{1,2})/(20\d\d)", lambda g: eom(int(g[1]), int(g[0]))),
        (r"\bq([1-4])[\s,-]*(?:of\s+)?(20\d\d)", lambda g: eom(int(g[1]), 3 * int(g[0]))), (r"\b([1-4])q[\s,-]*(?:of\s+)?(20\d\d)", lambda g: eom(int(g[1]), 3 * int(g[0]))),
        (r"\b(first|second|third|fourth|1st|2nd|3rd|4th)\s+(?:calendar\s+)?quarter[\s,]*(?:of\s+)?(20\d\d)", lambda g: eom(int(g[1]), 3 * ({"fi": 1, "se": 2, "th": 3, "fo": 4}.get(g[0][:2]) or int(g[0][0])))),
        (r"(20\d\d)[\s-]*q([1-4])\b", lambda g: eom(int(g[0]), 3 * int(g[1])))]
NOT = re.compile(r"discontinu|exhaust|deplet|expir|\bdating|as of|arrived|recall|announc|acquir|effective|divest|transfer|cease|last (?:lot|batch|sale)|import|letter|was |were |has been|approved|initiated|posted|updated|since", re.I)
REC = re.compile(r"recover|duration|until|full|shortage|resol|normal", re.I); DEL = re.compile(r"deliver|release|re-?suppl|availab|expect|anticipat|estimat|target|back\s?order|suppl|ship|lots|stock|eta|return|launch", re.I)


def dates(x):
    """every day, month or quarter named in x, as the last day of that period"""
    x = re.sub(r"\b(jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)\.", r"\1", x.lower()); out = []
    for pat, f in WHEN:
        def take(m):
            try: out.append(f(m.groups()) + timedelta(6 * ("week of" in x[max(0, m.start() - 9):m.start()])))
            except ValueError: pass
            return " "
        x = re.sub(pat, take, x)
    return out


def promise(r):
    """(kind, due day) or None: what the line says about when it is back"""
    x = re.sub(r"\b(Inc|Ltd|Corp|Co|No|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|approx|est)\.", r"\1", f"{r['avail']}. {r['rel']}", flags=re.I); got = {"recovery": [], "delivery": []}
    for c in re.split(r"[.;\n]+", x):
        if not (d := dates(c)) or NOT.search(c): continue
        if REC.search(c): got["recovery"].append(max(d))
        elif DEL.search(c): got["delivery"].append(max(d))
    return next(((k, max(v) if k == "recovery" else min(v)) for k, v in got.items() if v), None)


def state(r):
    """back, limited, out, never (being discontinued) or ? for a line of the list"""
    if r["status"].startswith("resolved"): return "back"
    if "discontinued" in r["status"]: return "never"
    a = r["avail"].lower() or r["rel"].lower()
    if re.search(r"discontinu|not marketing", a): return "never"
    if re.search(r"limited|allocat|intermittent|short.?dated|partial", a): return "limited"
    if re.search(r"un-?a?v?ail|not (?:currently )?avail|stocked out|no current|tbd|to be determined|undetermined|back\s?-?order|out of stock|no (?:inventory|product|supply|stock)|on hold|temporarily|sold out|next (?:release|deliver)|resuppl|estimated|expected|anticipated|target|pending|suspend|shortage until", a): return "out"
    if re.search(r"availab|in stock|on market|in supply", a): return "back"
    return "?"


def read(t):
    """the lines of one copy"""
    R = list(csv.reader(io.StringIO((D / f"{t}.csv").read_bytes().decode("utf8", errors="replace").lstrip()))); H = [h.strip() for h in R[0]]; ix = {h: i for i, h in enumerate(H)}
    N = dict(drug="Generic Name", co="Company Name", pres="Presentation", upd="Date of Update", avail="Availability Information", rel="Related Information", why="Reason for Shortage", cat="Therapeutic Category", status="Status", first="Initial Posting Date"); out = []
    for r in R[1:]:
        if len(r) < len(H) - 3: continue
        x = {k: re.sub(r"\s+", " ", r[ix[h]]).strip() for k, h in N.items()}
        if x["status"].lower() not in ("current", "resolved", "to be discontinued", "discontinued"): continue          # a comma inside a name moved the fields
        x["status"] = x["status"].lower(); n = re.search(r"\b(\d{4,5})-(\d{3,4})(?:-(\d{1,2}))?", x["pres"]); x["key"] = f"{int(n[1]):05d}-{n[2]:0>4}-{n[3] or ''}" if n else f"{x['co']}|{x['drug']}|{x['pres']}"[:200].lower()
        for k in ("upd", "first"):
            try: x[k] = datetime.strptime(x[k], "%m/%d/%Y").date()
            except ValueError: x[k] = None
        out.append(x)
    return out


drug = lambda x: re.sub(r"\(.*?\)|injection|tablets?|capsules?|usp|,.*", " ", x.lower()).split()[:2]
day = lambda t: date(int(t[:4]), int(t[4:6]), int(t[6:8]))
SPLIT = date(2022, 1, 1); LAST = date(2026, 11, 30)


def first(a, b):
    """every first promise seen from a to b, with what the list said once it was due"""
    T = [t for t in copies() if good(D / f"{t}.csv")]; days = [day(t) for t in T]; C = []
    for t in T:
        k = {}
        for x in read(t):                                             # a package listed twice: the line that is still current counts
            if x["key"] not in k or (k[x["key"]]["status"] != "current" and x["status"] == "current"): x["st"], x["p"] = state(x), promise(x); k[x["key"]] = x
        C.append(k)
    out = []; had = {}
    for i, (d, k) in enumerate(zip(days, C)):
        if d > b: break
        for key, x in k.items():
            on = x["status"] == "current" and x["st"] in ("out", "limited") and x["p"] and x["p"][1] >= d
            if on and not had.get(key) and d >= a:
                kind, due = x["p"]; j = next((j for j in range(i + 1, len(T)) if due <= days[j] <= due + timedelta(45)), None); q = dict(key=key, co=x["co"], drug=x["drug"], seen=d, kind=kind, due=due, st=x["st"], pres=x["pres"], cat=x["cat"], why=x["why"], listed=x["first"], text=(x["avail"] + " // " + x["rel"])[:200], copy=i)
                name = drug(x["drug"]); q["others"] = sum(y["st"] == "back" and drug(y["drug"]) == name and y["co"] != x["co"] for y in k.values()); q["open"] = sum(y["co"] == x["co"] and y["status"] == "current" and y["st"] in ("out", "limited") for y in k.values())
                z = C[i - 1].get(key) if i else None; q["new"] = bool(i and (d - days[i - 1]).days <= 60 and (z is None or z["st"] == "back" or z["p"] is None))          # we saw the list without this promise at most 60 days before
                if j is not None:
                    y = C[j].get(key); q.update(then=y["st"] if y else "gone", at=days[j], fresh=bool(y and y["upd"] and y["upd"] >= due), text2=(y["avail"] + " // " + y["rel"])[:200] if y else "", again=y["p"][1] if y and y["p"] and y["p"][1] > due else None)
                    h = next((h for h in range(j, len(T)) if days[h] >= due + timedelta(180)), None); q["half"] = (C[h].get(key) or {"st": "gone"})["st"] if h is not None and days[h] <= due + timedelta(270) else None
                q["back"] = next((days[h] for h in range(i + 1, len(T)) if C[h].get(key, {}).get("st") == "back"), None); q["last"] = next((C[h][key]["st"] for h in range(i + 1, len(T)) if due + timedelta(35) <= days[h] <= due + timedelta(55) and key in C[h]), None)
                out.append(q)
            had[key] = bool(x["status"] == "current" and x["st"] in ("out", "limited") and (x["p"] or had.get(key)))
        for key in [z for z in had if z not in k]: del had[key]
    return out


def votes(X):
    """packages of one company, drug and copy share one vote"""
    n = {}
    for q in X: n[g] = n.get(g := (q["co"], q["drug"], q["seen"]), 0) + 1
    for q in X: q["w"] = 1 / n[q["co"], q["drug"], q["seen"]]
    return X


def share(X, ok, draws=1000, seed=3):
    import random
    W = {}
    for q in X: v = W.setdefault(q["co"], [0, 0]); v[0] += q["w"] * ok(q); v[1] += q["w"]
    if not W: return "no rows"
    V = list(W.values()); g = random.Random(seed); f = lambda v: sum(x[0] for x in v) / sum(x[1] for x in v); B = sorted(f(g.choices(V, k=len(V))) for _ in range(draws))
    return f"{100 * f(V):5.1f}%  ({100 * B[int(.025 * draws)]:.0f} to {100 * B[int(.975 * draws)]:.0f})  {sum(x[1] for x in V):6.0f} votes, {len(X)} packages, {len(V)} companies"


def look(X):
    from collections import Counter
    Y = votes([q for q in X if q.get("then")]); print(len(X), "first promises,", len(Y), "with a copy 0 to 45 days after the due day"); big = Counter()
    for q in Y: big[q["co"]] += q["w"]
    top = big.most_common(1)[0][0]; print("biggest:", [(c, round(n)) for c, n in big.most_common(6)])
    for n in ("back", "limited", "out", "never", "gone", "?"): print(f"  {n:8}", share(Y, lambda q: q["then"] == n))
    ok = lambda q: q["then"] == "back"; print("on time, updated since the due day", share([q for q in Y if q["fresh"]], ok)); print("back or limited                   ", share(Y, lambda q: q["then"] in ("back", "limited"))); print("back, limited or gone             ", share(Y, lambda q: q["then"] in ("back", "limited", "gone"))); print("without", top[:26].ljust(26), share([q for q in Y if q["co"] != top], ok))
    for k in ("recovery", "delivery"): print(f"{k:34}", share([q for q in Y if q["kind"] == k], ok))
    for s_ in ("out", "limited"): print(f"was {s_:30}", share([q for q in Y if q["st"] == s_], ok))
    for a, b in ((0, 31), (31, 92), (92, 183), (183, 2000)): print(f"due in {a}-{b} days".ljust(34), share([q for q in Y if a <= (q["due"] - q["seen"]).days < b], ok))
    for y in range(2019, 2027): print(f"due in {y}".ljust(34), share([q for q in Y if q["due"].year == y], ok))
    H = [q for q in Y if q["half"]]; print("half a year after the due day, back", share(H, lambda q: q["half"] == "back")); print("   still out or limited           ", share(H, lambda q: q["half"] in ("out", "limited"))); print("late ones with a new, later date  ", share([q for q in Y if q["then"] in ("out", "limited")], lambda q: q["again"] is not None))
    return Y


def late(X, days=(0, 45, 90, 180, 365, 540)):
    """share back by so many days after the due day; a package not seen back drops out at the last copy (Kaplan-Meier), discontinued or gone ones never come back"""
    E = []
    end = max(day(t) for t in copies())
    for q in X: E.append(((q["back"] - q["due"]).days if q.get("back") else (end - q["due"]).days, bool(q.get("back")), q["w"]))
    S, out, n = 1.0, {}, sum(e[2] for e in E); E.sort(key=lambda e: e[0]); i = 0
    for d in days:
        while i < len(E) and E[i][0] <= d: S *= 1 - E[i][2] / n if E[i][1] else 1; n -= E[i][2]; i += 1
        out[d] = round(100 * (1 - S))
    return out


# ---- the forecast: only what was known the day the promise was seen
import math
FEAT = ("company", "days", "recovery", "limited", "listed", "others", "open", "inject")


def grow(X, a):
    """walk forward: every promise from day a on, judged from promises settled before it was seen. Adds base (share so far), comp (company's own share mixed in) and ours"""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    X = sorted((q for q in X if q.get("then")), key=lambda q: q["seen"]); y = lambda q: float(q["then"] == "back"); out = []
    def rate(H, co): n = sum(h["w"] for h in H); k = sum(h["w"] * y(h) for h in H); A = [h for h in H if h["co"] == co]; b = (k + .23) / (n + 1); return b, (20 * b + sum(h["w"] * y(h) for h in A)) / (20 + sum(h["w"] for h in A))
    def row(q, c): return [math.log(c / (1 - c)), math.log(1 + (q["due"] - q["seen"]).days), q["kind"] == "recovery", q["st"] == "limited", math.log(1 + max(0, (q["seen"] - q["listed"]).days if q["listed"] else 365)), math.log(1 + q["others"]), math.log(1 + q["open"]), "inject" in q["drug"].lower()]
    memo = {}
    for d in sorted({q["seen"] for q in X if q["seen"] >= a}):
        H = [q for q in X if q["at"] < d]
        if sum(q["w"] for q in H) < 40: continue
        F = []
        for q in H:                                                    # the company's record as it stood when that older promise was seen
            if id(q) not in memo: memo[id(q)] = row(q, rate([h for h in X if h["at"] < q["seen"]], q["co"])[1])
            F.append(memo[id(q)])
        m = make_pipeline(StandardScaler(), LogisticRegression(C=.1, max_iter=500)); m.fit(np.array(F, float), [y(q) for q in H], logisticregression__sample_weight=[q["w"] for q in H])
        for q in (q for q in X if q["seen"] == d): b, c = rate(H, q["co"]); q.update(base=b, comp=c, ours=float(m.predict_proba(np.array([row(q, c)], float))[0, 1])); out.append(q)
    return out, m


def judge(O):
    y = lambda q: float(q["then"] == "back"); W = sum(q["w"] for q in O); print(f"{W:.0f} votes, {len(O)} packages, on time {100 * sum(q['w'] * y(q) for q in O) / W:.1f}%")
    for k in ("base", "comp", "ours"):
        P = [(q["w"], q["w"] * y(q), q[k]) for q in O]; pos = [(w, v, z) for w, v, z in P if v]; neg = [(w, z) for w, v, z in P if not v]; auc = sum(w * u * ((z > x) + .5 * (z == x)) for w, _, z in pos for u, x in neg) / (sum(w for w, _, _ in pos) * sum(u for u, _ in neg))
        print(f"  {k:5} squared miss {sum(q['w'] * (q[k] - y(q)) ** 2 for q in O) / W:.4f}  log miss {-sum(q['w'] * math.log(q[k] if y(q) else 1 - q[k]) for q in O) / W:.4f}  pairs right {auc:.3f}")
    Q = sorted(O, key=lambda q: q["ours"]); acc = 0; B = [[], [], [], [], []]
    for q in Q: B[min(4, int(5 * acc / W))].append(q); acc += q["w"]
    for b in B: w = sum(q["w"] for q in b); print(f"    said {100 * sum(q['w'] * q['ours'] for q in b) / w:3.0f}%  happened {100 * sum(q['w'] * y(q) for q in b) / w:3.0f}%  ({w:.0f} votes)")


def practice():
    X = first(date(2019, 1, 1), SPLIT - timedelta(1)); Y = look(X); print("fresh promises (list seen without it at most 60 days before)", share([q for q in Y if q["new"]], lambda q: q["then"] == "back")); print("back by days after the due day:", late(Y), "| recovery dates", late([q for q in Y if q["kind"] == "recovery"]), "| next delivery", late([q for q in Y if q["kind"] == "delivery"]))
    O, m = grow(Y, date(2020, 7, 1)); judge(O); print({f: round(c, 2) for f, c in zip(FEAT, m[-1].coef_[0])})


def curve():
    """after the exam and the blind rebuild: every first promise, not only those with a copy soon after the due day"""
    import json, pickle
    out = {}
    for name, a, b in (("2019 to 2021", date(2019, 1, 1), SPLIT - timedelta(1)), ("2022 to 2026", date(2022, 10, 1), LAST)):
        X = votes([q for q in first(a, b) if q["due"] <= LAST]); pickle.dump(X, open(D / f"rows_{name[:4]}.pkl", "wb")); days = (0, 14, 30, 45, 60, 90, 120, 180, 270, 365)
        out[name] = dict(packages=len(X), votes=round(sum(q["w"] for q in X)), companies=len({q["co"] for q in X}), all=late(X, days), recovery=late([q for q in X if q["kind"] == "recovery"], days), delivery=late([q for q in X if q["kind"] == "delivery"], days)); Z = [q for q in X if q["last"]]; print(name, out[name]); print("  listed as available 35 to 55 days after", share(Z, lambda q: q["last"] == "back"), "| available or limited", share(Z, lambda q: q["last"] in ("back", "limited")))
    Path("research/drugshort/curve.json").write_text(json.dumps(out, indent=1))


def exam():
    """once: promises seen October 2022 or later"""
    import json
    f = Path("research/drugshort/EXAM.json")
    if f.exists(): print("already opened", f.read_text()); return
    C = copies(); miss = [t for t in C if not good(D / f"{t}.csv")]; print("copies missing:", miss)
    if len(miss) > 8: print("too many missing, exam stays closed"); return
    old = votes([q for q in first(date(2019, 1, 1), SPLIT - timedelta(1)) if q.get("then")]); X = [q for q in first(date(2022, 10, 1), LAST) if q["due"] <= LAST]; Y = look(X); b = lambda q: q["then"] == "back"
    print("promises we saw appear", share([q for q in Y if q["new"]], b)); print("back by days after the due day:", late(Y), "| recovery dates", late([q for q in Y if q["kind"] == "recovery"]), "| next delivery", late([q for q in Y if q["kind"] == "delivery"]))
    O, _ = grow(old + Y, date(2022, 10, 1)); judge(O); W = lambda Z: sum(q["w"] for q in Z); H = [q for q in Y if q["half"]]; L = [q for q in Y if q["then"] in ("out", "limited")]; sq = lambda k: sum(q["w"] * (q[k] - b(q)) ** 2 for q in O) / W(O)
    v = [W([q for q in Y if b(q)]) / W(Y), W([q for q in H if q["half"] == "back"]) / W(H), W([q for q in L if q["again"]]) / W(L), sq("base") - sq("comp")]; R = dict(opened=str(datetime.now())[:16], packages=len(Y), votes=round(W(Y)), companies=len({q["co"] for q in Y}), values=[round(x, 4) for x in v], held=[.13 <= v[0] <= .33, v[1] <= .65, v[2] >= .5, v[3] < .005])
    f.write_text(json.dumps(R, indent=1)); print(json.dumps(R))


def lists(a=date(2019, 1, 1)):
    """every copy from day a on as {package: line}"""
    T = [t for t in copies() if good(D / f"{t}.csv") and day(t) >= a]; C = []
    for t in T:
        k = {}
        for x in read(t):
            if x["key"] not in k or (k[x["key"]]["status"] != "current" and x["status"] == "current"): x["st"], x["p"] = state(x), promise(x); k[x["key"]] = x
        C.append(k)
    return [day(t) for t in T], C


def near(a=date(2022, 10, 1), b=LAST):
    """looked at afterwards: a medicine still short a few days or weeks before its date. Share listed as back in a copy soon after the date and about six weeks later; one vote per maker, drug and date"""
    days, C = lists()
    for lo, hi in ((3, 14), (15, 45)):
        for w in ((0, 7), (0, 14), (38, 52), (80, 100)):
            n = {}
            for i, (d, k) in enumerate(zip(days, C)):
                if not a <= d <= b: continue
                for key, x in k.items():
                    if x["status"] != "current" or x["st"] not in ("out", "limited") or not x["p"] or not lo <= (x["p"][1] - d).days <= hi: continue
                    due = x["p"][1]; j = next((j for j in range(i + 1, len(days)) if w[0] <= (days[j] - due).days <= w[1]), None)
                    if j is not None: n.setdefault((x["co"], x["drug"], due), []).append(C[j].get(key, {}).get("st") == "back")
            print(f"date {lo} to {hi} days ahead, copy {w[0]} to {w[1]} days after it: {100 * sum(sum(z) / len(z) for z in n.values()) / len(n):.0f}% back, {len(n)} medicines, {len({q[2] for q in n})} dates")


def moved(a=date(2022, 10, 1)):
    """looked at afterwards: is the second or third date for the same shortage kept as often as the first? Ranges draw whole makers again"""
    import numpy as np
    from collections import Counter
    days, C = lists(); seen, E, now = {}, [], []; end = days[-1]
    for i, (d, k) in enumerate(zip(days, C)):
        for key, x in k.items():
            if x["status"] != "current" or x["st"] not in ("out", "limited"): seen.pop(key, None); continue
            if not x["p"]: continue
            due = x["p"][1]; h = seen.setdefault(key, [])
            if not h or h[-1] != due:
                h.append(due)
                if due >= d >= a: E.append(dict(co=x["co"], drug=x["drug"], copy=i, mv=min(2, len(h) - 1), due=due, bk=next((days[j] for j in range(i + 1, len(days)) if C[j].get(key, {}).get("st") == "back"), None)))
            if i == len(days) - 1 and due >= d: now.append(min(2, len(h) - 1))
        for key in [z for z in seen if z not in k]: del seen[key]
    n = Counter((e["co"], e["drug"], e["copy"]) for e in E); cos = sorted({e["co"] for e in E}); G = np.random.default_rng(2); W = [Counter(G.choice(cos, len(cos))) for _ in range(300)]; print(len(E), "dates; open now: never moved, once, twice or more", [now.count(m) for m in range(3)])
    def share(m, h, W): z = [e for e in E if e["mv"] == m and (end - e["due"]).days >= h]; w = [W[e["co"]] / n[e["co"], e["drug"], e["copy"]] for e in z]; return 100 * sum(v for v, e in zip(w, z) if e["bk"] and (e["bk"] - e["due"]).days <= h) / max(sum(w), 1e-9)
    for h in (0, 45, 180): r = [share(m, h, dict.fromkeys(cos, 1)) for m in range(3)]; q = np.array([[share(m, h, w) for m in range(3)] for w in W]); print(h, "days after: first, second, later dates", [round(x) for x in r], "later minus first, 95%", np.percentile(q[:, 2] - q[:, 0], (2.5, 97.5)).round(0))


def forward():
    """every date that stands open in the newest copy, with the share that was back after so many days in 2022 to 2026"""
    import hashlib, json
    t = copies()[-1]; d = day(t); C = json.loads(Path("research/drugshort/curve.json").read_text())["2022 to 2026"]; out = {}
    for x in read(t):
        x["st"], x["p"] = state(x), promise(x)
        if x["status"] == "current" and x["st"] in ("out", "limited") and x["p"] and x["p"][1] >= d: kind, due = x["p"]; out[x["key"]] = dict(ndc=x["key"], maker=x["co"], drug=x["drug"], status=x["st"], kind=kind, due=str(due), **{f"by_{n}": C[kind][str(n)] for n in (0, 45, 180)})
    f = Path("ledger/world2027/drugs_2026-12-25.json")
    if f.exists(): print("sealed already"); return
    f.write_text(json.dumps(dict(made="2026-12-25", copy=t, says="share of packages listed as available at least once by the due day, 45 and 180 days after it", rows=sorted(out.values(), key=lambda x: (x["due"], x["drug"]))), indent=1, ensure_ascii=False), encoding="utf8", newline="\n"); h = hashlib.sha256(f.read_bytes()).hexdigest(); print(len(out), "dates,", len({(x["maker"], x["drug"]) for x in out.values()}), "medicines by maker, due", min(x["due"] for x in out.values()), "to", max(x["due"] for x in out.values()), h)
    from collections import Counter
    print(sorted(Counter(x["due"][:7] for x in out.values()).items()), Counter(x["kind"] for x in out.values()))


if __name__ == "__main__": {"get": get, "practice": practice, "exam": exam, "curve": curve, "forward": forward, "near": near, "moved": moved}[sys.argv[1]]()
