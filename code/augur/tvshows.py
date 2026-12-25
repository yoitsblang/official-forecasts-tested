"""Will the show come back? Data and test (Claude, 2026-12-25; plan: research/tvshows/PLAN.md). Data: TVmaze, CC BY-SA.
python -m augur.tvshows get      episode dates of every scripted English show since 2010, one request each, within the site's limit of 20 in 10 seconds; restartable
python -m augur.tvshows practice   seasons that ended 2012 to 2018, walked forward
python -m augur.tvshows exam       seasons that ended 2019 to 2024, once, after the claims have their numbers"""
from __future__ import annotations
import collections, datetime as dt, gzip, json, sys, time, urllib.error, urllib.request
from pathlib import Path
from .paths import DATA

D = DATA / "tv"; E = D / "eps"; H = {"User-Agent": "ResearchClient/1.0"}


def shows():
    L = []
    for p in D.glob("p*.json"): L += json.loads(p.read_text(encoding="utf8"))
    return [x for x in L if x["language"] == "English" and x["type"] == "Scripted" and (x.get("premiered") or "") >= "2010"]


def get():
    S = sorted(shows(), key=lambda x: x["id"]); have = set()
    for p in E.glob("*.gz"): have |= {json.loads(l)["id"] for l in gzip.open(p, "rt", encoding="utf8")}
    S = [x for x in S if x["id"] not in have]; print("to fetch", len(S), "have", len(have), flush=True); t0, out, bad = time.time(), [], 0
    def keep():
        if out:
            q = E / f"{int(time.time())}.tmp"
            with gzip.open(q, "wt", encoding="utf8") as f: f.writelines(json.dumps(r) + "\n" for r in out)
            q.replace(q.with_suffix(".gz")); out.clear()
    for n, x in enumerate(S, 1):
        for k in range(5):
            try: e = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.tvmaze.com/shows/{x['id']}/episodes", headers=H), timeout=40).read()); out.append(dict(id=x["id"], eps=[[i["season"], i["number"], i["airdate"], i["runtime"]] for i in e])); break
            except urllib.error.HTTPError as err:
                if err.code == 404: bad += 1; break
                time.sleep(8)
            except Exception: time.sleep(8)
        else: bad += 1
        if n % 500 == 0: keep(); print(n, "missing", bad, f"{time.time() - t0:.0f} s", flush=True)
        time.sleep(max(0, t0 + n * .52 - time.time()) if n % 20 == 0 else .3)
    keep(); print("done", len(S), "missing", bad, flush=True)


GEN = ("Drama", "Comedy", "Crime", "Action", "Science-Fiction", "Thriller", "Romance", "Fantasy", "Mystery", "Supernatural", "Family", "Horror", "Children", "Adventure", "Medical", "Legal", "History")
BACK, SEEN = 730, 30; day = dt.date.fromisoformat


def home(x):
    c = x.get("network") or x.get("webChannel") or {}; return c.get("name") or "?", ((c.get("country") or {}).get("code") or "world"), not x.get("network")


def rows(last="2024-12-01"):
    """one row per finished season; `back` is only looked at by the callers below"""
    S = {x["id"]: x for x in shows()}; X = []
    for p in E.glob("*.gz"):
        for l in gzip.open(p, "rt", encoding="utf8"):
            r = json.loads(l); x = S.get(r["id"]); A = collections.defaultdict(list)
            if not x: continue
            for se, no, d, run in r["eps"]:
                if se and no and d: A[se].append((day(d), run))
            Z = sorted((min(d for d, _ in v), max(d for d, _ in v), len(v), sorted(q for _, q in v if q)[len([q for _, q in v if q]) // 2] if any(q for _, q in v) else 0) for v in A.values()); n, c, w = home(x)
            for i, (a, b, k, run) in enumerate(Z):
                if str(b) > last: continue
                nx = next((q[0] for q in Z[i + 1:] if q[0] > b), None); g = (nx - b).days if nx else None
                if g is not None and g <= SEEN: continue
                X.append(dict(id=r["id"], name=x["name"], s=i + 1, end=b, back=g is not None and g <= BACK, n=k, prev=Z[i - 1][2] if i else None, gap=(a - Z[i - 1][1]).days if i else None, span=(b - a).days, run=run, age=(b - Z[0][0]).days, home=n, land=c, web=w, both=bool(x.get("network") and x.get("webChannel")), gen=x.get("genres") or []))
    return sorted(X, key=lambda q: q["end"])


def known(X, t): return [x for x in X if x["end"] + dt.timedelta(BACK) < t]


def simple(T, X, k=20):
    """(a) the past share for the season number, (b) mixed with the channel's own past share"""
    sn = lambda x: min(5, x["s"]); a, b = collections.defaultdict(list), collections.defaultdict(list)
    for x in T: a[sn(x)].append(x["back"])
    m = {q: sum(v) / len(v) for q, v in a.items()}
    for x in T: b[x["home"]].append(x["back"] - m[sn(x)])
    A = [m.get(sn(x), .5) for x in X]; return A, [min(.99, max(.01, p + sum(b[x["home"]]) / (len(b[x["home"]]) + k))) for p, x in zip(A, X)]


def matrix(T, X, own):
    """channel records come from the training rows; inside the training rows, from the other shows only"""
    import zlib, numpy as np
    m = sum(x["back"] for x in T) / len(T); N = lambda v: float("nan") if v is None else v; f = lambda x: zlib.crc32(str(x["id"]).encode()) % 5; tot, cnt = collections.Counter(), collections.Counter()
    for x in T:
        for key in ((x["home"],), (x["home"], min(3, x["s"]))): tot[key] += x["back"]; cnt[key] += 1; tot[key + ("f", f(x))] += x["back"]; cnt[key + ("f", f(x))] += 1
    def rate(x, key): u = ("f", f(x)) if own else None; a = tot[key] - (tot[key + u] if own else 0); n = cnt[key] - (cnt[key + u] if own else 0); return (a + 10 * m) / (n + 10), n
    M = []
    for x in X: r1, n1 = rate(x, (x["home"],)); r2, _ = rate(x, (x["home"], min(3, x["s"]))); M.append([x["s"], x["n"], N(x["prev"]), x["n"] - x["prev"] if x["prev"] else float("nan"), N(x["gap"]), x["span"], x["span"] / max(1, x["n"]), N(x["run"]), x["age"], x["end"].month, x["web"], x["land"] == "US", x["land"] == "GB", r1, n1, r2, *(q in x["gen"] for q in GEN)])
    return np.array(M, float)


def model(T, X):
    import numpy as np
    from sklearn.ensemble import HistGradientBoostingClassifier as H
    A, B, y = matrix(T, T, True), matrix(T, X, False), [x["back"] for x in T]; return np.mean([H(max_iter=90, learning_rate=.04, max_leaf_nodes=10, min_samples_leaf=60, l2_regularization=5, max_features=.5, random_state=s).fit(A, y).predict_proba(B)[:, 1] for s in range(4)], 0)


def test(X, years):
    import numpy as np
    O = []; q = lambda P, y: float(np.mean((np.asarray(P) - y) ** 2))
    for Y in years:
        T = known(X, dt.date(Y, 1, 1)); Z = [x for x in X if x["end"].year == Y]; y = np.array([x["back"] for x in Z], float); a, b = simple(T, Z); u = model(T, Z); L = np.array([x["s"] > 1 for x in Z])
        for x, p, pb in zip(Z, u, b): x["p"], x["pb"] = float(p), pb
        R = [x for x in Z if x["s"] > 1]; w = [sum(x["back"] for x in sorted(R, key=lambda x: x[k])[:100]) for k in ("p", "pb")]; O += Z
        print(Y, "seasons", len(Z), "learned from", len(T), "came back %.2f" % y.mean(), "| squared miss: us %.4f, season number %.4f, with channel %.4f" % (q(u, y), q(a, y), q(b, y)), "| first seasons: us %.4f, simple %.4f" % (q(u[~L], y[~L]), q(np.array(b)[~L], y[~L])), "| of the 100 most endangered later seasons, back: us", w[0], "simple", w[1], flush=True)
    y = np.array([x["back"] for x in O], float); p = np.array([x["p"] for x in O]); print("together: us %.4f, simple %.4f" % (q(p, y), q([x["pb"] for x in O], y))); o = np.argsort(p)
    for g in np.array_split(o, 5): print("   said %.2f happened %.2f" % (p[g].mean(), y[g].mean()))
    return O


def practice(): X = [x for x in rows() if x["end"].year < 2019]; print(len(X), "finished seasons"); test(X, range(2013, 2019))


def exam():
    import subprocess
    F = Path("research/tvshows/EXAM.json")
    if F.exists(): sys.exit("opened already")
    if not subprocess.run(["git", "log", "-1", "--format=%h", "--grep=TV renewals: claims"], capture_output=True, text=True).stdout.strip(): sys.exit("commit the claims first")
    O = test(rows(), range(2019, 2025)); F.write_text(json.dumps([[x["id"], x["s"], str(x["end"]), x["back"], round(x["p"], 4), round(x["pb"], 4)] for x in O]), encoding="utf8")


def seal(today="2026-12-25"):
    """chances for shows whose latest season ended 30 to 200 days ago, that have no date for the next one and that nobody has called ended or renewed on TVmaze; the lean of the exam years is taken out"""
    import hashlib, numpy as np
    from sklearn.linear_model import LogisticRegression as LR
    t = day(today); lg = lambda p: np.log(np.clip(p, .02, .98) / (1 - np.clip(p, .02, .98))).reshape(-1, 1); O = json.loads(Path("research/tvshows/EXAM.json").read_text(encoding="utf8")); fix = LR(C=100).fit(lg(np.array([o[4] for o in O])), [o[3] for o in O])
    S = {x["id"]: x for x in shows()}; X = rows(today); last = {}
    for x in X: last[x["id"]] = x
    ahead = set()
    for q in E.glob("*.gz"):
        for l in gzip.open(q, "rt", encoding="utf8"):
            r = json.loads(l)
            if any(d and d > today for _, _, d, _ in r["eps"]): ahead.add(r["id"])
    Z = [x for x in last.values() if 30 <= (t - x["end"]).days <= 200 and x["id"] not in ahead and S[x["id"]]["status"] == "To Be Determined"]; T = known(X, t); u = model(T, Z); f = fix.predict_proba(lg(u))[:, 1]
    R = sorted((dict(id=x["id"], show=x["name"], season=x["s"], ended=str(x["end"]), by=str(x["end"] + dt.timedelta(BACK)), home=x["home"], p=round(float(b), 3), raw=round(float(a), 3), weight=S[x["id"]].get("weight", 0)) for x, a, b in zip(Z, u, f)), key=lambda r: -r["weight"])
    F = Path(f"ledger/world2027/tv_{today}.json"); assert not F.exists(), "sealed already"; F.write_text(json.dumps(dict(sealed=today, question="another season starts within 730 days of the last episode", source="TVmaze, CC BY-SA", learned_from=len(T), rows=R), ensure_ascii=False, indent=0), encoding="utf8"); h = hashlib.sha256(F.read_bytes()).hexdigest()
    with open("ledger/world2027/seals.txt", "a", encoding="utf8", newline="\n") as g: g.write(f"{today} {F.name} {h}\n")
    print(len(R), "shows, mean chance %.2f" % np.mean(f)); [print(r["show"], "season", r["season"], r["home"], r["ended"], r["p"]) for r in R[:25]]


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
