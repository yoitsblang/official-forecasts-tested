"""What became of every federal grant forecast that stood in an archived copy of the list (Claude, 2026-12-25; plan and claims: research/grants/PLAN.md, second part).
Today's list cannot answer it: agencies delete forecasts, and the deleted ones are the failures.
python -m augur.grantcopies get 20190119 ...     fetch copies from the Internet Archive and read them
python -m augur.grantcopies fate 20190119 ...    count what became of the forecasts in them"""
from __future__ import annotations
import warnings; warnings.filterwarnings("ignore", category=FutureWarning)
import collections, datetime as dt, difflib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
from . import grantopen as G

D = DATA / "grants"; O = D / "old"; WWW = {"20190119": "20190119205442", "20201016": "20201016220358", "20210318": "20210323161707"}
PRACTICE = ("20190119", "20201016", "20210318"); EXAM = ("20240120", "20240513", "20240920", "20241112", "20250127", "20250406", "20250701", "20251001"); SLACK = 14; YEAR = 365; END = dt.date(2026, 12, 23); LOOSE = False
nt = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
md = lambda s: dt.date(int(s[4:]), int(s[:2]), int(s[2:4])) if s and len(s) == 8 and s.isdigit() else None
PLAIN = re.compile(r"\b(notice of intent to publish|notice of special interest|notice of funding opportunity|funding opportunity|announcement|nofo|nofa|foa|a|an|the|for|of|and|to|in|on|with|under|fiscal year|fy ?\d*|20\d\d|[rukptx]\w?\d\d|clinical trials?|required|optional|not allowed|forecast|program|programs|grants?)\b")
words = lambda t: {w.rstrip("s") for w in PLAIN.sub(" ", nt(t.replace("&#8211;", " ").replace("&amp;", " "))).split() if len(w) > 1}
asday = lambda c: dt.date(int(c[:4]), int(c[4:6]), int(c[6:]))


def get(*C):
    days = json.loads((O / "days.json").read_text())
    def one(c):
        z, j = O / f"{c}.zip", O / f"{c}.json"
        if not j.exists():
            t, u = (WWW[c], f"https://www.grants.gov/extract/GrantsDBExtract{c}v2.zip") if c in WWW else days[c][:2]
            for _ in range(4):
                if subprocess.run(["curl", "-s", "-f", "-L", "-C", "-", "-m", "300", "-o", str(z), f"https://web.archive.org/web/{t}id_/{u}"]).returncode in (0, 33): break
            print(subprocess.run([sys.executable, "-I", "augur/grantcopy_read.py", str(z), str(j)], capture_output=True, text=True).stdout.strip(), flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, C))


class Known:
    """every real announcement we know of: today's list, plus those seen in any archived copy (some are deleted later too)"""
    def __init__(s, copies, loose=False):
        s.loose = loose
        s.today = {str(h["id"]): h for h in json.loads((D / "index.json").read_text(encoding="utf8"))}; s.hist = {f["key"]: f for f in G.forecasts()}; s.open, A = {}, {}
        for i, h in s.today.items():
            if h["docType"] == "synopsis" and h.get("openDate"): m, d, y = h["openDate"].split("/"); A[i] = (dt.date(int(y), int(m), int(d)), (h.get("number") or ""), h.get("title"))
        s.lost = 0
        for c in copies:
            for i, p, n, t in json.loads((O / f"{c}.json").read_text(encoding="utf8"))["announced"]:
                if i not in A and md(p): A[i] = (md(p), n or "", t); s.lost += 1
        s.A = A; s.num, s.word = collections.defaultdict(list), collections.defaultdict(list)
        for i, (d, n, t) in A.items():
            if d.year < 2018: continue
            s.num[n.upper().strip()].append(i)
            for w in set(nt(t).split()): s.word[w].append(i)
        if loose:
            s.bag, s.key = {}, collections.defaultdict(set)
            for i, (d, n, t) in A.items():
                if d.year >= 2018: s.bag[i] = words(t or ""); [s.key[w].add(i) for w in s.bag[i]]

    def opened(s, i):
        f = s.hist.get(i); return (f and f["open"]) or (s.A[i][0] if i in s.A else None)

    def again(s, o, day):
        """the same grant announced under another record, from a month before the copy to a year after the planned date"""
        e = max(md(o.get("EstimatedSynopsisPostDate")) or day, day); lo, hi = day - dt.timedelta(30), e + dt.timedelta(YEAR); ok = lambda i: i != o["OpportunityID"] and lo <= s.A[i][0] <= hi
        N = [s.A[i][0] for i in s.num.get(o["OpportunityNumber"].upper().strip(), []) if ok(i)]
        if N: return min(N)
        t = nt(o["OpportunityTitle"]); w = sorted(set(t.split()), key=lambda x: len(s.word.get(x, ()))); C = collections.Counter(i for x in w[:8] for i in s.word.get(x, ()) if len(s.word[x]) < 20000)
        B = [(difflib.SequenceMatcher(None, t, nt(s.A[i][2])).ratio(), i) for i, k in C.items() if k >= .6 * min(8, len(w)) and ok(i)]; B = [b for b in B if b[0] >= .85]
        if B: return s.A[max(B)[1]][0]
        if s.loose:                                                                 # added after the exam: forecasts that were deleted and announced anew without "Notice of Intent to Publish ..."
            q = words(o["OpportunityTitle"]); C = collections.Counter(i for w in q for i in s.key.get(w, ()) if ok(i)); B = [(k / len(q | s.bag[i]), i) for i, k in C.items() if k >= 3 or k == len(q) == len(s.bag[i])]; B = [b for b in B if b[0] >= .7]
            if B: s.found = getattr(s, "found", []); s.found.append((max(B)[0], o["AgencyCode"], o["OpportunityTitle"], s.A[max(B)[1]][2], str(s.A[max(B)[1]][0]))); return s.A[max(B)[1]][0]
        return None


def fates(c, K):
    day, X = asday(c), []
    for o in json.loads((O / f"{c}.json").read_text(encoding="utf8"))["forecasts"]:
        a = md(o.get("ArchiveDate"))
        if a and a < day: continue
        i, e = o["OpportunityID"], md(o.get("EstimatedSynopsisPostDate")); op, other = K.opened(i), None
        if op and op < day: continue                                                # already open that day
        if not op: other = K.again(o, day)
        z = op or other; X.append(dict(copy=c, id=i, ag=o["AgencyCode"], est=e, day=day, state="ahead" if e and e >= day else "past" if e else "none", open=z, other=bool(other), gone=i not in K.today, late=(z - e).days if z and e else None, version=int((re.findall(r"\d+", o.get("Version", "")) or [1])[0]), quiet=(day - (md(o.get("LastUpdatedDate")) or day)).days, age=(day - (md(o.get("PostDate")) or day)).days, title=o["OpportunityTitle"], num=o.get("OpportunityNumber")))
    return X


def kind(x):
    if x["open"]: return "on time" if x["late"] is not None and x["late"] <= SLACK else "within a year" if x["late"] is None or x["late"] <= YEAR else "later"
    return "never"


def settled(x):
    """is the answer known? On time needs two weeks after the date; for copies up to 2024, "never" needs a year"""
    return x["est"] is None or x["est"] + dt.timedelta(YEAR if x["day"].year < 2025 else SLACK) < END


def table(X, name):
    X = [x for x in X if settled(x)]
    for st in ("ahead", "past", "none"):
        Y = [x for x in X if x["state"] == st]; n = len(Y)
        if not n: continue
        c = collections.Counter(map(kind, Y)); nv = [x for x in Y if kind(x) == "never"]; print(f"{name} {st:5} {n:4} |", " | ".join(f"{k} {c[k]} ({100 * c[k] / n:.0f}%)" for k in ("on time", "within a year", "later", "never")), f"| of the never: record deleted {sum(x['gone'] for x in nv)} of {len(nv)} | under another record {sum(x['other'] for x in Y)} | seen from today's list alone: never {100 * np_mean([not x['open'] for x in Y if not x['gone']]):.0f}%")


def np_mean(v): return sum(v) / len(v) if v else float("nan")


def fate(*C):
    if set(C) & set(EXAM) and not subprocess.run(["git", "log", "-1", "--format=%h", "--grep=Grant forecasts: claims"], capture_output=True, text=True).stdout.strip(): sys.exit("commit the claims first")
    K = Known([p.stem for p in O.glob("2*.json")], LOOSE); print("announcements known only from old copies", K.lost); A = []
    for c in C: X = fates(c, K); table(X, c); A += X
    table(A, "all     "); return A


AG = ("HHS-CDC", "HHS-NIH", "HHS-ACF", "HHS-HRSA", "HHS", "USAID", "DOS", "DOI", "USDA", "ED", "DOE", "NSF")
TARGETS = {"open in 90 days": lambda x: bool(x["open"]) and (x["open"] - x["day"]).days <= 90, "open in 180 days": lambda x: bool(x["open"]) and (x["open"] - x["day"]).days <= 180, "open in 365 days": lambda x: bool(x["open"]) and (x["open"] - x["day"]).days <= 365}


def row(x):
    import math
    d = (x["est"] - x["day"]).days if x["est"] else 0; a = next((k for k in AG if x["ag"].startswith(k)), "other"); lg = lambda v: math.log1p(max(0, v)) / 5
    return [x["state"] == "past", x["state"] == "none", lg(d), max(0, d) / 180, lg(-d), max(0, -d) / 365, lg(x["quiet"]), lg(x["age"]), x["version"] > 1] + [a == k for k in AG]


def learn(T, t, X):
    from sklearn.linear_model import LogisticRegression
    return LogisticRegression(C=.5, max_iter=2000).fit([row(x) for x in T], [t(x) for x in T]).predict_proba([row(x) for x in X])[:, 1]


def base(T, t, X):
    """the plain past share for forecasts in the same state (date ahead, by how far; date past; no date)"""
    k = lambda x: (x["state"], min(3, (x["est"] - x["day"]).days // 45) if x["state"] == "ahead" else 0); A = collections.defaultdict(list)
    for x in T: A[k(x)].append(t(x))
    m = np_mean([t(x) for x in T]); return [(sum(A[k(x)]) + 5 * m) / (len(A[k(x)]) + 5) for x in X]


def score(T, X, name):
    out = {}
    for n, t in TARGETS.items():
        y = [float(t(x)) for x in X]; q = lambda P: np_mean([(p - v) ** 2 for p, v in zip(P, y)]); us, b = learn(T, t, X), base(T, t, X); word = [float(x["state"] == "ahead" and (x["est"] - x["day"]).days <= int(n.split()[2])) for x in X]; out[n] = (q(us), q(b), q(word)); print(f"{name} {n:16} n {len(X)} happened {np_mean(y):.2f} | said {np_mean(list(us)):.2f} | squared miss: us {q(us):.3f}, past share {q(b):.3f}, agency's word {q(word):.3f}")
    return out


def practice():
    K = Known(PRACTICE); A = {c: fates(c, K) for c in PRACTICE}
    for c in PRACTICE:
        ids = {x["id"] for x in A[c]}; score([x for k in PRACTICE if k != c for x in A[k] if x["id"] not in ids], A[c], c)


def exam():
    """the frozen test: learned on the three practice copies, scored once on the eight later ones"""
    done = Path("research/grants/EXAM2.json")
    if done.exists(): sys.exit("opened already")
    A = fate(*EXAM); T = fate(*PRACTICE); R = {}
    for name, sel in (("2024 copies", lambda c: c < "2025"), ("2025 copies", lambda c: c >= "2025")): X = [x for x in A if sel(x["copy"])]; print(); table(X, name); R[name] = score(T, X, name)
    for c in EXAM: R[c] = score(T, [x for x in A if x["copy"] == c], c)
    done.write_text(json.dumps(R, indent=1), encoding="utf8")


def corrected():
    """the same tables with the wider matching, for the copies before the change of government and after"""
    globals()["LOOSE"] = True
    for name, C in (("2019-21", PRACTICE), ("2024", EXAM[:4]), ("2025", EXAM[4:])): print("==", name); fate(*C)


NAMES = {"HHS-NIH": "NIH", "HHS-CDC": "CDC", "HHS-ACF": "Children and Families", "HHS-HRSA": "Health Resources", "HHS-ACL": "Community Living", "HHS-SAMHS": "Substance Abuse and Mental Health", "HHS": "other Health Department", "USAID": "USAID", "DOS": "State Department", "NEH": "Humanities", "DOI": "Interior", "USDA": "Agriculture", "DOT": "Transportation", "DOL": "Labor", "NSF": "Science Foundation", "DOC": "Commerce"}
office = lambda a: next((v for k, v in NAMES.items() if a.startswith(k)), "other")


def once():
    """every forecast counted once, on the first copy that shows its date still ahead; wider matching; by office"""
    K = Known([p.stem for p in O.glob("2*.json")], True); R, Z = {}, {}; from time import time; t = time()
    for c in PRACTICE + EXAM: Z[c] = fates(c, K); print(c, len(Z[c]), f"{time() - t:.0f} s", flush=True)
    for name, C in (("2019 to 2024", PRACTICE + EXAM[:4]), ("2025", EXAM[4:])):
        F = {}
        for c in C:
            for x in Z[c]:
                if x["state"] == "ahead" and settled(x): F.setdefault(x["id"], x)
        A = collections.defaultdict(list); [A[o].append(x) for x in F.values() for o in ("all", office(x["ag"]))]; R[name] = {o: dict(n=len(v), **{k: sum(kind(x) == k for x in v) for k in ("on time", "within a year", "later", "never")}, deleted=sum(kind(x) == "never" and x["gone"] for x in v)) for o, v in A.items() if len(v) >= 15}
        for o, v in sorted(R[name].items(), key=lambda z: -z[1]["n"]): print(name, f"{o:34}", v)
    F = {}                                                                          # split by the promised date itself (asked for by the independent check): before and after January 20, 2025
    for c in PRACTICE + EXAM:
        for x in Z[c]:
            if x["state"] == "ahead" and settled(x): F.setdefault(x["id"], x)
    cut = dt.date(2025, 1, 20); R["by promised date"] = {n: dict(n=len(v), **{k: sum(kind(x) == k for x in v) for k in ("on time", "within a year", "later", "never")}, deleted=sum(kind(x) == "never" and x["gone"] for x in v), opened_and_deleted=sum(kind(x) != "never" and x["gone"] for x in v), delay=sorted(x["late"] for x in v if x["open"])[sum(bool(x["open"]) for x in v) // 2], delay_quarter=sorted(x["late"] for x in v if x["open"])[3 * sum(bool(x["open"]) for x in v) // 4]) for n, sel in (("before January 20, 2025", lambda x: x["est"] < cut), ("January 20 to September 30, 2025", lambda x: cut <= x["est"] <= dt.date(2025, 9, 30)), ("October 1, 2025 to December 8, 2026", lambda x: x["est"] > dt.date(2025, 9, 30))) if (v := [x for x in F.values() if sel(x)])}
    for n, v in R["by promised date"].items(): print(n, v)
    ask = lambda x: bool(re.search(r"\bRFI\b|RFI[-_ ]|SOURCES? SOUGHT|REQUESTS? FOR INFORMATION", (str(x["num"]) + " " + x["title"]).upper())); V = {}   # requests for information are not grants
    for c in EXAM[:4]:
        for x in Z[c]:
            if x["state"] != "ahead": V.setdefault((x["state"], x["id"]), x)
    R["old or no date, copies of 2024, each once, counted from the day of the copy"] = {}
    for n, sel in (("date passed up to a year ago", lambda x: x["state"] == "past" and (x["day"] - x["est"]).days <= 365), ("date passed more than a year ago", lambda x: x["state"] == "past" and (x["day"] - x["est"]).days > 365), ("no date", lambda x: x["state"] == "none")):
        v = [x for x in V.values() if sel(x)]; g = [x for x in v if not ask(x)]; q = dict(n=len(v), requests_for_information=len(v) - len(g), grants=len(g), opened_within_a_year=sum(bool(x["open"]) and (x["open"] - x["day"]).days <= YEAR for x in g)); R["old or no date, copies of 2024, each once, counted from the day of the copy"][n] = q; print(n, q)
    v = [x for x in F.values() if x["day"].year == 2024]; q = dict(n=len(v), requests_for_information=sum(map(ask, v)), opened_within_a_year=sum(bool(x["open"]) and (x["open"] - x["day"]).days <= YEAR for x in v)); R["date ahead, copies of 2024, each once, counted from the day of the copy"] = q; print("date ahead", q)
    R["copies"] = {c: {st: dict(n=len(v), **{k: sum(kind(x) == k for x in v) for k in ("on time", "within a year", "later", "never")}, deleted=sum(kind(x) == "never" and x["gone"] for x in v)) for st in ("ahead", "past", "none") if (v := [x for x in Z[c] if x["state"] == st and settled(x)])} for c in PRACTICE + EXAM}
    Path("research/grants/once.json").write_text(json.dumps(R, indent=1), encoding="utf8")


def forward():
    """would the model, learned only on answers known by then, have helped on the newest copy whose year is over?"""
    globals()["LOOSE"] = True; K = Known([p.stem for p in O.glob("2*.json")], True); t = asday(EXAM[-1]); T = [x for c in PRACTICE + EXAM[:4] if (t - asday(c)).days > 366 for x in fates(c, K)]; score(T, fates(EXAM[-1], K), "October 2025, learned on copies a year old or older")


def keep(log=print):
    """today's open forecasts in the shape of the archived copies (one search, then one request each, about three minutes); a week that is missing is not made up"""
    import gzip, time
    from .grantget import post
    W = D / "weekly"; W.mkdir(exist_ok=True); f = W / f"{dt.date.today():%Y%m%d}.json.gz"
    if f.exists(): return log(f"grant list of today already kept: {f.name}")
    d = post("search2", dict(rows=3000, startRecordNum=0, oppStatuses="forecasted", keyword=""))["data"]; H = d["oppHits"]; assert len(H) == d["hitCount"], (len(H), d["hitCount"]); X, t = [], time.time()
    for h in H:
        if time.time() - t > 600: return log("grant list not kept: the site is too slow today")
        r = post("fetchOpportunity", dict(opportunityId=int(h["id"])), tries=3).get("data") or {}; q = r.get("forecast") or {}; X.append(dict(id=h["id"], num=h.get("number"), title=h.get("title"), ag=r.get("owningAgencyCode"), est=q.get("estSynopsisPostingDateStr"), post=q.get("postingDateStr"), saved=q.get("createTimeStampStr"), version=q.get("version")))
    with gzip.open(f, "wt", encoding="utf8") as o: json.dump(X, o)
    log(f"grant list kept: {len(X)} open forecasts")


def standing(day):
    """today's open forecasts in the same shape as the rows from the copies"""
    I = {str(h["id"]): h for h in json.loads((D / "index.json").read_text(encoding="utf8"))}; X = []
    for r in G.load():
        f = r["forecast"]; h = I.get(r["key"])
        if not h or h["docType"] != "forecast" or h["status"] != "forecasted" or not f: continue
        est = G.day(f.get("estSynopsisPostingDateStr")); upd = G.day(f.get("createTimeStampStr")) or day; X.append(dict(copy="live", id=r["key"], num=r["num"], ag=r["ag"], est=est, day=day, state="ahead" if est and est >= day else "past" if est else "none", version=f.get("version") or 1, quiet=(day - upd).days, age=(day - (G.day(f.get("postingDateStr")) or day)).days, title=r["title"], money=f.get("estimatedFunding"), due=G.day(f.get("estApplicationResponseDateStr"))))
    return X


def live(day="2026-12-25"):
    """chances for every forecast open today, learned on all copies whose answers are known; sealed once"""
    import hashlib
    out = Path(f"ledger/world2027/grants_{day}.json"); assert not out.exists(), "already sealed"; t = dt.date.fromisoformat(day); C = [c for c in PRACTICE + EXAM if (t - asday(c)).days > 366]; K = Known([p.stem for p in O.glob("2*.json")], True); T = [x for c in C for x in fates(c, K)]; X = standing(t); P = {n: learn(T, f, X) for n, f in TARGETS.items()}
    rows = sorted(([x["id"], x["num"], x["ag"], x["title"], str(x["est"] or ""), *(round(float(P[n][i]), 3) for n in TARGETS)] for i, x in enumerate(X)), key=lambda r: -r[6]); b = {n: base(T, f, X) for n, f in TARGETS.items()}
    j = dict(made=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), asof=day, what="Every federal grant forecast open on Grants.gov on the day above: chance that the real announcement is out within 90, 180 and 365 days, under the same record or another one", columns=["record", "number", "agency", "title", "agency's date", *TARGETS], n=len(rows), expected={n: round(float(sum(P[n])), 1) for n in TARGETS}, plain_past_share={n: round(float(sum(b[n])), 1) for n in TARGETS}, copies=C, note="In its exam the model was closer than both simple rules for the 2024 copies, but lost to the plain past share at 365 days for the 2025 copies, and learned on old copies only it said 40% for 180 days in October 2025 when 9% came. This list is learned on all copies, 2025 included. If the total is off, it is more likely too high.", claims=["1. squared miss below the plain past share at 180 and 365 days", "2. of the forecasts whose date is still ahead, fewer than 40% open within 14 days after it", "3. of those that never open within a year, more than half are deleted from the list"], list=rows)
    q = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); out.write_bytes(q); print(out.name, len(rows), collections.Counter(x["state"] for x in X), j["expected"], j["plain_past_share"], hashlib.sha256(q).hexdigest())


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
