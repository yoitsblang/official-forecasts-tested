"""F319: "Power back by 6 PM." Is it? PG&E's outage map, copied every ten minutes by github.com/simonw. Plan: research/poweron/PLAN.md
python -m augur.poweron read old|new      every version of the list -> one row per outage and state (what the map said, from when to when)"""
import json, subprocess, sys, time
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "pge"; FILE = {"old": "pge-outages.json", "new": "outages.json"}
num = lambda v: int(v) if v not in (None, "", "null") and str(v).lstrip("-").isdigit() else None
OLD = lambda o: (str(o["outageNumber"]), num(o.get("outageStartTime")), num(o.get("currentEtor")), num(o.get("autoEtor")), num(o.get("crewEta")), o.get("crewCurrentStatus") or "", o.get("cause") or "", num(o.get("estCustAffected")), o.get("latitude"), o.get("longitude"), o.get("regionName") or "", o.get("hazardFlag") or "")
ms = lambda v: int(v) // 1000 if str(v).isdigit() else None          # a few copies of February 2024 hold text dates: left out
NEW = lambda o: (str(o.get("OUTAGE_ID") or o.get("F_OUTAGE_ID")), ms(o.get("OUTAGE_START")), ms(o.get("CURRENT_ETOR")), ms(o.get("AUTO_ETOR")), ms(o.get("CREW_ETA")), o.get("CREW_CURRENT_STATUS") or "", o.get("OUTAGE_CAUSE") or "", o.get("EST_CUSTOMERS"), o.get("OUTAGE_LATITUDE"), o.get("OUTAGE_LONGITUDE"), o.get("CITY") or "", o.get("OUTAGE_EXTENT") or "")
COLS = ["id", "start", "etor", "auto", "eta", "status", "cause", "cust", "lat", "lon", "place", "flag"]


def versions(which):
    r = subprocess.run(["git", "-C", str(D / f"{which}.git"), "log", "--reverse", "--format=%ct %H", "--", FILE[which]], capture_output=True, text=True).stdout.split("\n"); return [(int(a), h) for a, h in (x.split() for x in r if x)]


def read(which):
    """states: a new row whenever anything the map says about an outage changes, or when it comes back after being away"""
    V = versions(which); f = OLD if which == "old" else NEW; p = subprocess.Popen(["git", "-C", str(D / f"{which}.git"), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE); live, rows, copies, t0, bad = {}, [], [], time.time(), 0
    for k, (t, h) in enumerate(V):
        p.stdin.write(f"{h}:{FILE[which]}\n".encode()); p.stdin.flush(); head = p.stdout.readline().split()
        if head[-1] == b"missing": bad += 1; continue
        b = p.stdout.read(int(head[2])); p.stdout.read(1)
        try: L = json.loads(b)
        except ValueError: bad += 1; continue
        if not isinstance(L, list): bad += 1; continue
        now = {}
        for o in L: s = f(o); now[s[0]] = s
        copies.append((t, len(now)))
        for i, s in now.items():
            q = live.get(i)
            if q is None or q[2] != s: q and rows.append((*q[2], q[0], q[1], t, 1)); live[i] = [t, t, s]          # q = first seen, last seen, state; last field: 1 = changed, 0 = gone
            else: q[1] = t
        for i in [i for i in live if i not in now]: q = live.pop(i); rows.append((*q[2], q[0], q[1], t, 0))
        if k % 10000 == 0: print(k, len(rows), round(time.time() - t0), "s", flush=True)
    rows += [(*q[2], q[0], q[1], None, 2) for q in live.values()]; p.stdin.close()                                        # 2 = still there at the end
    x = pd.DataFrame(rows, columns=COLS + ["seen", "last", "next", "end"])
    for c in ("lat", "lon", "cust"): x[c] = pd.to_numeric(x[c], errors="coerce")
    x.to_parquet(D / f"{which}_states.parquet"); pd.DataFrame(copies, columns=["t", "n"]).to_parquet(D / f"{which}_copies.parquet"); print(which, "copies", len(copies), "unreadable", bad, "states", len(x), "outages", x.id.nunique(), round(time.time() - t0), "s")


SHORT = {"assessing the cause": "unknown", "investigating": "looking", "equipment": "equipment", "extreme weather": "shutoff", "scheduled": "planned", "emergency": "emergency", "the weather": "weather", "hit a pole": "car", "vegetation": "trees", "a fire": "fire"}
short = lambda c: next((v for k, v in SHORT.items() if k in c), "other" if c else "none")


def cases(which="old", first="2019-06-11", last="2020-12-31", ahead=30):
    """one row per outage first seen in the period: first promise at least `ahead` minutes away, and when it was over (between lo and hi). Times in UTC seconds"""
    lo, hi = (int(pd.Timestamp(d, tz="America/Los_Angeles").timestamp()) for d in (first, str(pd.Timestamp(last) + pd.Timedelta(days=1))[:10])); x = pd.read_parquet(D / f"{which}_states.parquet").sort_values(["id", "seen"], kind="stable"); born = x.groupby("id").seen.transform("min"); x = x[(born >= lo) & (born < hi)]
    z = x.groupby("id").agg(born=("seen", "min"), start=("start", "first"), lo=("last", "last"), hi=("next", "last"), end=("end", "last"), away=("end", lambda e: int((e == 0).sum()) - 1), maxcust=("cust", "max"), lat=("lat", "last"), lon=("lon", "last"), causes=("cause", lambda c: "|".join(dict.fromkeys(map(short, c)))))
    p = x[x.etor.notna() & (x.etor - x.seen >= ahead * 60)].drop_duplicates("id").set_index("id"); z = z.join(p[["seen", "etor", "auto", "status", "cause", "cust", "flag", "place"]].rename(columns={"seen": "t0"})); e = x[x.etor.notna()]; z["values"] = e.groupby("id").etor.nunique(); z["finaletor"] = e.groupby("id").etor.last(); z["cause"] = z.cause.fillna("").map(short); z["known"] = (z.end == 0) & (z.hi - z.lo <= 7200)
    return z.reset_index()


def link(z):
    """an outage that leaves the list while a new number starts within 300 m (from 40 minutes before to 60 after) goes on under that number: it is over when the last of them is"""
    from sklearn.neighbors import BallTree
    z = z.reset_index(drop=True); ok = np.flatnonzero(z.lat.notna() & z.lon.notna()); P = np.radians(z.loc[ok, ["lat", "lon"]].values); Q = BallTree(P, metric="haversine").query_radius(P, r=.3 / 6371); born, lo, hi = z.born.values, z.lo.values, np.where(z.known, z.hi, np.nan); nxt = {}
    for i, q in zip(ok, Q):
        if len(q) == 1: continue
        k = ok[q]; k = k[(born[k] >= lo[i] - 2400) & (born[k] <= z.hi.values[i] + 3600) & (k != i) & (born[k] > born[i])]
        if len(k): nxt[i] = k
    L, H = lo.astype(float), hi.astype(float); parts = np.zeros(len(z), int)
    for i in sorted(nxt, key=lambda i: -born[i]):                       # newest first, so a chain is followed to its end
        k = nxt[i]; parts[i] = len(k); j = k[np.nanargmax(H[k])] if np.isfinite(H[k]).any() else k[0]
        if not np.isfinite(H[k]).all(): H[i] = np.nan
        elif H[j] > H[i]: L[i], H[i] = L[j], H[j]
    return z.assign(lo1=z.lo, hi1=z.hi, lo=L, hi=H, parts=parts, known=np.isfinite(H))


def main(z):
    """the outages of the main table: seen within an hour of the start, promise given, end known, neither planned nor a safety shutoff"""
    return z[z.t0.notna() & z.known & ((z.born - z.start).between(-600, 3600)) & ~z.causes.str.contains("planned|shutoff")]


def table(z, by=None):
    """kept: over by the promised time, counted with the middle of the two copies; bounds with the later and the earlier one"""
    z = z.assign(over=(z.lo + z.hi) / 2); z["miss"] = (z.over - z.etor) / 3600; z["ahead"] = (z.etor - z.t0) / 3600; rows = []
    for k, g in ([("all", z)] if by is None else z.groupby(by)):
        m = g.miss; late = g[m > 0]; rows.append(dict(k=k, n=len(g), ahead=g.ahead.median(), kept=(m <= 0).mean(), sure=(g.hi <= g.etor).mean(), atmost=(g.lo <= g.etor).mean(), close=(m.abs() <= 1).mean(), early2=(m < -2).mean(), late2=(m > 2).mean(), late12=(m > 12).mean(), midlate=late.miss.median(), out=((g.over - g.start) / 3600).median(), moved=(g["values"] > 1).mean()))
    return pd.DataFrame(rows).round(3)


def moves(m, which="old", ahead=30):
    """every time shown for the outages m that was at least `ahead` minutes away when it first appeared: n = first, second, ... time"""
    x = pd.read_parquet(D / f"{which}_states.parquet", columns=["id", "seen", "etor"]); x = x[x.id.isin(set(m.id)) & x.etor.notna()].sort_values(["id", "seen"]); x = x[x.etor != x.groupby("id").etor.shift()]; x = x[x.etor - x.seen >= ahead * 60].copy(); x["n"] = x.groupby("id").cumcount() + 1; x["before"] = x.groupby("id").etor.shift()
    return x.merge(m[["id", "lo", "hi", "start", "cust", "cause"]], on="id").rename(columns={"seen": "t0"})


HOURS = (1, 2, 3, 4, 6, 8, 12, 24)
X = ["ahead", "sinceborn", "cust", "hour", "dow", "month", "cause", "auto", "autodiff", "hazard", "lat", "lon", "open", "openplace", "new3", "keptday", "keptplace", "midday", "status"]


def features(m, every):
    """what the map showed at the moment of the first promise. m = outages to forecast, every = all outages of the archive (their ends count only once they had happened)"""
    f = pd.DataFrame(index=m.index); t = m.t0.values; loc = pd.to_datetime(m.t0, unit="s", utc=True).dt.tz_convert("America/Los_Angeles")
    f["ahead"], f["sinceborn"], f["cust"], f["hour"], f["dow"], f["month"] = (m.etor - m.t0) / 3600, (m.t0 - m.start) / 3600, np.log1p(m.cust), loc.dt.hour + loc.dt.minute / 60, loc.dt.dayofweek, loc.dt.month
    f["cause"] = pd.Categorical(m.cause, sorted(set(SHORT.values()) | {"other", "none"})).codes; f["auto"] = m["auto"].notna().astype(int); f["autodiff"] = ((m.etor - m["auto"]) / 3600).clip(-48, 48); f["hazard"] = (m.flag.astype(str) == "1").astype(int); f["lat"], f["lon"] = m.lat, m.lon; f["status"] = m.status.fillna("").map(lambda s: 0 if "assigned" in s else 1 if "en route" in s else 2 if "assessing" in s else 3 if "repair" in s else 4).values
    e = every[every.hi1.notna()]; b, d = np.sort(e.born.values), np.sort(e.hi1.values); f["open"] = np.searchsorted(b, t, "right") - np.searchsorted(d, t, "right"); f["new3"] = np.searchsorted(b, t, "right") - np.searchsorted(b, t - 10800, "right")
    e = every[every.known & every.t0.notna()].copy(); e["set"] = np.maximum(e.hi, e.t0); e["ok"] = (e.hi <= e.etor).astype(float); e["dur"] = (e.hi - e.start) / 3600; e = e.sort_values("set"); s, c, u = e.set.values, np.r_[0, e.ok.cumsum()], np.r_[0, np.log1p(e.dur.clip(0, 240)).cumsum()]; i, j = np.searchsorted(s, t - 86400, "left"), np.searchsorted(s, t, "left"); n = j - i; f["keptday"] = (c[j] - c[i] + 7) / (n + 10); f["midday"] = (u[j] - u[i] + 10) / (n + 10)
    f["openplace"], f["keptplace"] = 0., np.nan; G = {k: (np.sort(g.born.values), np.sort(g.hi1.dropna().values)) for k, g in every.groupby("place")}; K = {k: (g.set.values, np.r_[0, g.ok.cumsum()]) for k, g in e.groupby("place")}
    for k, g in m.groupby("place"):
        r = m.index.get_indexer(g.index); q = t[r]
        if k in G: f.iloc[r, f.columns.get_loc("openplace")] = np.searchsorted(G[k][0], q, "right") - np.searchsorted(G[k][1], q, "right")
        if k in K: s, c = K[k]; j = np.searchsorted(s, q, "left"); i = np.searchsorted(s, q - 30 * 86400, "left"); f.iloc[r, f.columns.get_loc("keptplace")] = (c[j] - c[i] + 7) / (j - i + 10)
    return f[X]


def learn(F, y, seeds=1, rounds=250):
    import lightgbm as lgb
    P = dict(objective="binary", learning_rate=.05, num_leaves=31, min_data_in_leaf=150, feature_fraction=.7, bagging_fraction=.7, bagging_freq=1, num_threads=3, verbose=-1); return {h: [lgb.train(P | dict(seed=s), lgb.Dataset(F, (y <= h).astype(float), categorical_feature=["cause", "status"]), rounds) for s in range(seeds)] for h in HOURS}


def chances(M, F):
    p = np.column_stack([np.mean([b.predict(F, num_threads=3) for b in M[h]], axis=0) for h in HOURS]); return np.maximum.accumulate(p, axis=1)


def halfway(p):
    """the time by which the chance reaches one half (straight between the hours; at most 36)"""
    H = np.r_[0, HOURS]; q = np.column_stack([np.zeros(len(p)), p]); k = (q >= .5).argmax(1); no = q[:, -1] < .5; k = np.where(no, 1, k); r = np.arange(len(p)); a, b = q[r, k - 1], q[r, k]; return np.where(no, 36., H[k - 1] + (.5 - a) / np.maximum(b - a, 1e-6) * (H[k] - H[k - 1]))


def exam(part="tables"):
    """opened once: python -m augur.poweron exam tables|forecast"""
    H = Path("research/poweron"); out = H / f"EXAM_{part}.json"
    if out.exists(): sys.exit(f"{out} exists: the exam is opened once")
    f = D / "exam_linked.parquet"
    if not f.exists(): link(cases("old", "2021-01-01", "2022-04-20")).to_parquet(f)
    z = pd.read_parquet(f); m = main(z).reset_index(drop=True); b = m[m.cust > 1]; R = {}
    if part == "tables":
        m["big"] = np.where(m.cust >= 1000, "1000+", np.where(m.cust >= 100, "100-999", np.where(m.cust > 1, "2-99", "one"))); R = dict(all=table(m).to_dict("records"), many=table(b).to_dict("records"), size=table(m, "big").to_dict("records"), cause=table(b, "cause").to_dict("records"), month=table(b.assign(mon=pd.to_datetime(b.t0, unit="s").dt.strftime("%Y-%m")), "mon").to_dict("records"))
        a = z[z.t0.notna() & z.known]; R["planned"] = table(a[a.causes.str.contains("planned")]).to_dict("records"); o = (b.lo + b.hi) / 2; l = ((o - b.etor) / 3600)[o > b.etor]; R["later"] = {h: round(float((l <= h).mean()), 3) for h in HOURS}; w = ((o - b.t0) / (b.etor - b.t0) - 1)[o > b.etor]; R["waits"] = {h: round(float((w <= h).mean()), 3) for h in (.25, .5, 1, 2, 4)}
        v = moves(b); v["over"] = (v.lo + v.hi) / 2; v = v[v.t0 < v.over]; R["nth"] = {int(k): [len(g), round(float((g.over <= g.etor).mean()), 3)] for k, g in v.groupby(v.n.clip(upper=5))}; R["percustomer"] = round(float(np.average(o <= b.etor, weights=b.cust)), 3)
    else:
        q = main(pd.read_parquet(D / "practice_linked.parquet")).sort_values("t0").reset_index(drop=True); every = pd.concat([pd.read_parquet(D / "practice_linked.parquet"), z]).drop_duplicates("id", keep="last"); q = q[~q.id.isin(set(m.id))].reset_index(drop=True); A, B = features(q, every), features(m, every); y, u = ((q.lo + q.hi) / 2 - q.t0).values / 3600, ((m.lo + m.hi) / 2 - m.t0).values / 3600; M = learn(A, pd.Series(y)); p = chances(M, B); N = np.array(HOURS); Y, W = u[:, None] <= N, (B.ahead.values[:, None] <= N).astype(float)
        k = lambda F: F.cause * 10 + np.digitize(F.ahead, [2, 2.5, 3, 3.5, 4, 6, 12, 24]); G = pd.DataFrame((y[:, None] <= N).astype(float)).groupby(k(A).values).mean(); C = G.reindex(k(B).values).fillna(G.mean()).values; m.assign(y=u, **{f"p{h}": p[:, i] for i, h in enumerate(HOURS)}, **{f"c{h}": C[:, i] for i, h in enumerate(HOURS)}).to_parquet(D / "exam_p.parquet")
        for n, s in (("all", np.ones(len(u), bool)), ("many", m.cust.values > 1), ("100+", m.cust.values >= 100)):
            e = {c: float(((v[s] - Y[s]) ** 2).mean()) for c, v in dict(ours=p, company=W, table=C).items()}; h, t = halfway(p[s]), halfway(C[s]); R[n] = dict(n=int(s.sum()), **{c: round(v, 4) for c, v in e.items()}, gain=round(1 - e["ours"] / e["table"], 3), miss=[round(float(np.median(np.abs(v - u[s]))), 2) for v in (h, B.ahead.values[s], t)])
    out.write_text(json.dumps(R, indent=1, default=float), encoding="utf8"); print(json.dumps(R, default=float))


def newer():
    """February to April 2024, one customer: local times put right, first promise kept?"""
    x = pd.read_parquet(D / "new_states.parquet"); fix = lambda c: (pd.to_datetime(c, unit="s").dt.tz_localize("America/Los_Angeles", ambiguous=True, nonexistent="shift_forward").dt.tz_convert("UTC") - pd.Timestamp(0, tz="UTC")).dt.total_seconds()
    for c in ("start", "etor", "auto"): x[c] = fix(x[c])
    x.to_parquet(D / "fixed_states.parquet"); z = link(cases("fixed", "2024-02-04", "2024-04-30")); a = z[z.t0.notna() & z.known & (z.born - z.start).between(-600, 3600)]; return z, a


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
