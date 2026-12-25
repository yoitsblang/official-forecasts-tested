"""F320: do announced release dates of films and games hold? Old versions of Wikipedia's yearly lists. Plan: research/releasedates/PLAN.md
python -m augur.reldates get      versions of the lists at the start of each quarter, and the newest ones (at most 10 requests a minute)"""
import gzip, html, json, re, subprocess, sys, time, unicodedata, urllib.parse
from datetime import date
from pathlib import Path
from .paths import DATA

D = DATA / "reldates"; PAGES = [f"List of American films of {y}" for y in range(2012, 2029)] + [f"{y} in video games" for y in range(2012, 2029)] + [f"{y} in film" for y in range(2012, 2029)]          # the film dates of 2014 to 2018 stood in "YYYY in film" until the lists were split
year = lambda p: int(p[-4:]) if p[-1].isdigit() else int(p[:4])
API = "https://en.wikipedia.org/w/api.php?"; UA = "Mozilla/5.0 (compatible; research-script)"; last = [0.]


def ask(**k):
    for n in range(5):
        time.sleep(max(0, last[0] + 6.2 - time.time())); last[0] = time.time(); r = subprocess.run(["curl", "-s", "-m", "90", "--compressed", "-A", UA, API + urllib.parse.urlencode(k | dict(format="json", formatversion=2, maxlag=5))], capture_output=True).stdout
        try: j = json.loads(r.decode("utf8")); j["query"]; return j
        except (ValueError, KeyError): print("again", k.get("titles") or "", r[:120], flush=True); time.sleep(30 * (n + 1))
    sys.exit("Wikipedia does not answer")


def get():
    D.mkdir(parents=True, exist_ok=True); f = D / "versions.json"; V = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
    for p in PAGES:
        y = year(p)
        if p in V: continue
        out, more = [], {}                                                   # every version with its time, 500 at once, from two years before to the end of the year
        while True:
            j = ask(action="query", prop="revisions", titles=p, rvprop="ids|timestamp|size", rvlimit=500, rvdir="newer", rvstart=f"{y - 2}-01-01T00:00:00Z", rvend=f"{y + 1}-01-02T00:00:00Z", redirects=1, **more); g = j["query"]["pages"][0]; out += [(r["revid"], r["timestamp"], r.get("size", 0)) for r in g.get("revisions", [])]
            if "continue" not in j: break
            more = {"rvcontinue": j["continue"]["rvcontinue"]}
        V[p] = out; f.write_text(json.dumps(V), encoding="utf8"); print(p, len(out), flush=True)
    need = {}
    for p, R in V.items():
        y = year(p)
        for d in [date(a, m, 1).isoformat() for a in range(y - 2, y + 1) for m in (1, 4, 7, 10)] + ["2026-12-25"]:
            old = [r for r in R if r[1][:10] < d]
            if old and (d <= f"{y}-12-31"): need.setdefault(old[-1][0], []).append((p, d))
    (D / "need.json").write_text(json.dumps(need), encoding="utf8"); todo = [i for i in need if not (D / f"r{i}.gz").exists()]; print(len(need), "versions,", len(todo), "to fetch", flush=True)
    for a in range(0, len(todo), 10):
        j = ask(action="query", prop="revisions", revids="|".join(map(str, todo[a:a + 10])), rvprop="ids|timestamp|content", rvslots="main")
        for g in j["query"]["pages"]:
            for r in g.get("revisions", []): (D / f"r{r['revid']}.gz").write_bytes(gzip.compress(r["slots"]["main"]["content"].encode()))
    for a in range(0, len(PAGES), 10):
        j = ask(action="query", prop="revisions", titles="|".join(PAGES[a:a + 10]), rvprop="ids|timestamp|content", rvslots="main", redirects=1)
        for g in j["query"]["pages"]:
            for r in g.get("revisions", []): (D / f"now_{g['title'].replace(' ', '_')}.gz").write_bytes(gzip.compress(r["slots"]["main"]["content"].encode()))
    print("done", len(list(D.glob("r*.gz"))), len(list(D.glob("now_*.gz"))))


MON = {m: i + 1 for i, m in enumerate("JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER".split())}; OPEN = re.compile(r"^(TBA|TBD|T\W?B\W?A\W?|UNKNOWN|UNSCHEDULED|\?+|Q[1-4]|SPRING|SUMMER|FALL|AUTUMN|WINTER|EARLY|LATE|HOLIDAY).{0,12}$")


def plain(t):
    """the visible words of a piece of wiki text"""
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S); t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", t, flags=re.S | re.I); t = re.sub(r"<br ?/?>", "", t, flags=re.I)
    t = re.sub(r"\{\{dts\|(?:format=\w+\|)?(\d{4})\|(\d{1,2})\|(\d{1,2})[^}]*\}\}", lambda m: f"{list(MON)[int(m[2]) - 1]} {m[3]}", t, flags=re.I); t = re.sub(r"\{\{dts\|(?:format=\w+\|)?(?:\d{4}\|)?([A-Za-z]+)\|(\d{1,2})[^}]*\}\}", r"\1 \2", t, flags=re.I); t = re.sub(r"\{\{dts\|(?:format=\w+\|)?([^}|]*)[^}]*\}\}", r"\1", t, flags=re.I)
    for _ in range(4): t = re.sub(r"\{\{(?:nowrap|small|sort|nobr|vert(?:ical)? ?text|abbr)\|(?:[^{}|]*\|)?([^{}|]*)[^{}]*\}\}", r"\1", t, flags=re.I); t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", t); t = re.sub(r"\[https?:\S+ ?([^\]]*)\]", r"\1", t); return html.unescape(re.sub(r"<[^>]+>|'{2,}", "", t)).replace("\xa0", " ").strip()


def key(name): return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", re.sub(r"\s*\((?:[^)]*\b(?:film|video game|game|movie)\b[^)]*|\d{4})\)$", "", name)).encode("ascii", "ignore").decode().lower().replace("&", "and"))


def titles(w, year):
    """(month, day, key, shown title, other cells) of every dated line in the tables of a list"""
    out, w = [], re.sub(r"<!--.*?-->", "", w, flags=re.S)
    for tab in re.split(r"\n(?=\{\|)", w)[1:]:
        tab = tab.split("\n|}")[0]; mon = day = None
        if re.search(r"ceremony|\bawards?\b|\bhost", "\n".join(tab.split("\n|-")[:2]), re.I): continue          # tables of prizes, not of films
        for row in re.split(r"\n\|-[^\n]*", tab)[1:]:
            C = [c for c in re.split(r"\n\s*[|!]|(?<=[^\n])(?:\|\||!!)", "\n" + row.strip("\n")) if c.strip()]; got = None; rest = []
            for c in C:
                body = re.sub(r"^(?:[^|\[\]{}]*(?:=|scope|style)[^|\[\]{}]*\|)+", "", c) if "|" in c else c; t = plain(body); T = re.sub(r"\s+", "", t).upper()
                if got is None:
                    if T in MON: mon, day = MON[T], None; continue
                    m = re.fullmatch(r"(" + "|".join(MON) + r")(\d{1,2})(?:,?\d{4})?", T)
                    if m: mon, day = MON[m[1]], int(m[2]); continue
                    if re.fullmatch(r"\d{1,2}", T) and 1 <= int(T) <= 31 and not re.search(r"\[\[|(?<!')''(?!')", body): day = int(T); continue
                    if OPEN.match(t.upper().strip()) and not re.search(r"\[\[|''", body): day = None; continue
                    if re.search(r"''|\[\[", body):
                        l = re.search(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]", body); got = (l[1].strip() if l else t.lstrip("| "), t, bool(l)); continue
                else: rest.append(t)
            if got and got[1] and mon: out.append((mon, day, key(got[0]), got[1].lstrip("| ")[:80], " / ".join(rest)[:200], got[0] if got[2] else ""))
    return out


def snapshots():
    """one row per title, list and snapshot: kind, list year, snapshot day, promised day (or none)"""
    import pandas as pd
    need = json.loads((D / "need.json").read_text(encoding="utf8")); R = []
    for rev, uses in need.items():
        f = D / f"r{rev}.gz"
        if not f.exists(): continue
        w = gzip.decompress(f.read_bytes()).decode("utf8")
        for p, d in uses:
            y = year(p); T = titles(w, y); R += [dict(kind="game" if "games" in p else "film", page=p, year=y, snap=d, month=m, day=a, key=k, title=t, rest=r, link=l) for m, a, k, t, r, l in T]
    x = pd.DataFrame(R); x["due"] = pd.to_datetime(dict(year=x.year, month=x.month, day=x.day), errors="coerce"); us = x.page.str.startswith("List of American"); n = x[us & x.due.notna()].groupby(["year", "snap"]).size(); full = set(n[n >= 15].index); return x[~(x.page.str.endswith("in film") & pd.Series([k in full for k in zip(x.year, x.snap)], index=x.index))]          # the list of American films where it exists, else "YYYY in film"


def ends():
    """each list as it stood at the end of its year: older game lists were shortened later"""
    V = json.loads((D / "versions.json").read_text(encoding="utf8")); last_ = {p: R[-1][0] for p, R in V.items() if R and year(p) <= 2025}; todo = [i for i in dict.fromkeys(last_.values()) if not (D / f"r{i}.gz").exists()]
    for a in range(0, len(todo), 10):
        for g in ask(action="query", prop="revisions", revids="|".join(map(str, todo[a:a + 10])), rvprop="ids|timestamp|content", rvslots="main")["query"]["pages"]:
            for r in g.get("revisions", []): (D / f"r{r['revid']}.gz").write_bytes(gzip.compress(r["slots"]["main"]["content"].encode()))
    (D / "ends.json").write_text(json.dumps(last_), encoding="utf8"); print(len(last_), "ends")


def gamelists():
    """since 2026 the dated games stand in "List of video games released in YYYY" """
    P = [f"List of video games released in {y}" for y in range(2012, 2029)]
    for a in range(0, len(P), 10):
        for g in ask(action="query", prop="revisions", titles="|".join(P[a:a + 10]), rvprop="ids|timestamp|content", rvslots="main", redirects=1)["query"]["pages"]:
            print(g["title"], "missing" if g.get("missing") else len(g["revisions"][0]["slots"]["main"]["content"]), flush=True)
            for r in g.get("revisions", []): (D / f"now_{g['title'].replace(' ', '_')}.gz").write_bytes(gzip.compress(r["slots"]["main"]["content"].encode()))


def newest(end=False):
    """every dated line of the newest lists (end: of the lists at the end of their year): kind, key, day"""
    import pandas as pd
    R = []
    if end:
        for p, i in json.loads((D / "ends.json").read_text(encoding="utf8")).items(): y = year(p); R += [dict(kind="game" if "games" in p else "film", year=y, month=m, day=a, key=k, title=t, shown=key(t), rest=r, link=l) for m, a, k, t, r, l in titles(gzip.decompress((D / f"r{i}.gz").read_bytes()).decode("utf8"), y)]
        x = pd.DataFrame(R); x["due"] = pd.to_datetime(dict(year=x.year, month=x.month, day=x.day), errors="coerce"); return x
    for f in D.glob("now_*.gz"):
        p = f.stem.replace("_", " ")[4:]
        if not re.search(r"\d{4}", p) or not p.startswith("List of American") and "games" not in p: continue
        y = year(p); R += [dict(kind="game" if "games" in p else "film", year=y, month=m, day=a, key=k, title=t, shown=key(t), rest=r, link=l) for m, a, k, t, r, l in titles(gzip.decompress(f.read_bytes()).decode("utf8"), y)]
    x = pd.DataFrame(R); x["due"] = pd.to_datetime(dict(year=x.year, month=x.month, day=x.day), errors="coerce"); return x


def promises():
    """one row per title and snapshot with a promised day ahead, and what became of it"""
    import numpy as np, pandas as pd
    X = snapshots(); X["snap"] = pd.to_datetime(X.snap); X["shown"] = X.title.map(key); N = newest().dropna(subset=["due"]); N["src"] = 0; Z = newest(True).dropna(subset=["due"]); N = pd.concat([N, Z.assign(src=1)], ignore_index=True); many = pd.concat([X[["key", "shown"]], N[["key", "shown"]]]).drop_duplicates().groupby("key").size(); many = set(many[many >= 4].index)          # a link to a series or a studio is not a title
    for q in (X, N): q["key"] = q.key.where(~q.key.isin(many) & (q.key != ""), q.shown)
    f = D / "redirects.json"; G = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}; to = X.link.map(G).fillna(""); X["now"] = to.map(key).where(~to.map(key).isin(many), "")
    X = X[X.key != ""]; T = X[X.due.notna() & (X.due > X.snap)].sort_values("due").drop_duplicates(["kind", "snap", "key"]).copy()          # the first day still ahead counts
    days = {}
    for c in ("shown", "key"):
        for (k, t, o), g in N.groupby(["kind", c, "src"]).due: days[c, k, t, o] = np.sort(g.unique())
    def real(k, a, b, n, snap, due):
        """the first listed day from the snapshot on: by the linked article in the newest lists, by its name there, then the same in the lists at the end of their year"""
        for o in (0, 1):
            for c, t in (("key", a), ("key", n), ("shown", b), ("shown", a), ("shown", n)):
                d = days.get((c, k, t, o))
                if d is not None and (d >= np.datetime64(snap)).any(): return d[d >= np.datetime64(snap)][0]
        return pd.NaT
    T["real"] = pd.to_datetime([real(*r) for r in zip(T.kind, T.key, T.shown, T.now, T.snap, T.due)]); T["ahead"] = (T.due - T.snap).dt.days; T["slip"] = (T.real - T.due).dt.days
    T["what"] = np.select([T.slip == 0, T.slip.abs() <= 7, T.slip > 7, T.slip < -7], ["held", "near", "slipped", "earlier"], "gone"); T["near"] = T.what.isin(["held", "near"])
    T = T[T.snap <= "2026-12-25"].sort_values(["kind", "key", "snap"]); g = T.groupby(["kind", "key"]); T["seen"] = g.cumcount() + 1; T["moved"] = (g.due.shift() != T.due) & (T.seen > 1); T["moves"] = T.groupby(["kind", "key"]).moved.cumsum(); T["since"] = (T.snap - T.groupby(["kind", "key", "due"]).snap.transform("min")).dt.days; return T


def redirects():
    """where the articles of titles found in no list lead today (a film announced as Avatar 2 is now under its final name)"""
    f = D / "redirects.json"; G = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}; T = promises(); L = [x for x in T[T.what == "gone"].link.unique() if x and x not in G and len(x) < 200 and "|" not in x and "#" not in x]; print(len(L), "names to look up", flush=True)
    for a in range(0, len(L), 50):
        q = ask(action="query", titles="|".join(L[a:a + 50]), redirects=1)["query"]; to = {r["from"]: r["to"] for r in q.get("normalized", [])}; rd = {r["from"]: r["to"] for r in q.get("redirects", [])}
        for x in L[a:a + 50]: y = to.get(x, x); G[x] = rd.get(y, y)
        f.write_text(json.dumps(G, ensure_ascii=False), encoding="utf8")
    print(sum(k != v for k, v in G.items()), "lead elsewhere")


BINS = [0, 30, 90, 180, 365, 2000]


def look(T):
    import numpy as np, pandas as pd
    T = T.assign(a=pd.cut(T.ahead, BINS, labels=["to 30 days", "31-90", "91-180", "181-365", "over a year"]).astype(str)); r = np.random.default_rng(1)
    for k, z in T.groupby("kind"):
        print(k, len(z), "promises,", z.key.nunique(), "titles")
        for a in ("to 30 days", "31-90", "91-180", "181-365", "over a year"):
            g = z[z.a == a]
            if len(g) < 20: continue
            u, i = np.unique(g.key, return_inverse=True); v = g.near.values.astype(float); boot = [(np.bincount(i, v)[q].sum() / np.bincount(i)[q].sum()) for q in (r.integers(0, len(u), len(u)) for _ in range(300))]; print(f"   {a:12s} n {len(g):5d} | same day {np.mean(g.what == 'held'):.2f} within a week {v.mean():.2f} ({np.percentile(boot, 2.5):.2f}-{np.percentile(boot, 97.5):.2f}) | later {np.mean(g.what == 'slipped'):.2f} earlier {np.mean(g.what == 'earlier'):.2f} in no list {np.mean(g.what == 'gone'):.2f} | if later, by days {g.slip[g.what == 'slipped'].quantile([.25, .5, .75]).tolist()}")


BIG = [r"universal|dreamworks", r"disney|marvel studios|lucasfilm|pixar", r"20th century|fox", r"warner|new line|dc ", r"sony|columbia|tristar|screen gems", r"paramount", r"lionsgate|summit", r"focus|searchlight|a24|neon", r"netflix|amazon|apple|mgm"]


def table(T):
    """what the list and its earlier versions told on the snapshot day"""
    import numpy as np, pandas as pd
    f = pd.DataFrame(index=T.index); f["ahead"] = T.ahead.clip(upper=1200); f["game"] = (T.kind == "game").astype(int); f["month"] = T.due.dt.month; f["dow"] = T.due.dt.dayofweek; f["dom"] = T.due.dt.day; f["yearend"] = ((T.due.dt.month == 12) & (T.due.dt.day == 31)).astype(int); f["moves"] = T.moves.clip(upper=4); f["seen"] = T.seen.clip(upper=8); f["since"] = T.since.clip(upper=900)
    t = T.title.fillna(""); f["sequel"] = t.str.contains(r"\d|: |\b(?:II|III|IV|V|VI|part)\b", regex=True).astype(int); f["untitled"] = t.str.contains("untitled", case=False).astype(int); f["linked"] = (T.link.fillna("") != "").astype(int); r = T.rest.fillna(""); f["platforms"] = np.where(T.kind == "game", r.str.split("/").str[0].str.count(",") + 1, 0); f["platforms"] = f.platforms.clip(upper=8); h = r.str.split(" / ").str[:3].str.join(" "); f["house"] = 0
    for i, w in enumerate(BIG): f.loc[(T.kind == "film") & (f.house == 0) & h.str.contains(w, case=False, regex=True), "house"] = i + 1
    f["cast"] = r.str.len().clip(upper=200); return f


def walk(T, first, last, wait=30):
    """quarter by quarter: learns only from promises whose day lay at least `wait` days before the snapshot. Beside it the past share by kind and time ahead"""
    import lightgbm as lgb, numpy as np, pandas as pd
    F = table(T); y = T.near.astype(float); bin_ = pd.cut(T.ahead, BINS, labels=False); out = []
    for s in sorted(T.snap.unique()):
        if not first <= str(s)[:10] <= last: continue
        te = (T.snap == s).values; tr = (T.due < s - pd.Timedelta(days=wait)).values & (T.snap < s).values & ~T.snap.between("2019-04-01", "2020-12-31").values          # the pandemic teaches nothing about other years
        M = [lgb.train(dict(objective="binary", learning_rate=.03, num_leaves=8, min_data_in_leaf=40, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=10, num_threads=2, verbose=-1, seed=k), lgb.Dataset(F[tr], y[tr], categorical_feature=["house"]), 200) for k in range(3)]; g = pd.DataFrame(dict(k=T.kind[tr], b=bin_[tr], y=y[tr])).groupby(["k", "b"]).y.agg(["sum", "size"]); r = g.reindex(pd.MultiIndex.from_arrays([T.kind[te], bin_[te]])).fillna(0); m = y[tr].mean(); out.append(T[te].assign(p=np.mean([b.predict(F[te], num_threads=2) for b in M], axis=0), base=((r["sum"] + 5 * m) / (r["size"] + 5)).values, bin=bin_[te]))
    return pd.concat(out)


def judge(W):
    import numpy as np, pandas as pd
    e = lambda c, q: float(((q[c] - q.near) ** 2).mean()); r = np.random.default_rng(1); u, i = np.unique(W.kind + W.key, return_inverse=True); a, o = np.bincount(i, (W.base - W.near) ** 2), np.bincount(i, (W.p - W.near) ** 2); B = [1 - o[k].sum() / a[k].sum() for k in (r.integers(0, len(u), len(u)) for _ in range(1000))]
    print("n", len(W), "titles", len(u), "| squared error past share", round(e("base", W), 4), "ours", round(e("p", W), 4), "| better by", round(1 - e("p", W) / e("base", W), 3), np.percentile(B, [2.5, 97.5]).round(3)); print({k: (len(q), round(1 - e("p", q) / e("base", q), 3)) for k, q in W.groupby("kind")}, {int(k): (len(q), round(1 - e("p", q) / e("base", q), 3)) for k, q in W.groupby("bin")})
    print(W.groupby(pd.cut(W.p, [0, .2, .35, .5, .65, .8, .9, 1])).agg(n=("p", "size"), said=("p", "mean"), was=("near", "mean")).round(3).to_string())


def ahead(day="2026-12-25"):
    """films and games now dated after `day`: the chance that each comes within a week of its day. Films by the forecast, games by the past share"""
    import lightgbm as lgb, numpy as np, pandas as pd
    T = pd.read_parquet(D / "promises.parquet"); d = pd.Timestamp(day); T["bin"] = pd.cut(T.ahead, BINS, labels=False); use = (T.due < d - pd.Timedelta(days=15)) & ~T.snap.between("2019-04-01", "2020-12-31"); now = T[(T.snap == d) & (T.kind == "film")].copy(); F, G = table(T[use]), table(now); y = T[use].near.astype(float)
    M = [lgb.train(dict(objective="binary", learning_rate=.03, num_leaves=8, min_data_in_leaf=40, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=10, num_threads=2, verbose=-1, seed=k), lgb.Dataset(F, y, categorical_feature=["house"]), 200) for k in range(3)]; now["p"] = np.mean([m.predict(G, num_threads=2) for m in M], axis=0)
    N = newest(); g = N[(N.kind == "game") & (N.due > d)].copy(); g["snap"] = d; g["ahead"] = (g.due - d).dt.days; g["bin"] = pd.cut(g.ahead, BINS, labels=False); late = T[use & (T.kind == "game") & (T.snap >= "2021-01-01")].groupby("bin").near.agg(["sum", "size"]); g["p"] = g.bin.map((late["sum"] + 1) / (late["size"] + 2)); g = g.drop_duplicates(["title", "due"]); c = ["kind", "title", "due", "ahead", "p", "rest"]
    x = pd.concat([now[c + ["moves", "seen"]], g[c]]).sort_values(["kind", "due"]).reset_index(drop=True); x["p"] = x.p.clip(.03, .97).round(3); return x


def exam():
    """January 2021 to October 2025, promised days up to December 10, 2026"""
    import pandas as pd
    T = pd.read_parquet(D / "promises.parquet"); T = T[T.due <= "2026-12-10"].reset_index(drop=True); E = T[T.snap.between("2021-01-01", "2025-10-01")]; look(E); q = E[E.ahead.between(91, 365)]; late = q[q.what == "slipped"]
    print("later per earlier", round(len(late) / max(1, (q.what == "earlier").sum()), 2), "middle slip", late.groupby("kind").slip.median().to_dict()); W = walk(T, "2021-01-01", "2025-10-01"); judge(W)
    for k in ("film", "game"): print(k); judge(W[W.kind == k])
    W.to_parquet(D / "exam.parquet")


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
