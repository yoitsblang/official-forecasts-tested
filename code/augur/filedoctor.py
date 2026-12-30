"""F514, the file doctor: plant known slips in real public files, measure how many our search catches,
and use that to say how many are probably left. Rules: research/filedoctor/PLAN.md

  python -m augur.filedoctor get | shapes | plant practice | hits practice | plant exam | hits exam
"""
import hashlib, io, itertools, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, requests

SITE = os.environ.get("DOCTOR_SITE", "data.ct.gov")
D = DATA / "filedoctor" / SITE.replace(".", "_"); (D / "csv").mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "ResearchClient/1.0"
half = lambda i: "practice" if int(hashlib.md5(("doctor" + i).encode()).hexdigest(), 16) % 2 else "exam"


def get(rows=60000):
    """the list of tables, then each one with 20 to 60,000 rows as csv"""
    out, off = [], 0
    while True:
        r = S.get("https://api.us.socrata.com/api/catalog/v1", params=dict(domains=SITE, search_context=SITE, only="datasets", limit=100, offset=off), timeout=90).json()["results"]
        if not r: break
        out += [dict(id=x["resource"]["id"], name=x["resource"]["name"], by=x["resource"].get("attribution"), updated=x["resource"]["data_updated_at"], about=(x["resource"].get("description") or "")[:3000]) for x in r]; off += 100
    json.dump(out, open(D / "list.json", "w", encoding="utf8"), ensure_ascii=False); print(len(out), "listed", flush=True)
    def one(x):
        f = D / "csv" / (x["id"] + ".csv")
        if f.exists() or (D / "csv" / (x["id"] + ".skip")).exists(): return
        for i in range(4):
            try:
                n = int(S.get(f"https://{SITE}/resource/{x['id']}.json", params={"$select": "count(*) as n"}, timeout=90).json()[0]["n"])
                if not 20 <= n <= rows: (D / "csv" / (x["id"] + ".skip")).write_text(str(n)); return
                r = S.get(f"https://{SITE}/resource/{x['id']}.csv", params={"$limit": rows + 1, "$order": ":id"}, timeout=180); r.raise_for_status()
                t = f.with_suffix(".part"); t.write_bytes(r.content); t.replace(f); return
            except Exception as e: err = type(e).__name__; time.sleep(4 * (i + 1))
        print("failed", x["id"], err, flush=True)
    with ThreadPoolExecutor(int(os.environ.get("DOCTOR_THREADS", 3))) as ex:
        for i, _ in enumerate(ex.map(one, out)):
            if i % 100 == 0: print(i, time.strftime("%H:%M"), flush=True)
    print("done", len(list((D / "csv").glob("*.csv"))), "files", len(list((D / "csv").glob("*.skip"))), "too small or large")


# ---------- reading a table without knowing it ----------
YEAR = re.compile(r"(?<!\d)(19[5-9]\d|20[0-3]\d)(?!\d)")
IDLIKE = re.compile(r"(^|_)(id|ids|code|codes|fips|zip|zipcode|phone|lat|latitude|long|longitude|lon|x|y|number|no|num|key|geoid|geoid10|objectid|year|month|quarter|week|day|sort|order|rank|district_code|town_code|page|npi|ssn|ein|case|permit|license|account)($|_)")
MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}; MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})


def number(c):
    t = c.str.strip().str.replace(r"[$,%]", "", regex=True).str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    return pd.to_numeric(t.where(t != ""), errors="coerce")


def when(c, name):
    """a column as a number line of time (year + fraction), or None"""
    t = c.str.strip(); full = t[t != ""]
    if len(full) < 0.9 * len(t) or full.nunique() < 3: return None
    s = full.drop_duplicates().head(400)
    if s.str.match(r"^\d{4}-\d{2}-\d{2}([T ]|$)").mean() > .95: d = pd.to_datetime(t.str[:10], errors="coerce"); return d.dt.year + (d.dt.dayofyear - 1) / (365 + d.dt.is_leap_year)
    if s.str.match(r"^\d{1,2}/\d{1,2}/\d{4}").mean() > .95: d = pd.to_datetime(t.str.extract(r"^(\d{1,2}/\d{1,2}/\d{4})")[0], format="%m/%d/%Y", errors="coerce"); return d.dt.year + (d.dt.dayofyear - 1) / (365 + d.dt.is_leap_year)
    y = s.str.extract(YEAR)[0]
    if y.notna().mean() > .95 and s.str.len().max() <= 24 and (re.search("year|fy|sfy|date|period|time|month|quarter|grand_list|term", name) or s.str.fullmatch(r"\d{4}").mean() < .5):
        v = pd.to_numeric(t.str.extract(YEAR)[0], errors="coerce"); q = t.str.extract(r"(?i)q(?:uarter)? ?([1-4])")[0]
        m = t.str.lower().str.extract(r"(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + ")")[0].map(MONTHS)
        return v + pd.to_numeric(q, errors="coerce").fillna(1).sub(1) / 4 + m.fillna(1).sub(1) / 12
    return None


def read(i):
    d = pd.read_csv(D / "csv" / (i + ".csv"), dtype=str, keep_default_na=False, low_memory=False); d = d[[c for c in d.columns if not c.startswith(":")]]
    return d.drop(columns=[c for c in d.columns if d[c].head(200).str.match(r"^(POINT|MULTI|POLYGON|LINE|\{|http)").any()])


def shapes_of(d, most=12):
    """tables of units by time: [(name of the number, matrix, units, times)] and the number columns"""
    out = []; num = {}
    for c in d.columns:
        if IDLIKE.search(c.lower()): continue
        v = number(d[c]); full = (d[c].str.strip() != "").sum()
        if full >= 20 and v.notna().sum() >= .9 * full and v.nunique() > 5: num[c] = v
    T = {c: w for c in d.columns if (w := when(d[c], c.lower())) is not None}
    text = [c for c in d.columns if c not in num and c not in T and 1 < d[c].nunique() < .9 * len(d) + 5]
    # wide: columns named by year
    stem = {}
    for c in num:
        m = YEAR.search(c.replace("_", " "))
        if m: stem.setdefault(re.sub(r"(19|20)\d\d.*", "#", c) + re.sub(r".*(19|20)\d\d", "", c), []).append((int(m[1]), c))
    for k, v in stem.items():
        v = sorted(dict(v).items())
        if len(v) >= 4 and len(d) >= 10: out.append((k, np.column_stack([num[c].values for _, c in v]).astype(float), d[text].agg(" | ".join, axis=1).tolist() if text else [str(j) for j in range(len(d))], [y for y, _ in v], [y for y, _ in v]))
    # long: one row per unit and time
    best = None
    for tc, w in sorted(T.items(), key=lambda z: -z[1].nunique())[:3]:
        per = w.nunique()
        if not 4 <= per <= 1500: continue
        have = []; ok = not w.dropna().duplicated().any(); pool = [c for c in text if d[c].nunique() <= len(d) / 3]
        for _ in range(0 if ok else 4):
            if have and not pd.concat([w.rename("t"), d[have]], axis=1).duplicated(keep=False).mean() > .05: ok = True; break
            c = max((c for c in pool if c not in have), key=lambda c: (~pd.concat([w.rename("t"), d[have + [c]]], axis=1).duplicated()).mean(), default=None)
            if c is None: break
            have.append(c)
        if have and not ok: ok = not pd.concat([w.rename("t"), d[have]], axis=1).duplicated(keep=False).mean() > .05
        if ok and (best is None or len(have) < len(best[1])): best = (tc, have, w)
    if best:
        tc, have, w = best; unit = d[have].agg(" | ".join, axis=1) if have else pd.Series("all", index=d.index); keep = ~pd.concat([w.rename("t"), unit.rename("u")], axis=1).duplicated() & w.notna()
        order = {u: k for k, u in enumerate(dict.fromkeys(unit[keep]))}; ts = sorted(w[keep].unique()); pos = {t: k for k, t in enumerate(ts)}
        if len(ts) >= (4 if len(order) >= 10 else 12):
            r = unit[keep].map(order).values; c = w[keep].map(pos).values; names = d.loc[keep].groupby(w[keep])[tc].first().tolist()
            for k in [k for k in num if not YEAR.search(k)][:most]:
                M = np.full((len(order), len(ts)), np.nan); M[r, c] = num[k][keep].values
                if np.isfinite(M).mean() > .3: out.append((k, M, list(order), names, ts))
    return out[:most], num


# ---------- the seven searches ----------
def big(v): return np.isfinite(v) & (np.abs(v) >= 100)


def copied(M):
    """periods with the same numbers for most units, where numbers normally move"""
    n, T = M.shape; hits = []; still = set()
    B = big(M)
    for g in ([1, 2, 3, 12] if T > 40 else range(1, T)):
        E = []
        for a in range(T - g):
            b = a + g; m = B[:, a] & B[:, b]; E.append((np.nan if m.sum() < 10 else (M[m, a] == M[m, b]).mean(), a, b, int(m.sum())))
        e = np.array([x[0] for x in E]); ok = np.isfinite(e)
        if g == 1: base = np.nanmedian(e) if ok.any() else 1
        if g == 1 and not base <= .2: return []
        if g == 1: still = {z for x, a, b, m in E if x >= .5 for z in (a, b)}
        same = {a for x, a, b, m in E if x >= .5}
        hits += [(a, b, round(float(x), 2), m) for x, a, b, m in E if x >= .5 and a - g not in same and a + g not in same and (g == 1 or not {a, b} & still)]
    return hits


def level(M):
    """each cell's own neighbours: (before, after) and how calm the rest of the series is"""
    L = np.log10(np.where(M > 0, M, np.nan)); n, T = L.shape
    p = np.full_like(L, np.nan); q = np.full_like(L, np.nan); p[:, 1:] = L[:, :-1]; q[:, :-1] = L[:, 1:]
    p[:, 0] = L[:, min(2, T - 1)]; q[:, -1] = L[:, max(T - 3, 0)]
    j = np.abs(np.diff(L, axis=1)); calm = np.nanmedian(j, axis=1) if T > 1 else np.full(n, np.nan)
    return L, p, q, calm


def tenfold(M):
    L, p, q, calm = level(M); n = np.isfinite(L).sum(1)
    k1 = L - p; k2 = L - q; k = np.round((k1 + k2) / 2)
    tol = .03 + calm[:, None]; ok = (np.abs(k) >= 1) & (np.abs(k) <= 3) & (np.abs(k1 - k) < tol) & (np.abs(k2 - k) < tol) & (calm[:, None] <= .08) & (n[:, None] >= 5) & (np.nanmax(np.abs(np.where(np.isfinite(M), M, 0)), axis=1) >= 100)[:, None]
    return [(int(a), int(b), int(k[a, b])) for a, b in zip(*np.where(ok))]


def odd(M):
    """cells far from their own neighbours, in calm series"""
    L, p, q, calm = level(M); mid = (p + q) / 2; tol = np.maximum(.013, 2 * calm)[:, None]; full = np.isfinite(L).sum(1) >= 5
    return L, mid, tol, (np.abs(L - mid) > np.maximum(.06, 3 * tol)) & (np.abs(p - q) < 3 * tol) & (calm[:, None] <= .08) & full[:, None]


def swapped(M):
    L, mid, tol, o = odd(M); hits = []
    for t in range(M.shape[1]):
        r = np.where(o[:, t])[0]
        if not 2 <= len(r) <= 200: continue
        for a, b in itertools.combinations(r, 2):
            if abs(L[a, t] - mid[b, t]) <= tol[b, 0] and abs(L[b, t] - mid[a, t]) <= tol[a, 0] and big(M[[a, b], t]).all() and abs(mid[a, t] - mid[b, t]) > max(.1, 8 * tol[a, 0], 8 * tol[b, 0]): hits.append((int(a), int(b), t))
    return hits


def slid(M):
    """at least three rows in a line whose numbers belong to the row above (or below)"""
    L, mid, tol, o = odd(M); hits = []; n, T = M.shape
    for t in range(T):
        if o[:, t].sum() < 3: continue
        for s in (1, -1):
            nb = np.roll(mid[:, t], s); ntol = np.roll(tol[:, 0], s); ok = o[:, t] & (np.abs(L[:, t] - nb) <= ntol) & big(M[:, t]); ok[0 if s == 1 else -1] = False
            run = 0
            for i in range(n + 1):
                if i < n and ok[i]: run += 1
                else:
                    if run >= 3: hits.append((i - run, i - 1, t, s))
                    run = 0
    return hits


def scrambled(M):
    """three or more units whose numbers belong to each other, in any order"""
    L, mid, tol, o = odd(M); hits = []
    for t in range(M.shape[1]):
        r = np.where(o[:, t] & big(M[:, t]))[0]
        if not 3 <= len(r) <= 300: continue
        gap = np.abs(L[r, t][:, None] - mid[r, t][None, :]) <= tol[r, 0][None, :]; np.fill_diagonal(gap, False)
        one = gap.any(1) & gap.any(0); rate = gap.mean()
        if one.sum() >= 3 and one.mean() >= .5 and rate <= 1.5 / len(r) + .02: hits.append((tuple(int(x) for x in r[one]), t))
    return hits


def rules(num, cap=40):
    """columns that add up to another column in nearly every row: [(total, first, last)] over runs of columns"""
    c = [k for k in num][:cap]; A = np.column_stack([num[k].values for k in c]).astype(float) if len(c) >= 3 else None; out = []
    if A is None: return [], c, A
    n, K = A.shape; Z = np.nan_to_num(A); C = np.column_stack([np.zeros(n), np.cumsum(Z, 1)]); live = (np.abs(Z) > 0)
    for i in range(K):
        for j in range(i + 2, K + 1):
            s = C[:, j] - C[:, i]; two = live[:, i:j].sum(1) >= 2
            for t in ([i - 1] if i else []) + ([j] if j < K else []) + ([K - 1] if j < K - 1 else []) + ([0] if i > 1 else []):
                m = two & np.isfinite(A[:, t])
                if m.sum() < 20: continue
                g = np.abs(s[m] - A[m, t]); ok = g <= np.maximum(.011 * (j - i), 1e-6 * np.abs(A[m, t]))
                if ok.mean() >= .95 and np.abs(A[m, t]).max() >= 20: out.append((t, i, j, float(ok.mean())))
    keep = {}
    for r in out:
        if r[0] not in keep or r[2] - r[1] > keep[r[0]][2] - keep[r[0]][1]: keep[r[0]] = r
    return list(keep.values()), c, A


def flips(x):
    s = str(int(abs(x))); return {int(s[:k] + s[k + 1] + s[k] + s[k + 2:]) for k in range(len(s) - 1) if s[k] != s[k + 1]}


def broken(R, A):
    """rows where a learned sum fails: (row, rule, gap, flipped?)"""
    hits = []
    for k, (t, i, j, _) in enumerate(R):
        Z = np.nan_to_num(A[:, i:j]); s = Z.sum(1); g = A[:, t] - s; ok = np.isfinite(A[:, t]) & ((np.abs(Z) > 0).sum(1) >= 2) & (np.abs(g) > np.maximum(1.01 * (j - i) if np.abs(A[:, t][np.isfinite(A[:, t])]).max(initial=0) >= 1000 else .011 * (j - i), 1e-6 * np.abs(A[:, t])))
        for r in np.where(ok)[0]:
            f = False
            if abs(g[r]) > 0 and abs(g[r]) % 9 == 0 and float(g[r]).is_integer(): f = (int(abs(s[r])) in flips(A[r, t])) or any(abs(z) < 1e12 and float(z).is_integer() and int(z + g[r]) in flips(z) for z in Z[r] if z)
            hits.append((int(r), k, float(g[r]), f))
    return hits


def lost(ts):
    """a period missing from an otherwise even row of periods"""
    t = np.array([float(x) for x in ts]); d = np.diff(t)
    if len(t) < 5: return []
    m = np.median(d); r = d / m
    if m <= 0 or (np.abs(r - 1) < .15).mean() < .7: return []
    g = [int(k) for k in np.where(r > 1.8)[0]]; return g if len(g) <= max(2, .02 * len(t)) else []


KINDS = ("copied", "tenfold", "swapped", "slid", "scrambled", "broken", "lost", "flipped")


def ids(part): return sorted(f.stem for f in (D / "csv").glob("*.csv") if part == "all" or half(f.stem) == part)


def shapes(part="practice"):
    n = k = q = 0
    for i in ids(part):
        try: d = read(i); s, num = shapes_of(d); R = rules(num)[0]
        except Exception as e: print("ERR", i, type(e).__name__, str(e)[:80]); continue
        n += 1; k += bool(s); q += bool(R)
        if s or R: print(i, len(d), "num", len(num), "| tables", len(s), [(a, m.shape) for a, m, *_ in s[:2]], "| sums", len(R), flush=True)
    print("files", n, "with unit by time", k, "with a learned sum", q)


def plant(part="practice", times=20, seed=514):
    """put one slip in, search, take it out again. Share found at the right spot"""
    out = []; t0 = time.time()
    for i in ids(part):
        try: d = read(i); s, num = shapes_of(d); R, c, A = rules(num)
        except Exception: continue
        g = np.random.default_rng(int(hashlib.md5((i + str(seed)).encode()).hexdigest()[:8], 16)); s = [x for x in s if x[1].shape[0] * x[1].shape[1] <= 400000]
        for kind in KINDS:
            got = tried = 0
            if kind in ("broken", "flipped") and not R or kind not in ("broken", "flipped") and not s: continue
            for _ in range(times):
                if kind in ("broken", "flipped"):
                    k = int(g.integers(len(R))); t, a, b, _r = R[k]; col = int(g.choice([t] + list(range(a, b)))); r = np.where(np.isfinite(A[:, t]) & (np.abs(np.nan_to_num(A[:, col])) >= 10) & ((np.abs(np.nan_to_num(A[:, a:b])) > 0).sum(1) >= 2))[0]
                    if not len(r): continue
                    r = int(g.choice(r)); v = A[r, col]; B = A.copy()
                    if kind == "broken": B[r, col] = v * g.choice([.5, .8, .9, 1.1, 1.3, 2]) if g.random() < .5 else v + g.choice([-1, 1]) * max(1, round(abs(v) * g.uniform(.01, .5)))
                    else:
                        f = sorted(flips(v)) if float(v).is_integer() else []
                        if not f: continue
                        B[r, col] = int(g.choice(f)) * (1 if v > 0 else -1)
                    B2 = B[[r]]; tried += 1; h = broken(R, B2); got += any(z[1] == k and (kind == "broken" or z[3]) for z in h); continue
                _n, M, _u, _names, ts = s[int(g.integers(len(s)))]; n, T = M.shape
                if kind == "lost":
                    if T < 6: continue
                    k = int(g.integers(1, T - 1)); tried += 1; got += any(z == k - 1 for z in lost([x for j, x in enumerate(ts) if j != k])) and not lost(ts); continue
                X = M.copy(); ok = big(M)
                if kind == "copied":
                    t = int(g.integers(1, T)); m = ok[:, t] & ok[:, t - 1]
                    if m.sum() < 10: continue
                    X[:, t] = X[:, t - 1]; tried += 1; got += any(a == t - 1 and b == t for a, b, *_ in copied(X)) and not any(a == t - 1 and b == t for a, b, *_ in copied(M)); continue
                r, c2 = np.where(ok)
                if not len(r): continue
                z = int(g.integers(len(r))); a, t = int(r[z]), int(c2[z])
                if kind == "tenfold":
                    k = int(g.choice([-3, -2, -1, 1, 2, 3])); X[a, t] *= 10. ** k; tried += 1; got += any(h == (0, t, k) for h in tenfold(X[[a]])); continue
                if kind == "swapped":
                    q = np.where(ok[:, t])[0]; q = q[q != a]
                    if not len(q): continue
                    b = int(g.choice(q)); X[a, t], X[b, t] = M[b, t], M[a, t]; tried += 1; got += any(h[2] == t for h in swapped(X[[a, b]])); continue
                if kind == "scrambled":
                    q = np.where(ok[:, t])[0]; m = int(g.integers(3, 13))
                    if len(q) < m: continue
                    q = np.sort(g.choice(q, m, replace=False)); w = np.roll(g.permutation(q), 0); w = np.roll(q, int(g.integers(1, m))) if (w == q).any() else w
                    X[q, t] = M[w, t]; tried += 1; got += any(h[1] == t and len(set(h[0]) & set(q)) >= 3 for h in scrambled(X)); continue
                m = int(g.integers(3, 13)); a = min(a, n - m - 1)
                if a < 1 or not ok[a - 1:a + m, t].all(): continue
                X[a:a + m, t] = M[a - 1:a + m - 1, t]; tried += 1; got += any(h[2] == t and h[1] >= a and h[0] <= a + m for h in slid(X[max(0, a - 2):a + m + 2]) for h in [(h[0] + max(0, a - 2), h[1] + max(0, a - 2), h[2])])
            if tried: out.append(dict(id=i, kind=kind, tried=tried, got=int(got)))
    o = pd.DataFrame(out); o.to_csv(D / f"plant_{part}.csv", index=False); w = o.assign(r=o.got / o.tried).groupby("kind").agg(files=("id", "nunique"), tried=("tried", "sum"), got=("got", "sum"), per_file=("r", "mean")); w["caught"] = (w.got / w.tried).round(3); print(w.round(3)); print(round(time.time() - t0), "s")


def hits(part="practice"):
    L = {x["id"]: x for x in json.load(open(D / "list.json", encoding="utf8"))}; out = []
    for i in ids(part):
        try: d = read(i); s, num = shapes_of(d); R, c, A = rules(num)
        except Exception as e: print("ERR", i, type(e).__name__); continue
        for name, M, u, names, ts in s:
            if M.size > 400000: continue
            for a, b, e, m in copied(M): out.append((i, "copied", name, f"{names[a]} = {names[b]}", f"{e:.0%} of {m} units"))
            for a, t, k in tenfold(M): out.append((i, "tenfold", name, f"{u[a][:70]} @ {names[t]}", f"x10^{k}: " + ", ".join(f"{v:g}" for v in M[a, max(0, t - 2):t + 3])))
            for a, b, t in swapped(M): out.append((i, "swapped", name, f"{u[a][:50]} <> {u[b][:50]} @ {names[t]}", f"{[float(v) for v in M[a, max(0, t - 1):t + 2]]} {[float(v) for v in M[b, max(0, t - 1):t + 2]]}"))
            for a, b, t, z in slid(M): out.append((i, "slid", name, f"{u[a][:50]} .. {u[b][:50]} @ {names[t]}", f"{b - a + 1} rows, {z:+d}"))
            for r, t in scrambled(M): out.append((i, "scrambled", name, f"{len(r)} @ {names[t]}: " + "; ".join(u[z][:28] for z in r[:12]), str([[float(v) for v in M[z, max(0, t - 1):t + 2]] for z in r[:4]])))
        if s:
            for k in lost(s[0][4]): out.append((i, "lost", "", f"after {s[0][3][k]} before {s[0][3][k + 1]}", ""))
        for r, k, gap, f in broken(R, A):
            t, a, b, share = R[k]; out.append((i, "flipped" if f else "broken", c[t], f"row {r}: " + " | ".join(str(v)[:25] for v in d.iloc[r, :4]), f"total {A[r, t]:g}, parts {c[a]}..{c[b - 1]} add to {A[r, t] - gap:g}, gap {gap:g} (rule holds {share:.1%})"))
    o = pd.DataFrame(out, columns="id kind column where_ what".split()); o.insert(1, "file", o.id.map(lambda z: L.get(z, {}).get("name", ""))); o.to_csv(D / f"hits_{part}.csv", index=False)
    print(o.groupby("kind").agg(hits=("id", "size"), files=("id", "nunique")))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
