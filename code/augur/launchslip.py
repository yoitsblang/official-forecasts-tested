"""F331: "launch set for Tuesday": does the rocket go on that day? (plan research/launchslip/PLAN.md; Claude, 2026-12-26). python -m augur.launchslip get | parse"""
from __future__ import annotations
import re, sys, time
from pathlib import Path
from .paths import DATA
import requests

D = DATA / "launch"; UA = {"User-Agent": "augur-research/0.5 (public research)"}


def get():
    """Archived copies of the public launch schedule: one request at a time with a pause (the archive turns away faster callers),
    spread over the years first, so that a part of the files is already a fair sample."""
    T = [l.split()[0] for l in (D / "list.txt").read_text().splitlines() if l.strip()]
    order = [t for s in (16, 8, 4, 2, 1) for i, t in enumerate(T) if i % s == 0 and (s == 16 or i % (2 * s))]
    s = requests.Session(); s.headers.update(UA); wait = 5; bad = 0
    for n, t in enumerate(order):
        f = D / "sfn" / f"{t}.html"
        if f.exists(): continue
        for k in range(4):
            try:
                r = s.get(f"https://web.archive.org/web/{t}id_/https://spaceflightnow.com/launch-schedule/", timeout=(15, 60)); why = r.status_code
                if r.ok and len(r.text) > 5000: f.write_text(r.text, encoding="utf8"); bad = 0; break
                if r.status_code == 404: break
            except requests.RequestException as e: why = type(e).__name__
            bad += 1; print(t, why, flush=True); time.sleep(min(600, 60 * (k + 1) + 30 * bad))
        if n % 25 == 0: print(time.strftime("%H:%M"), n, len(list((D / "sfn").glob("*.html"))), "of", len(T), flush=True)
        time.sleep(wait)
    print("done", len(list((D / "sfn").glob("*.html"))), "of", len(T))



# schedule name -> start of the launch log's rocket name (Gunter/GCAT spelling); None: too rare or named differently, counted as "not tied"
ROCKET = [("falcon heavy", "Falcon Heavy"), ("falcon 9", "Falcon 9"), ("soyuz 2-1v", "Soyuz-2-1V"), ("soyuz", "Soyuz"), ("atlas 5", "Atlas V"), ("ariane 5", "Ariane 5"), ("ariane 6", "Ariane 6"), ("proton", "Proton"), ("vega", "Vega"), ("delta 4", "Delta 4"), ("delta 2", "Delta 7"), ("pslv", "PSLV"), ("sslv", "SSLV"), ("antares", "Antares"), ("electron", "Electron"), ("h-2a", "H-IIA"), ("h-2b", "H-IIB"), ("h3", "H3"), ("rockot", "Rokot"), ("minotaur-c", "Minotaur-C"), ("minotaur 1", "Minotaur I"), ("minotaur 4", "Minotaur IV"), ("pegasus", "Pegasus"), ("dnepr", "Dnepr"), ("gslv mk.3", "GSLV Mk III|LVM3"), ("gslv mk. 3", "GSLV Mk III|LVM3"), ("lvm3", "GSLV Mk III|LVM3"), ("gslv", "GSLV Mk II"), ("vulcan", "Vulcan"), ("new glenn", "New Glenn"), ("launcherone", "LauncherOne"), ("super strypi", "Super Strypi"), ("epsilon", "Epsilon"), ("angara", "Angara"), ("starship", "Starship"), ("space launch system", "SLS|Space Launch System"), ("astra", "Astra|Rocket 3"), ("rocket 3", "Astra|Rocket 3"), ("alpha", "Firefly Alpha"), ("firefly alpha", "Firefly Alpha"), ("rs-1", "RS1|RS-1"), ("terran 1", "Terran"), ("zenit", "Zenit"), ("strela", "Strela"), ("ss-520", "SS-520"), ("kuaizhou", "Kuaizhou"), ("kslv", "Nuri"), ("nuri", "Nuri"), ("hyperbola", "Shuang Quxian")]
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}; LEADS = [(0, 1), (2, 3), (4, 7), (8, 14), (15, 30), (31, 60), (61, 120)]


def rocket(n):
    n = n.lower().strip()
    if n.startswith("long march"): x = n.replace("long march", "").strip(); return "Chang Zheng " + x.upper()
    return next((v for k, v in ROCKET if n.startswith(k)), None)


def launches():
    import pandas as pd
    S = {}
    for l in open(D / "launchlog.tsv", encoding="utf8"):
        if l[0] == "#" or l[:4] < "2014": continue
        r = l.split("\t"); t = re.match(r"(\d{4}) (\w{3}) +(\d+)(?: (\d\d)(\d\d))?", r[1])
        if t: S.setdefault(r[0].strip(), dict(tag=r[0].strip(), t=pd.Timestamp(int(t[1]), MON[t[2].lower()], int(t[3]), int(t[4] or 12), int(t[5] or 0)), lv=r[9].strip(), site=r[12].strip(), code=r[18].strip(), names=set()))["names"] |= {r[4].strip().lower(), r[5].strip().lower()}
    return pd.DataFrame(S.values()).sort_values("t").reset_index(drop=True)


def norm(m): return re.sub(r"[^a-z0-9]+", " ", m.lower()).strip()


def pages(a, b):
    """One row per page and mission. kind day: a calendar day is given; the listed day d (and d2 for "20/21")."""
    import html, pandas as pd
    L = []
    for f in sorted((D / "sfn").glob("*.html")):
        if not a <= f.name[:8] <= b: continue
        t = f.read_text(encoding="utf8", errors="replace"); at = pd.Timestamp(f.name[:8]); seen = set()
        for x, m, rest in re.findall(r'class="launchdate">(.*?)</span>\s*<span class="mission">(.*?)</span>(.*?)(?=class="datename"|$)', t, re.S):
            c = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub("<.*?>", " ", s))).strip()
            x, m, rest = c(x), c(m), c(rest); q = re.split(r"\s[^\w\s(&/+.-]\s", m, maxsplit=1); lv, name = q[0], q[1] if len(q) > 1 else ""; key = (rocket(lv), norm(name))
            if key in seen: continue
            seen.add(key); net = bool(re.match(r"NET\b", x)); z = re.sub(r"^NET\s*", "", x); g = re.match(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})(?:/(?:([A-Z][a-z]{2})[a-z]*\.? )?(\d{1,2}))?$", z); r = dict(page=at, listed=x, lv=lv, rocket=key[0], mission=name, key=key[1], net=net, scrubs=len(re.findall(r"[Ss]crubbed|[Dd]elayed from", rest)), time_known=bool(re.search(r"Launch (time|window|period):.{0,12}\d{4}", rest)), pos=len(seen))
            if g and g[1].lower() in MON:
                mo = MON[g[1].lower()]
                try:
                    d = pd.Timestamp(at.year, mo, int(g[2])); d = d + pd.DateOffset(years=1) if d < at - pd.Timedelta(days=20) else d; r["d"] = d - pd.DateOffset(years=1) if d > at + pd.Timedelta(days=345) else d
                    r["d2"] = r["d"] if not g[4] else pd.Timestamp(r["d"].year + (MON[g[3].lower()] < mo if g[3] else 0), MON[g[3].lower()] if g[3] else mo, int(g[4]))
                except ValueError: pass
            L.append(r)
    return pd.DataFrame(L)


def words_of(n): return {w for w in norm(n).split() if w not in ("flight", "test", "mission", "and", "the", "sat", "demo", "group", "grp", "v1", "v2", "5", "0") and (len(w) > 1 or w.isdigit())}


NUM = lambda x: set(re.findall(r"\d+", x)); PLAIN = lambda w: {z for z in w if not re.search(r"\d", z)}
ALIAS = {"glonass": "uragan", "express": "ekspress", "iss": "soyuz"}


def clash(a, b):
    """Two names with different numbers are two missions (Progress 62P and 63P); one number more is not (Galaxy 33, Galaxy 33 & 34)."""
    x, y = NUM(a), NUM(b); return bool(x - y and y - x)


def common(key, names):
    """Shared words of a schedule name and the log's names; a number alone does not count."""
    w = words_of(key); w |= {ALIAS[z] for z in w if z in ALIAS}; n = set().union(*[words_of(z) for z in names]); c = w & n; return len(c) if PLAIN(c) else 0


def split(P, L):
    """The same name again and again (Beidou, Glonass-M, a test flight): a new mission starts when a launch of that rocket fits the last listed day and the name comes back with a later day, or when it was off the page for five copies and 30 days."""
    import pandas as pd
    P = P.copy(); one = pd.Timedelta(days=1); days = sorted(P.page.unique()); at = {d: i for i, d in enumerate(days)}; new = P.key.copy()
    for (rk, key), g in P[P.rocket.notna()].groupby(["rocket", "key"], sort=False):
        g = g.sort_values("page"); X = L[L.lv.str.match("|".join(re.escape(z) for z in rk.split("|")))]; k = 0; b = None
        for r in g.itertuples():
            if b is not None:
                gone = at[r.page] - at[b.page] > 5 and (r.page - b.page).days > 30; flew = False
                if pd.notna(b.d) and (pd.isna(r.d) or (r.d - b.d).days > 10):
                    for x in X[(X.t >= b.page - one) & (X.t <= r.page + one)].itertuples(): flew |= common(key, x.names) > 0 and not (NUM(key) and clash(key, " ".join(x.names))) and abs((x.t.normalize() - b.d).days) <= 12
                if gone or flew: k += 1
            if k: new[r.Index] = f"{key} #{k + 1}"
            b = r
    P["key"] = new; return P


def renamed(P, L):
    """A name that disappears while another one of the same rocket appears in the next copy, with a shared word or the same listed day (and no launch of its own name in the log), is the same mission under a new name."""
    import pandas as pd
    P = P.copy(); days = sorted(P.page.unique()); nxt = dict(zip(days, days[1:])); P["name0"] = P.key; own = lambda rk, key: any(common(key, n) and not clash(key, " ".join(n)) for n in L.names[L.lv.str.match("|".join(re.escape(z) for z in rk.split("|")))])
    for _ in range(4):
        A = P.sort_values("page").groupby(["rocket", "key"]).agg(first=("page", "min"), last=("page", "max")).reset_index(); E = {(r.rocket, r.key, r.page): r for r in P.itertuples()}; F = {}
        for r in A.itertuples(): F.setdefault((r.rocket, r.first), []).append(r.key)
        to = {}
        for r in A.itertuples():
            if r.last not in nxt: continue
            a = E[(r.rocket, r.key, r.last)]; best = None
            for k in F.get((r.rocket, nxt[r.last]), []):
                b = E[(r.rocket, k, nxt[r.last])]; c = words_of(r.key) & words_of(k); w = len(c) if PLAIN(c) else 0; same = pd.notna(a.d) and a.d == b.d and a.d > nxt[r.last] and not own(r.rocket, r.key)
                if not clash(r.key, k) and (w or same): best = max(best or (0, ""), (w + 2 * same, k))
            if best and best[1] not in to.values(): to[(r.rocket, r.key)] = best[1]
        if not to: break
        P["key"] = [to.get((a, b), b) for a, b in zip(P.rocket, P.key)]
    return P.sort_values(["page", "pos"]).drop_duplicates(["page", "rocket", "key"])


def tie(P, L):
    """Each mission to its launch. A mission that leaves the page has flown between the last copy that shows it and the first one that does not
    (one day of slack), or was renamed. Among launches of that rocket in that gap: shared words of the name first, then nearest to the last listed day."""
    import pandas as pd
    days = sorted(P.page.unique()); nxt = dict(zip(days, days[1:] + [pd.Timestamp("2100-01-01")])); one = pd.Timedelta(days=1); C = []; M = []
    for (rk, key), g in P[P.rocket.notna()].groupby(["rocket", "key"], sort=False):
        key0 = key.split(" #")[0]; last = g.page.max(); e = g[g.page == last].iloc[0]; hi = nxt[last] + 2 * one; M.append(dict(rocket=rk, key=key, last=last, gap=(nxt[last] - last).days if nxt[last].year < 2100 else None))
        if nxt[last].year == 2100: continue
        X = L[(L.t >= last - 25 * one) & (L.t <= hi) & L.lv.str.match("|".join(re.escape(z) for z in rk.split("|")))]
        for x in X.itertuples():
            c = common(key0, x.names)
            if x.t < last - 2 * one and not (pd.notna(e.get("d")) and abs((x.t - e.d).days) <= 1 or c): continue      # still listed days after it flew
            if x.t < g.page.min() - 2 * one: continue
            far = abs((x.t - (e.d if pd.notna(e.get("d")) else last)).days); C.append((-c, far, len(M) - 1, x.Index))
    um, ul = {}, set()
    for sc, far, m, l in sorted(C):
        if m in um or l in ul: continue
        if sc == 0 and far > 4: continue
        um[m] = (l, -sc, far); ul.add(l)
    M = pd.DataFrame(M); M["launch"] = [um[i][0] if i in um else None for i in range(len(M))]; M["shared"] = [um[i][1] if i in um else None for i in range(len(M))]; M["far"] = [um[i][2] if i in um else None for i in range(len(M))]; return M


def cases(a, b):
    """One row per mission and lead group: did it go on the listed day? Known when the mission is tied to a launch, or when it still stood on the page two days after the listed day (then it did not go)."""
    import numpy as np, pandas as pd
    L = launches(); L = L[L.t < pd.Timestamp(b[:8]) + pd.Timedelta(days=1)].reset_index(drop=True); P = split(renamed(pages(a, b), L), L); M = tie(P, L).set_index(["rocket", "key"]); one = pd.Timedelta(days=1); Q = []
    for k, g in P[P.rocket.notna()].groupby(["rocket", "key"], sort=False):
        g = g.sort_values("page"); m = M.loc[k]; t = L.t[int(m.launch)] if pd.notna(m.launch) else None; g = g[g.d.notna()] if t is None else g[g.d.notna() & (g.page <= t.normalize())]; moved = []; old = None; since = None
        for r in g.itertuples():
            if old is not None and r.d != old: moved.append((r.page, (r.d - old).days))
            since = r.page if old is None or r.d != old else since; old = r.d; lead = (r.d - r.page).days
            if lead < 0: continue
            # "Jan. 8/9" is one moment: January 8 in America, 9 in UTC. A launch a day later (January 9 in America) is not on time (found by the blind count G161, 2026-12-26)
            went = next((1 for h in (0, -5, 12 if k[0] == "Electron" else 8 if re.match("Chang|H-|H3|Epsilon|SS-|PSLV|SSLV|GSLV|Nuri|Kuai|Shuang", k[0]) else 0) for z in [t + pd.Timedelta(hours=h)] if (z.normalize() == r.d if r.d == r.d2 or h < 0 else z.normalize() == r.d2)), 0) if t is not None else (0 if m["last"] >= r.d2 + 2 * one else None)
            Q.append(dict(rocket=k[0], key=k[1], page=r.page, d=r.d, lead=lead, went=went, late=(t.normalize() - r.d2).days if t is not None else np.nan, net=int(r.net), time=int(r.time_known), pos=r.pos, moves=len(moved), week=sum(1 for z in moved if (r.page - z[0]).days <= 7), held=(r.page - since).days, seen=(r.page - g.page.iloc[0]).days, known=t if t is not None else (r.d2 + 2 * one), starlink=int("starlink" in k[1]), crew=int(bool(re.search(r"\bcrew\b|soyuz ms|\bms \d|axiom|\bax \d", k[1])))))
    q = pd.DataFrame(Q); q["g"] = np.select([(q.lead >= a) & (q.lead <= b) for a, b in LEADS], range(len(LEADS)), -1); q = q[q.g >= 0]; mid = np.array([(a + b) / 2 for a, b in LEADS]); q["off"] = abs(q.lead - mid[q.g]); q = q.sort_values(["off", "page"]).drop_duplicates(["rocket", "key", "g"]).sort_values(["page", "pos"]).reset_index(drop=True); q["y"] = q.page.dt.year; return q, M


FAM = lambda s: s.where(~s.str.startswith("Chang"), "Chang Zheng").str.split("|").str[0]


def walk(q, years, C=.01, n=20):
    """Each year forecast from cases settled before it began: the share by lead, moved by the rocket's own record (learned without the mission's own rows),
    by a given time of day, "no earlier than", the place on the page and the launch day itself. The table is the share by lead alone."""
    import numpy as np, pandas as pd; from sklearn.linear_model import LogisticRegression
    O = []; q = q[q.went.notna()].copy(); q["went"] = q.went.astype(int)
    for y in years:
        tr, te = q[(q.known < pd.Timestamp(y, 1, 1)) & (q.page < pd.Timestamp(y, 1, 1))], q[q.y == y].copy()
        if not len(te): continue
        m = tr.groupby("g").went.agg(["sum", "size"]); base = (m["sum"] + 2) / (m["size"] + 4); lg = np.log(base / (1 - base)); z = tr.assign(f=FAM(tr.rocket), e=tr.went - tr.g.map(base)); f = z.groupby("f").e.agg(["sum", "size"]); own = z.groupby(["f", "key"]).e.agg(["sum", "size"]).reindex(pd.MultiIndex.from_frame(z[["f", "key"]]))
        ra = (f["sum"].reindex(z.f).values - own["sum"].values) / (f["size"].reindex(z.f).values - own["size"].values + n); rb = (f["sum"] / (f["size"] + n)).reindex(FAM(te.rocket)).fillna(0).values; X = lambda d, r: np.column_stack([r * 4, d.time, d.net, np.log1p(d.pos), (d.lead == 0) * 1]).astype(float); A, B = X(tr, ra), X(te, rb); mu, s = A.mean(0), A.std(0) + 1e-9
        L = LogisticRegression(C=C, max_iter=500).fit(np.c_[(A - mu) / s, lg[tr.g].values * 3], tr.went); te["ours"] = L.predict_proba(np.c_[(B - mu) / s, lg[te.g].values * 3])[:, 1]; te["table"] = base.reindex(te.g).values; walk.m = L; O.append(te)
    return pd.concat(O)


def report(q, o):
    """Shares by lead, the claims' numbers and the forecast against the table; ranges resample whole missions."""
    import numpy as np, pandas as pd
    k = q[q.went.notna()]; R = dict(cases=len(q), unknown=int(q.went.isna().sum()), missions=int(q.groupby(["rocket", "key"]).ngroups)); s = lambda d: [len(d), round(float(d.went.mean()), 3) if len(d) else None]; R["by_lead"] = {f"{a}-{b}": s(k[k.g == i]) for i, (a, b) in enumerate(LEADS)}; R["same_day"] = s(k[k.lead == 0]); R["day_before"] = s(k[k.lead == 1])
    R["starlink"] = {f"{a}-{b}": [s(k[(k.g == i) & (k.starlink == j)]) for j in (1, 0)] for i, (a, b) in enumerate(LEADS[:5])}; R["starlink_vs_other_falcon9"] = {f"{a}-{b}": [s(k[(k.g == i) & (k.starlink == j) & (k.rocket == "Falcon 9")]) for j in (1, 0)] for i, (a, b) in enumerate(LEADS[:5])}
    R["moved_last_week_1to7"] = [s(k[k.g.isin([1, 2]) & (k.week > 0)]), s(k[k.g.isin([1, 2]) & (k.week == 0) & (k.seen >= 7)])]; R["rocket_0to7"] = {a: s(b) for a, b in k[k.g <= 2].assign(f=FAM(k.rocket)).groupby("f") if len(b) >= 25}
    R["late"] = {f"{a}-{b}": dict(n=len(v), early=round(float((v < 0).mean()), 3), days=[int(z) for z in v[v > 0].quantile([.25, .5, .75, .9])], week_or_less=round(float((v <= 7).mean()), 3)) for i, (a, b) in enumerate(LEADS) for v in [k[(k.g == i) & (k.went == 0) & k.late.notna()].late] if len(v)}
    ll = lambda p, y: -(y * np.log(p) + (1 - y) * np.log(1 - p)); A, B = ll(o.table, o.went).values, ll(o.ours, o.went).values; ids = o.groupby(["rocket", "key"]).ngroup().values; I = [np.flatnonzero(ids == i) for i in range(ids.max() + 1)]; r = np.random.default_rng(31); G = [(lambda i: 100 * (1 - B[i].mean() / A[i].mean()))(np.concatenate([I[j] for j in r.integers(0, len(I), len(I))])) for _ in range(1500)]
    R["forecast"] = dict(n=len(o), less_error=round(float(100 * (1 - B.mean() / A.mean())), 2), range=np.percentile(G, [2.5, 97.5]).round(2).tolist(), by_year={int(y): round(float(100 * (1 - B[(o.y == y).values].mean() / A[(o.y == y).values].mean())), 1) for y in sorted(o.y.unique())}, bands=[[lo, hi, len(v), round(float(v.ours.mean()), 3), round(float(v.went.mean()), 3)] for lo, hi in ((0, .1), (.1, .25), (.25, .4), (.4, .55), (.55, .7), (.7, .85), (.85, 1)) for v in [o[(o.ours >= lo) & (o.ours < hi)]] if len(v)]); return R


def practice():
    import json
    q, M = cases("2014", "20221231~"); o = walk(q, range(2017, 2023)); R = report(q, o); f = Path("research/launchslip/practice.json"); f.write_bytes(json.dumps(R, indent=1).encode()); print(len(list((D / "sfn").glob("*.html"))), "pages loaded"); print("\n".join(f"{k}: {v}" for k, v in R.items())); print("weights", walk.m.coef_.round(2).tolist())


def exam():
    """Copies of 2023 to 2026, once. The older copies only teach."""
    import json, pandas as pd
    f = Path("research/launchslip/exam.json"); assert not f.exists() or "again" in sys.argv, "opened already"      # `again`: after the day-pair fix of December 26, first result kept in exam_first.json
    end = launches().t.max().normalize() - pd.Timedelta(days=1); q, M = cases("2014", end.strftime("%Y%m%d") + "~"); o = walk(q, range(2023, 2027)); R = dict(last_day=str(end.date()), **report(q[q.y >= 2023], o)); f.write_bytes(json.dumps(R, indent=1).encode()); q.to_parquet(D / "exam_cases.parquet"); o.to_parquet(D / "exam_forecast.parquet"); print("\n".join(f"{k}: {v}" for k, v in R.items()))


if __name__ == "__main__": globals()[sys.argv[1]]()
