"""When does a federal grant forecast really open? (Claude, 2026-12-25; plan: research/grants/PLAN.md, data: augur/grantget.py)
python -m augur.grantopen practice [counts|2019..2022]     counts and walk-forward test, snapshots 2018 to 2022 only
python -m augur.grantopen exam         snapshots 2023 to 2025; refuses unless research/grants/CLAIMS.json is committed, and only runs once"""
from __future__ import annotations
import datetime as dt, gzip, json, math, subprocess, sys
from pathlib import Path
from .paths import DATA
import numpy as np

D = DATA / "grants"; R = Path("research/grants"); H = (90, 180, 365); SLACK = 14; DAY = dt.timedelta(1)
day = lambda s: dt.date(*map(int, s[:10].split("-"))) if s and s[:4].isdigit() and 2010 < int(s[:4]) < 2040 else None


def load():
    L = []
    for p in sorted((D / "parts").glob("*.gz")):
        for l in gzip.open(p, "rt", encoding="utf8"):
            r = json.loads(l)
            if r["forecast"] or any(h["forecast"] for h in r["hist"]): L.append(r)
    return L


def forecasts():
    """parsed once and kept, since reading fifty thousand records takes most of the time"""
    import pickle; c = D / "forecasts.pkl"; new = max(p.stat().st_mtime for p in (D / "parts").glob("*.gz"))
    if c.exists() and c.stat().st_mtime > new: return pickle.loads(c.read_bytes())
    F = [f for f in map(forecast, load()) if f]; c.write_bytes(pickle.dumps(F)); return F


def forecast(r):
    """versions of the forecast by the day they were saved, and the day it really opened (first saved announcement's posting date)"""
    V, S = {}, []
    for h in r["hist"] + [r]:
        f, s = h["forecast"], h["synopsis"]
        if f and day(f.get("createTimeStampStr")):
            k = f.get("version") or 0; q = dict(at=day(f["createTimeStampStr"]), est=day(f.get("estSynopsisPostingDateStr")), dead=day(f.get("estApplicationResponseDateStr")), award=day(f.get("estAwardDateStr")), post=day(f.get("postingDateStr")), money=f.get("estimatedFunding"), n=f.get("numberOfAwards"), instr=f["instr"], act=f["act"], elig=f["elig"], chars=f["chars"])
            if k not in V or q["at"] < V[k]["at"]: V[k] = q
        if s and day(s.get("postingDateStr")): S.append((s.get("version") or 99, day(s["postingDateStr"])))
    if not V: return None
    v = [V[k] for k in sorted(V)]; return dict(key=r["key"], ag=r["ag"] or "?", top=(r["top"] or (r["ag"] or "?").split("-")[0]), cfda=[c for c in r["cfda"] if c], title=r["title"] or "", v=v, open=min(S)[1] if S else None, gaps=sorted(V) != list(range(1, len(V) + 1)))


def num(x):
    try: return math.log10(max(1.0, float(str(x).replace(",", ""))))
    except (TypeError, ValueError): return np.nan


def snaps(F, years, today):
    """one row per forecast and quarter start on which it was still only a forecast; only what was saved before that day"""
    Q = [dt.date(y, m, 1) for y in years for m in (1, 4, 7, 10)]; X = []
    for f in F:
        for q in Q:
            v = [x for x in f["v"] if x["at"] < q]
            if not v or (f["open"] and f["open"] < q): continue
            c = v[-1]; first = c["post"] or v[0]["at"]
            if q - max(first, v[0]["at"]) > 1500 * DAY: continue                    # forgotten entries, years old
            E = [x["est"] for x in v if x["est"]]; o = f["open"]; g = (o - q).days if o else 9999
            X.append(dict(key=f["key"], q=q, ag=f["ag"], top=f["top"], cfda=f["cfda"][0] if f["cfda"] else "", title=f["title"], est=c["est"], d=(c["est"] - q).days if c["est"] else None, nv=len(v), moves=sum(a != b for a, b in zip(E, E[1:])), slip=(E[-1] - E[0]).days if len(E) > 1 else 0, age=(q - first).days, quiet=(q - c["at"]).days, window=(c["dead"] - c["est"]).days if c["dead"] and c["est"] else np.nan, award=(c["award"] - c["est"]).days if c["award"] and c["est"] else np.nan, money=num(c["money"]), n=num(c["n"]), coop="CA" in c["instr"], health="HL" in c["act"], elig=c["elig"], chars=math.log10(1 + c["chars"]), first=c["est"].day == 1 if c["est"] else False, month=(c["est"] or q).month, gap=g, known=today, late=(o - c["est"]).days if o and c["est"] else None))
    return X


def outcome(x, h): return x["gap"] <= h


def ontime(x): return x["gap"] <= x["d"] + SLACK


def settled(x, asof, h): return x["q"] + h * DAY < asof                              # the answer was known before the test year began


def rates(T, key, y, prior, k=20):
    a, n = {}, {}
    for x, t in zip(T, y): a[x[key]] = a.get(x[key], 0) + t; n[x[key]] = n.get(x[key], 0) + 1
    return lambda v: (a.get(v, 0) + k * prior) / (n.get(v, 0) + k)


def matrix(X, T, y):
    m = float(np.mean(y)); top, ag, cf = rates(T, "top", y, m), rates(T, "ag", y, m), rates(T, "cfda", y, m, 8); own = {}
    for x, t in zip(T, y): own.setdefault(x["key"], []).append(t)
    A = []
    for x in X:
        d = x["d"] if x["d"] is not None else np.nan
        A.append([d, x["nv"], x["moves"], x["slip"], x["age"], x["quiet"], x["window"], x["award"], x["money"], x["n"], x["coop"], x["health"], x["elig"], x["chars"], x["first"], x["month"], x["q"].month, x["q"].year in (2017, 2021, 2025), top(x["top"]), ag(x["ag"]), cf(x["cfda"])])
    return np.array(A, float)


def fold(T, y):
    """the agency rates inside the training rows come from other forecasts, so a row never sees its own answer"""
    A = np.empty((len(T), 21)); G = np.array([hash_(x["key"]) % 5 for x in T]); y = np.asarray(y, float)
    for g in range(5):
        i, o = np.where(G == g)[0], np.where(G != g)[0]; A[i] = matrix([T[k] for k in i], [T[k] for k in o], y[o])
    return A


def hash_(s): import zlib; return zlib.crc32(str(s).encode())


def model(T, y, X):
    from sklearn.ensemble import HistGradientBoostingClassifier as G
    A, B = fold(T, y), matrix(X, T, y); return np.mean([G(max_iter=160, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=40, l2_regularization=5, max_features=.5, random_state=s).fit(A, y).predict_proba(B)[:, 1] for s in range(3)], 0)


def bydate(T, y, X, k=60):
    """what the agency's date alone is worth: the share among the sixty earlier forecasts whose date was equally far away"""
    d = np.array([x["d"] for x in T], float); o = np.argsort(d); d, z = d[o], np.asarray(y, float)[o]; k = min(k, len(d)); P = []
    for x in X: i = np.searchsorted(d, x["d"]); a = max(0, min(len(d) - k, i - k // 2)); P.append(z[a:a + k].mean())
    return np.array(P)


def test(S, years):
    """walk forward; every year learns only from answers known before it"""
    out = []
    for Y in years:
        asof = dt.date(Y, 1, 1); X = [x for x in S if x["q"].year == Y and x["d"] is not None]
        for h in H:
            T = [x for x in S if x["d"] is not None and settled(x, asof, h)]; y = [outcome(x, h) for x in T]; t = np.array([outcome(x, h) for x in X], float); m = float(np.mean(y))
            word = np.array([x["d"] <= h for x in X], float); date = bydate(T, y, X); r = rates(T, "ag", y, m); ag = np.array([r(x["ag"]) for x in X]); us = model(T, y, X)
            for x, p in zip(X, us): x[f"p{h}"] = float(p)
            out.append(dict(year=Y, h=h, n=len(X), train=len(T), happened=t.mean(), us=np.mean((us - t) ** 2), word=np.mean((word - t) ** 2), date=np.mean((date - t) ** 2), agency=np.mean((ag - t) ** 2)))
        T = [x for x in S if x["d"] is not None and x["d"] >= 0 and x["q"] + (x["d"] + SLACK) * DAY < asof]; X = [x for x in X if x["d"] >= 0]; us = model(T, [ontime(x) for x in T], X)
        for x, p in zip(X, us): x["pt"] = float(p)
        a = b = n = 0
        for q in sorted({x["q"] for x in X}):
            Z = [x for x in X if x["q"] == q]; a += sum(ontime(x) for x in sorted(Z, key=lambda x: -x["pt"])[:100]); b += sum(ontime(x) for x in sorted(Z, key=lambda x: x["d"])[:100]); n += min(100, len(Z))
        out.append(dict(year=Y, sure=a / n, soon=b / n, all=np.mean([ontime(x) for x in X]), n=n))
    return out


def counts(S):
    """claims 1 and 2, and the usual delay"""
    X = [x for x in S if x["d"] is not None and x["d"] >= 0]; Y = {}
    for x in X: Y.setdefault(x["q"].year, []).append(x)
    for y, L in sorted(Y.items()):
        l = sorted(x["late"] if x["late"] is not None else 9999 for x in L); print(y, "snapshots", len(L), "forecasts", len({x["key"] for x in L}), "| on time %.0f%%" % (100 * np.mean([ontime(x) for x in L])), "| never within a year of the date %.0f%%" % (100 * np.mean([x["gap"] > x["d"] + 365 for x in L])), "| middle delay", l[len(l) // 2], "days, a quarter over", l[3 * len(l) // 4], "| overdue snapshots", sum(x["q"].year == y and x["d"] is not None and x["d"] < 0 for x in S), "without a date", sum(x["q"].year == y and x["d"] is None for x in S))


def show(out):
    for o in out: print(" ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in o.items()))


def practice(year=None):
    today = dt.date(2024, 1, 1); F = forecasts(); print("forecasts", len(F), "with a gap in the versions", sum(f["gaps"] for f in F))
    for f in F:                                                                      # nothing after 2023 may be seen in the practice years
        if f["open"] and f["open"] >= today: f["open"] = None
    S = snaps(F, range(2016, 2023), today)
    if year == "counts": return counts(S)
    show(test(S, [int(year)] if year else range(2019, 2023)))


def exam():
    done = R / "EXAM.json"
    if done.exists(): sys.exit("the exam was opened already: " + str(done))
    if subprocess.run(["git", "log", "-1", "--format=%h", "--", str(R / "CLAIMS.json")], capture_output=True, text=True).stdout.strip() == "" or subprocess.run(["git", "status", "--porcelain", "--", str(R / "CLAIMS.json"), "augur/grantopen.py"], capture_output=True, text=True).stdout.strip(): sys.exit("commit the claims and this file first")
    F = forecasts(); S = snaps(F, range(2016, 2026), dt.date(2026, 12, 25)); S = [x for x in S if x["q"] <= dt.date(2025, 10, 1)]; counts(S); out = test(S, range(2023, 2026)); show(out); done.write_text(json.dumps(out, indent=1, default=float), encoding="utf8")


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
