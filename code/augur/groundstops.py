"""F316: is a ground stop over when the FAA says so, and is "extension unlikely" true? Plan: research/groundstops/PLAN.md"""
import gzip, html, json, re, subprocess, sys, time
from datetime import date, datetime, timedelta
from pathlib import Path
from .paths import DATA

D = DATA / "groundstops"; U = "https://www.fly.faa.gov/adv/"; LIST = U + "adv_list?whichAdvisories=ATCSCC&advisoryCategory=NotAll&gStop=true&gDelay=true&_airflow=on&_ctop=on&_gStop=on&_gDelay=on&_route=on&_other=on&date="
ROW = re.compile(r'advn=(\d+)">.*?<td>(.*?)</td>.*?<td>(.*?)</td>.*?<td>(.*?)</td>.*?<td>(.*?)</td>', re.S)


def page(u, gap=.5):
    """one page, politely; None if it fails three times"""
    for k in range(3):
        time.sleep(gap + 20 * k); r = subprocess.run(["curl", "-s", "-f", "-m", "40", u], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 3000: return r.stdout.decode("utf8", "replace")
    return None


def text(t):
    t = html.unescape(re.sub(r"<[^>]*>", " ", re.sub(r"<br ?/?>", "\n", t))).replace("\xa0", " "); t = re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t\r]+", " ", t)); m = re.search(r"ATCSCC\s+ADVZY\s+\d+.*?(?=FAA\.gov Home)", t, re.S)
    return m[0].strip() if m else ""


def stop(title): return bool(re.search(r"GROUND STOP|\bGS\b", title)) and not re.search(r"CNX|CANCEL|PROPOSED", title)


def get(*years):
    """one file per day: the list and the text of every ground stop notice. Goes on where it stopped"""
    (D / "days").mkdir(parents=True, exist_ok=True)
    for y in years:
        d, n = date(int(y), 1, 1), 0
        while d <= min(date(int(y), 12, 31), date(2026, 12, 24)):
            f = D / "days" / f"{d}.json.gz"
            if not f.exists():
                t = page(LIST + str(d)); 
                if t is None: print("no list", d, flush=True); d += timedelta(1); continue
                R = [[int(a), *(re.sub(r"\s+", " ", html.unescape(x)).strip() for x in b)] for a, *b in ROW.findall(t)]; T = {}
                for r in R:
                    if stop(r[3]): x = page(f"{U}adv_otherdis?adv_date={d:%m%d%Y}&advn={r[0]}"); T[r[0]] = text(x) if x else None
                g = f.with_suffix(".tmp"); g.write_bytes(gzip.compress(json.dumps(dict(day=str(d), rows=R, text=T)).encode())); g.replace(f); n += len(T)
            d += timedelta(1)
        print(datetime.now().strftime("%H:%M"), y, "done,", n, "new texts", flush=True)


PER = re.compile(r"GROUND STOP PERIOD[:]\s*(\d\d)/(\d{4})Z?\s*-\s*(\d\d)/(\d{4})Z?")


def near(dd, hhmm, sent):
    """day of the month and UTC time to a full time, taken from the month that lies closest to the time sent"""
    b = []
    for k in (-1, 0, 1):
        y, m = sent.year + (sent.month + k - 1) // 12, (sent.month + k - 1) % 12 + 1
        try: b.append(datetime(y, m, int(dd), int(hhmm[:2]) % 24, int(hhmm[2:])))
        except ValueError: pass
    return min(b, key=lambda t: abs((t - sent).total_seconds()))


def events(*years):
    """all notices in order: kind gs (in force, with period and label), cnx, gdp, gdpcnx"""
    import pandas as pd
    E, lost = [], 0
    for f in sorted((D / "days").glob("*.json.gz")):
        if years and int(f.name[:4]) not in years: continue
        j = json.loads(gzip.decompress(f.read_bytes()))
        for n, ap, _, title, sent in j["rows"]:
            ap = ap.split("/")[0]; t = datetime.strptime(sent, "%m/%d/%y %H:%M"); k = {"CDM GS CNX": "cnx", "CDM GROUND DELAY PROGRAM": "gdp", "CDM GROUND DELAY PROGRAM CNX": "gdpcnx", "CDM GROUND STOP": "gs"}.get(title)
            if not k or not re.fullmatch(r"[A-Z]{3}", ap) or ap.startswith("CY"): continue
            r = dict(ap=ap, t=t, kind=k, n=n, day=j["day"])
            if k == "gs":
                x = j["text"].get(str(n)) or ""; m = PER.search(x); q = re.search(r"PROBABILITY OF EXTENSION[:]\s*(LOW|MED|HIGH)", x); g = lambda e: (re.search(e, x) or [None, None])[1]
                if not m or not q or not re.search(r"ELEMENT TYPE[:]\s*APT", x): lost += 1; continue
                r |= dict(start=near(m[1], m[2], t), end=near(m[3], m[4], t), label=q[1], why=(g(r"IMPACTING CONDITION[:]\s*([^\n/]+)") or "").strip(), what=(g(r"IMPACTING CONDITION[:]\s*[^\n/]+/([^\n]+)") or "").strip(), dep=len(re.findall(r"\bZ[A-Z]{2}\b", g(r"(?s)DEP FACILITIES INCLUDED:(.*?)(?:PREVIOUS|NEW TOTAL|PROBABILITY)") or "")), avg=int(g(r"NEW TOTAL, MAXIMUM, AVERAGE DELAYS[:]\s*\d+\s*/\s*\d+\s*/\s*(\d+)") or -1), note=(g(r"(?s)COMMENTS:(.*?)EFFECTIVE TIME") or "").strip()[:200])
            E.append(r)
    E = pd.DataFrame(E).sort_values(["ap", "t", "n"]).reset_index(drop=True); E.attrs["lost"] = lost; return E


def stops(E):
    """one row per notice in force, with what came of it (see the plan). The last day of the data can't be judged"""
    import pandas as pd
    H, m = pd.Timedelta(minutes=1), []
    for ap, g in E.groupby("ap"):
        G = g.to_dict("records"); chain = -1; open_end = None
        for i, r in enumerate(G):
            if r["kind"] == "cnx": open_end = None; continue
            if r["kind"] != "gs": continue
            if open_end is None or r["t"] > open_end + 15 * H: chain += 1; k = 0
            else: k += 1
            went = slowed = cnx = None
            for q in G[i + 1:]:
                if q["t"] > r["end"] + 15 * H: break
                if q["kind"] == "gs" and went is None and q["end"] >= r["end"] + 5 * H: went = q; break
                if q["kind"] == "cnx" and cnx is None: cnx = q; break
            for q in G[i + 1:]:
                if q["t"] > r["end"] + 15 * H: break
                if q["kind"] == "gdp" and slowed is None: slowed = q
            on = False
            for q in reversed(G[:i]):
                if q["kind"] in ("gdp", "gdpcnx"): on = q["kind"] == "gdp" and r["t"] - q["t"] < 14 * 60 * H; break
            m.append(dict(r, chain=f"{ap}{chain}", k=k, went=went is not None, slowed=went is None and slowed is not None, early=went is None and slowed is None and cnx is not None and cnx["t"] <= r["end"] - 10 * H, cnx=cnx["t"] if cnx else pd.NaT, gdp_on=on)); open_end = r["end"]
    S = pd.DataFrame(m); S["plan"] = (S.end - S.t) / H; S["real"] = S.cnx.where(S.cnx.notna() & (S.cnx < S.end), S.end); last = S.groupby("chain").real.transform("last"); S["over"] = (last - S.end) / H; S["wait"] = (last - S.t) / H; return S


def report(*years):
    """counts by label, first notices and all"""
    E = events(*map(int, years)); S = stops(E); print(len(E), "notices,", E.attrs["lost"], "without period or label;", len(S), "in force,", S.chain.nunique(), "stops at", S.ap.nunique(), "airports")
    for n, q in (("first", S[S.k == 0]), ("all", S)):
        for l, z in [("any", q), *((l, q[q.label == l]) for l in ("LOW", "MED", "HIGH"))]: print(f"{n:5s} {l:4s} {len(z):5d} went on {100 * z.went.mean():.0f}% slowed {100 * z.slowed.mean():.0f}% early {100 * z.early.mean():.0f}% | planned {z.plan.median():.0f} min; if it went on over by {z.over[z.went].quantile([.1, .5, .9]).round().tolist()}")


WHAT = ["THUNDERSTORMS", "VOLUME", "WIND", "LOW CEILINGS", "LOW VISIBILITY", "SNOW-ICE", "OUTAGE", "COMPACTED DEMAND"]
LAB = {"LOW": 0, "MED": 1, "HIGH": 2}


def table(S, E):
    """what was known when each notice was sent. Shares of the past count a notice only once its stated end lies at least 15 minutes back"""
    import numpy as np, pandas as pd
    S = S.sort_values("t").reset_index(drop=True); t = S.t.values; f = pd.DataFrame(index=S.index); H = np.timedelta64(1, "m"); f["label"] = S.label.map(LAB); f["k"] = S.k.clip(upper=6); f["plan"] = S.plan.clip(0, 400); f["hour"] = S.t.dt.hour + S.t.dt.minute / 60; f["month"] = S.t.dt.month; f["gdp"] = S.gdp_on.astype(int); f["avg"] = S.avg.clip(-1, 400); f["dep"] = S.dep
    f["what"] = S.what.map({w: i for i, w in enumerate(WHAT)}).fillna(len(WHAT)).astype(int); first = S.groupby("chain").t.transform("min"); f["since"] = (S.t - first).dt.total_seconds() / 60; known = (S.end + 15 * pd.Timedelta(minutes=1)).values; o = np.argsort(known); ks, y = known[o], S.went.values[o].astype(float)
    def past(mask, days, prior, weight):
        """share that went on among the notices of the group, known by then, of the last `days` days"""
        q = mask[o]; k, v = ks[q], np.r_[0, y[q].cumsum()]; j = np.searchsorted(k, t, "right"); i = np.searchsorted(k, t - np.timedelta64(days, "D"), "right"); return (v[j] - v[i] + prior * weight) / (j - i + weight)
    al = np.ones(len(S), bool); f["day"] = past(al, 1, .4, 8); f["month30"] = past(al, 30, .4, 20); f["ap"] = np.nan; f["same"] = np.nan
    for a in S.ap.unique(): m = (S.ap == a).values; f.loc[m, "ap"] = past(m, 730, .4, 15)[m]; f.loc[m, "same"] = past(m, 1, .4, 3)[m]
    s, e = np.sort(S.t.values), np.sort(S.real.values); f["others"] = np.searchsorted(s, t, "left") - np.searchsorted(e, t, "right"); c = np.sort(E[E.kind == "gdp"].t.values); f["programs"] = np.searchsorted(c, t, "right") - np.searchsorted(c, t - 360 * H, "right")
    return S, f


def fit(F, y, seeds=3, rounds=160):
    import lightgbm as lgb
    return [lgb.train(dict(objective="binary", learning_rate=.04, num_leaves=12, min_data_in_leaf=60, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=5, num_threads=2, verbose=-1, seed=s), lgb.Dataset(F, y.astype(float), categorical_feature=["what"]), rounds) for s in range(seeds)]


def walk(S, F, first, last):
    """forecast month by month with everything known before the month; beside it the past share of the label, and of label and cause"""
    import numpy as np, pandas as pd
    out = []; mon = S.t.dt.to_period("M"); done = S.end + pd.Timedelta(minutes=15)
    for m in pd.period_range(first, last, freq="M"):
        te = (mon == m).values; tr = (done < m.start_time).values
        if not te.any(): continue
        M = fit(F[tr], S.went[tr]); p = np.mean([b.predict(F[te], num_threads=2) for b in M], axis=0); L = S[tr]; g = L.groupby(["label", L.k > 0]).went.agg(["sum", "size"]); base = L.groupby("label").went.mean(); b = S[te].label.map(base).values; key = pd.MultiIndex.from_arrays([S[te].label, S[te].k > 0]); r = g.reindex(key).fillna(0); b2 = (r["sum"].values + 10 * b) / (r["size"].values + 10); out.append(S[te].assign(p=p, base=b, base2=b2))
    return pd.concat(out)


def exam(first="2024-01-01", last="2026-12-24", save="research/groundstops/exam.json", skip="2024-07-15"):
    """the eight claims of PLAN.md. A notice belongs to the UTC day it was sent; the last day and July 15, 2024 are left out"""
    import numpy as np, pandas as pd
    a, z = pd.Timestamp(first), pd.Timestamp(last); E = events(*range(2022, z.year + 1)); S, F = table(stops(E), E); d = S.t.dt.normalize(); use = ((d >= a) & (d < z) & (d != pd.Timestamp(skip))).values; rng = np.random.default_rng(1)
    def share(q, col="went", n=2000):
        """share in percent with a 95% range, whole days drawn again"""
        g = q.groupby(q.t.dt.normalize())[col].agg(["sum", "size"]).values.astype(float); w = g[rng.integers(len(g), size=(n, len(g)))].sum(1); return [len(q), round(100 * float(q[col].mean()), 1), *(round(100 * float(v), 1) for v in np.percentile(w[:, 0] / w[:, 1], [2.5, 97.5]))]
    X = S[use]; X = X.assign(free=~X.went & ~X.slowed); f = X[X.k == 0]; R = dict(notices=len(X), first=len(f), days=int(f.t.dt.normalize().nunique()), airports=int(f.ap.nunique()), unreadable=int(E.attrs["lost"]))
    for n, l in (("1 LOW", "LOW"), ("2 MEDIUM", "MED"), ("3 HIGH", "HIGH")): R[n] = share(f[f.label == l])
    R["4 say MEDIUM"] = round(100 * float((f.label == "MED").mean()), 1); o = f.over[f.went]; R["5 over by, minutes (10, 50, 90%)"] = o.quantile([.1, .5, .9]).round().tolist(); R["6 LOW and free"] = share(f[f.label == "LOW"], "free"); R["MEDIUM and free"] = share(f[f.label == "MED"], "free"); R["HIGH and free"] = share(f[f.label == "HIGH"], "free")
    R["7 LAS SFO"] = share(f[f.ap.isin(["LAS", "SFO"])]); R["7 JFK MCO DFW DAL"] = share(f[f.ap.isin(["JFK", "MCO", "DFW", "DAL"])]); R["all notices"] = {l: share(X[X.label == l]) for l in ("LOW", "MED", "HIGH")}; R["by year"] = {int(y): {l: share(g[g.label == l])[:2] for l in ("LOW", "MED", "HIGH") if (g.label == l).any()} for y, g in f.groupby(f.t.dt.year)}
    R["airports"] = {k: share(g) + [round(100 * float(g.free.mean()), 1), float(g.over[g.went].median())] for k, g in f.groupby("ap") if len(g) >= 60}
    W = walk(S, F, max(a, pd.Timestamp("2022-07-01")).strftime("%Y-%m"), z.strftime("%Y-%m")); W = W[(W.t.dt.normalize() >= a) & (W.t.dt.normalize() < z) & (W.t.dt.normalize() != pd.Timestamp(skip))]; y = W.went.astype(float)
    def better(q, base="base"):
        y = q.went.astype(float); g = pd.DataFrame(dict(d=q.t.dt.normalize(), a=(q[base] - y) ** 2, b=(q.p - y) ** 2)).groupby("d").sum().values; w = g[rng.integers(len(g), size=(2000, len(g)))].sum(1); return [round(100 * float(1 - g[:, 1].sum() / g[:, 0].sum()), 1), *(round(100 * float(v), 1) for v in np.percentile(1 - w[:, 1] / w[:, 0], [2.5, 97.5]))]
    R["8 better than the label, all"] = better(W); R["first notices"] = better(W[W.k == 0]); R["later notices"] = better(W[W.k > 0]); R["better than label and first or later"] = better(W, "base2"); c = pd.cut(W.p, [0, .2, .3, .4, .5, .6, .7, 1]); R["said and came"] = {str(k): [len(g), round(100 * float(g.p.mean())), round(100 * float(g.went.mean()))] for k, g in W.groupby(c, observed=True)}
    W.to_parquet(D / "walk.parquet"); X.to_parquet(D / "exam_rows.parquet"); Path(save).write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps(R))


def tables():
    """numbers for travelers from the exam years: first notices saying MEDIUM by airport (40 or more), the two other labels for all airports"""
    import pandas as pd
    X = pd.read_parquet(D / "exam_rows.parquet"); X = X[X.k == 0]; pc = lambda v: int(100 * float(v) + .5); row = lambda g: [pc(g.free.mean()), pc(g.went.mean()), pc(g.slowed.mean()), int(round(g.over[g.went].median())), int(round(g.over[g.went].quantile(.9))), len(g)]
    M = X[X.label == "MED"]; big = M.ap.value_counts(); T = dict(airport={a: row(M[M.ap == a]) for a in sorted(big[big >= 40].index)}, other=row(M[M.ap.isin(big[big < 40].index)]), medium=row(M), low=row(X[X.label == "LOW"]), high=row(X[X.label == "HIGH"]), all=row(X), what={w: row(g) for w, g in X.groupby("what") if len(g) >= 60}, note="free by the stated end %, went on %, turned into a delay program %, minutes over the first end if it went on: middle, 90%, first notices")
    Path("research/groundstops/tables.json").write_text(json.dumps(T, indent=1), encoding="utf8", newline="\n"); print(json.dumps(T))


if __name__ == "__main__": {"tables": tables, "get": get, "report": report, "exam": exam}[sys.argv[1]](*sys.argv[2:])
