"""Is it always the same train? Lateness train by train on the New Haven Line (F369)   python -m augur.mnrtrains days | check | practice | exam
Plan: research/mnrtrains/PLAN.md. Late list: data.ny.gov crxu-7hda; timetables: the railroad's GTFS files kept by the Internet Archive."""
import gzip, io, json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "mnr"; R = Path("research/mnrtrains"); ROUTES = {"3": "New Haven", "4": "New Canaan", "5": "Danbury", "6": "Waterbury"}


def opened(f):
    b = f.read_bytes(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; return zipfile.ZipFile(io.BytesIO(b))


def timetable(f):
    """one row per train and day of one timetable file"""
    z = opened(f); r = lambda n: pd.read_csv(z.open(n), dtype=str); n = z.namelist(); t = r("trips.txt"); rt = r("routes.txt"); t = t.merge(rt[["route_id", "route_long_name"]], on="route_id"); t = t[t.route_long_name.isin(ROUTES.values())]
    s = r("stops.txt"); st = set(s[s.stop_name.str.strip().str.lower() == "stamford"].stop_id); x = r("stop_times.txt"); x = x[x.trip_id.isin(t.trip_id)].copy(); x["q"] = x.stop_sequence.astype(int); mm = lambda c: c.str.split(":").str[0].astype(int) * 60 + c.str.split(":").str[1].astype(int); x["dep"], x["arr"] = mm(x.departure_time), mm(x.arrival_time); x = x.sort_values(["trip_id", "q"]); g = x.groupby("trip_id"); a = g.agg(dep=("dep", "first"), arr=("arr", "last"), first=("stop_id", "first"), last=("stop_id", "last"), stops=("q", "size")).join(x[x.stop_id.isin(st)].drop_duplicates("trip_id").set_index("trip_id")[["dep"]].rename(columns=dict(dep="stam"))); nm = s.set_index("stop_id").stop_name; a["first"], a["last"] = a["first"].map(nm), a["last"].map(nm); t = t.merge(a, left_on="trip_id", right_index=True)
    P = []
    if "calendar.txt" in n:
        c = r("calendar.txt"); W = c[["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]].values == "1"
        for i, (sid, u, v) in enumerate(zip(c.service_id, pd.to_datetime(c.start_date), pd.to_datetime(c.end_date))): d = pd.date_range(u, v); d = d[W[i][d.weekday]]; P.append(pd.DataFrame(dict(service_id=sid, day=d)))
    base = pd.concat(P) if P else pd.DataFrame(dict(service_id=pd.Series(dtype=str), day=pd.Series(dtype="datetime64[ns]")))
    if "calendar_dates.txt" in n: c = r("calendar_dates.txt"); c["day"] = pd.to_datetime(c.date); off = c[c.exception_type == "2"][["service_id", "day"]].assign(o=1); base = base.merge(off, how="left"); base = pd.concat([base[base.o.isna()].drop(columns="o"), c[c.exception_type == "1"][["service_id", "day"]]]).drop_duplicates()
    o = t.merge(base, on="service_id"); o["train"] = pd.to_numeric(o.trip_short_name, errors="coerce"); return o[["day", "train", "route_long_name", "direction_id", "dep", "arr", "stam", "first", "last", "stops"]].dropna(subset=["train"]).drop_duplicates(["day", "train"])


def days():
    F = sorted(f for f in D.glob("g_*.zip")); S = {}
    for f in F:
        try: S[pd.Timestamp(f.stem[2:10])] = timetable(f)
        except Exception as e: print(f.name, "not usable:", repr(e)[:80]); continue
        x = S[pd.Timestamp(f.stem[2:10])]; print(f.name, x.day.min().date(), x.day.max().date(), len(x), "trains a weekday", round(x[x.day.dt.weekday < 5].groupby("day").size().median()), flush=True)
    S[pd.Timestamp("2026-12-27")] = timetable(D / "gtfs.zip"); caps = sorted(S); al = pd.date_range("2022-07-01", "2026-12-31"); have = {k: dict(tuple(S[k].groupby("day"))) for k in caps}; out = []
    for d in al:
        c = [k for k in caps if k <= d and d in have[k]][::-1] or [k for k in caps if d in have[k]]      # the newest file of that day, else the first one that covers it
        if c: out.append(have[c[0]][d].assign(file=c[0]))
    o = pd.concat(out); o.to_parquet(D / "days.parquet"); return o


def late():
    v = pd.read_csv(D / "crxu-7hda.csv"); v["day"] = pd.to_datetime(v.service_date); v["m"] = pd.to_numeric(v.minutes_late, errors="coerce"); v["bad"] = (v.status != "Late") | (v.m >= 6); return v


def check():
    """trains counted from the timetables beside the railroad's own monthly count"""
    o = pd.read_parquet(D / "days.parquet"); s = pd.read_csv(D / "jt9p-47ua.csv"); s["mon"] = s.month.str[:7]; s = s[s.line.astype(str).str.contains("New Haven")].groupby("mon")[["scheduled"]].sum(); o["mon"] = o.day.dt.strftime("%Y-%m"); g = o.groupby("mon").agg(ours=("train", "size"), days=("day", "nunique")).join(s, how="outer").dropna(); g["ratio"] = (g.ours / g.scheduled).round(3); v = late(); v = v[v.branch.isin(["New Haven Mainline", "New Canaan", "Danbury", "Waterbury"])]; m = v.merge(o[["day", "train"]].assign(k=1), on=["day", "train"], how="left"); g["late_found"] = m.assign(mon=m.day.dt.strftime("%Y-%m")).groupby("mon").k.apply(lambda x: round(float(x.notna().mean()), 3)); return g


def table():
    """one row per day and train that stops at Stamford: bad or not, and what the lists of days up to t - 8 say"""
    o = pd.read_parquet(D / "days.parquet"); g = check(); ok = g.index[(g.ratio - 1).abs() <= .03]; o["mon"] = o.day.dt.strftime("%Y-%m"); o = o[o.stam.notna() & (o.day >= "2024-12-01") & (o.day <= "2026-12-20")].copy(); o["good_month"] = o.mon.isin(ok)
    v = late(); v = v[v.bad].drop_duplicates(["day", "train"]); o = o.merge(v[["day", "train"]].assign(bad=1), on=["day", "train"], how="left"); o["bad"] = o.bad.fillna(0.); inb = o["last"].str.contains("Grand Central"); we = o.day.dt.weekday >= 5
    o["inb"] = inb * 1; o["period"] = np.where(we, "weekend", np.where(inb & o.arr.between(360, 600), "am", np.where(~inb & o.dep.between(960, 1200), "pm", "off"))); o["grp"] = o.period + np.where(inb, "_in", "_out"); o = o.sort_values(["day", "train"]).reset_index(drop=True)
    B, T = o.pivot(index="day", columns="train", values="bad"), o.pivot(index="day", columns="train", values="dep"); dd = B.index; b, z = B.values, T.values; c = {x: i for i, x in enumerate(B.columns)}; n365, s365 = np.full(len(o), np.nan), np.full(len(o), np.nan); base = np.full(len(o), np.nan); G = o.groupby(["day", "grp"]).bad.agg(["sum", "size"]).unstack().fillna(0); pos = o.groupby("day").indices
    for i, d in enumerate(dd):
        w = (dd >= d - pd.Timedelta(days=365)) & (dd <= d - pd.Timedelta(days=8)); q = (dd >= d - pd.Timedelta(days=90)) & (dd <= d - pd.Timedelta(days=8))
        if q.sum() < 30: continue
        same = np.abs(z[w] - z[i]) <= 10; x = np.where(same, b[w], np.nan); N, S = np.isfinite(x).sum(0), np.nansum(x, 0); I = pos[d]; j = [c[k] for k in o.train.values[I]]; n365[I], s365[I] = N[j], S[j]; h = G[q].sum(); r = (h["sum"] + .5) / (h["size"] + 20); base[I] = r.reindex(o.grp.values[I]).values
    o["n"], o["s"], o["line"] = n365, s365, base; o = o[o.line.notna() & (o.line > 0)].reset_index(drop=True); return o


def auc(y, p): r = pd.Series(p).rank().values; m = y.sum(); return float((r[y == 1].sum() - m * (m + 1) / 2) / (m * (len(y) - m)))


def ll(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def gain(o, a, b, n=4000):
    """better log score of a against b in percent, whole days drawn again"""
    t = pd.DataFrame(dict(a=ll(o.bad.values, a), b=ll(o.bad.values, b), d=o.day.values)).groupby("d").sum(); i = np.random.default_rng(0).integers(0, len(t), (n, len(t))); q = 1 - t.a.values[i].sum(1) / t.b.values[i].sum(1); return [round(100 * float(x), 2) for x in (1 - t.a.sum() / t.b.sum(), *np.quantile(q, [.025, .975]))]


def tenth(o, p):
    k = pd.Series(p, o.index).groupby(o.day).rank(pct=True); f = lambda m: round(100 * float(o.bad[m].mean()), 1); return dict(worst=f(k > .9), all=f(k > 0), best_half=f(k <= .5))


def report(o, P):
    d = o.groupby("day").bad.mean(); calm = o.day.isin(d.index[d <= d.quantile(.95)]); r = dict(days=int(o.day.nunique()), rows=len(o), trains=int(o.train.nunique()), bad=round(100 * float(o.bad.mean()), 2))
    for k, p in P.items():
        r[k] = dict(auc=round(auc(o.bad.values, p), 3), tenth=tenth(o, p))
        if k != "line": r[k].update(gain=gain(o, p, P["line"]), calm=gain(o[calm], p[calm.values], P["line"][calm.values]), calm_auc=round(auc(o.bad.values[calm], p[calm.values]), 3), said=round(100 * float(p.mean()), 2))
    r["line"]["calm_auc"] = round(auc(o.bad.values[calm], P["line"][calm.values]), 3); return r


def history():
    """every Stamford train and day since September 2022, bad or not; between two timetables a train counts as running when number, weekday and time (10 minutes) are the same before and after"""
    o = pd.read_parquet(D / "days.parquet"); o = o[o.stam.notna()]; T = pd.Timestamp
    def gap(a, b, m0, m1):
        f = lambda z: z.assign(wd=z.day.dt.weekday).groupby(["train", "wd"]).agg(dep=("dep", "median")); j = f(o[o.day.between(*map(T, m0))]).join(f(o[o.day.between(*map(T, m1))]), lsuffix="0", rsuffix="1", how="inner"); j = j[(j.dep0 - j.dep1).abs() <= 10].reset_index(); d = pd.DataFrame(dict(day=pd.date_range(a, b))); d["wd"] = d.day.dt.weekday; return d.merge(j[["train", "wd", "dep0"]].rename(columns=dict(dep0="dep")), on="wd")[["day", "train", "dep"]]
    h = pd.concat([o[["day", "train", "dep"]], gap("2023-05-14", "2023-08-21", ("2023-04-01", "2023-05-13"), ("2023-08-22", "2023-09-30")), gap("2023-10-08", "2024-11-26", ("2023-09-01", "2023-10-07"), ("2024-12-01", "2025-01-15"))]).drop_duplicates(["day", "train"]); v = late(); v = v[v.bad].drop_duplicates(["day", "train"]); h = h.merge(v[["day", "train"]].assign(bad=1), on=["day", "train"], how="left"); h["bad"] = h.bad.fillna(0.); return h[(h.day >= "2022-09-15") & (h.day <= "2026-12-20")]


def fore(E, half=365, k1=4, k2=8, wide=30.):
    """hour: how often trains at that hour, direction and kind of day went wrong against the whole line, last year counting most; own: the same pulled to the one train's record. Both times the line's share of the last 90 days"""
    h = history(); B, Z = h.pivot(index="day", columns="train", values="bad"), h.pivot(index="day", columns="train", values="dep"); dd = B.index; b, z = B.values, Z.values; c = {x: i for i, x in enumerate(B.columns)}; m = np.nanmean(b, 1); hour, own = np.zeros(len(E)), np.zeros(len(E)); G = E.grp.astype(object).values.astype("U20")
    for d, I in E.groupby("day").indices.items():
        w = np.where(dd <= d - pd.Timedelta(days=8))[0]; wt = .5 ** ((d - dd[w]).days.values / half); j = [c[k] for k in E.train.values[I]]; x = np.where(np.abs(z[w][:, j] - E.dep.values[I]) <= 10, b[w][:, j], np.nan); S = np.nansum(x * wt[:, None], 0); X = (np.isfinite(x) * (wt * m[w])[:, None]).sum(0); s = E.stam.values[I]; near = (G[I][:, None] == G[I][None, :]) * np.exp(-((s[:, None] - s[None, :]) / wide) ** 2 / 2); nb = (near @ S + k2) / (near @ X + k2); q = (dd <= d - pd.Timedelta(days=8)) & (dd > d - pd.Timedelta(days=98)); lev = np.nanmean(b[q]); hour[I] = lev * nb; own[I] = lev * (S + k1 * nb) / (X + k1)
    return np.clip(hour, 5e-4, .5), np.clip(own, 5e-4, .5)


def score(o):
    hour, own = fore(o); r = report(o, dict(line=o.line.values, hour=hour, own=own)); r["own_adds"] = gain(o, own, hour); wd = o.period != "weekend"; f = lambda m: [round(100 * float(o.bad[m].mean()), 1), int(m.sum())]; h = o.stam // 60; r["to New York, weekday, at Stamford"] = {int(k): f(wd & (o.inb == 1) & (h == k)) for k in range(5, 12)}; r["from New York, weekday, at Stamford"] = {int(k): f(wd & (o.inb == 0) & (h == k)) for k in range(15, 24)}
    a = o[wd].groupby("train").agg(b=("bad", "mean"), n=("bad", "size")); r["commuter trains with 150 days or more"] = [int((a.n >= 150).sum()), round(100 * float(a.b[a.n >= 150].max()), 1)]; r["days with at least one bad train"] = round(100 * float(o.groupby("day").bad.max().mean())); s = o.groupby("day").bad.sum().sort_values(ascending=False); r["share of all bad trains on the worst tenth of days"] = round(100 * float(s.head(len(s) // 10).sum() / s.sum())); return r


def practice():
    o = table(); o = o[(o.day >= "2025-03-01") & (o.day <= "2025-12-31") & o.good_month].reset_index(drop=True); r = score(o); (R / "practice.json").write_text(json.dumps(r, indent=1)); return r


def covered():
    """days whose late trains are in the timetable we have (90% or more)"""
    o = pd.read_parquet(D / "days.parquet"); v = late(); v = v[v.branch.isin(["New Haven Mainline", "New Canaan", "Danbury"]) & v.day.isin(o.day.unique())].drop_duplicates(["day", "train"]).merge(o[["day", "train"]].assign(k=1), on=["day", "train"], how="left"); q = v.groupby("day").k.apply(lambda x: x.notna().mean()); return sorted(set(o.day.unique()) - set(q.index[q < .9]))


def exam():
    """2026, opened once; nothing is learned from it but the lists of days up to t - 8"""
    o = table(); o = o[(o.day >= "2026-01-01") & (o.day <= "2026-12-20")]; a = o[o.day.isin(covered())].reset_index(drop=True); r = score(a); r["months"] = {k: int(x) for k, x in a.groupby("mon").day.nunique().items()}; r["old rule"] = score(o[o.good_month].reset_index(drop=True)); (R / "exam.json").write_text(json.dumps(r, indent=1)); return r


def group(o):
    inb = o["last"].str.contains("Grand Central"); we = o.day.dt.weekday >= 5; o["inb"] = inb * 1; o["period"] = np.where(we, "weekend", np.where(inb & o.arr.between(360, 600), "am", np.where(~inb & o.dep.between(960, 1200), "pm", "off"))); o["grp"] = o.period + np.where(inb, "_in", "_out"); return o


def coming(first, last):
    """forecast for days to come, from the present timetable and every list entry on file"""
    g = timetable(D / "gtfs.zip"); g = group(g[g.stam.notna() & g.day.between(first, last)].copy()).sort_values(["day", "train"]).reset_index(drop=True); h = history(); new = g[~g.train.isin(h.train.unique())]
    real = globals()["history"]; h2 = pd.concat([h, pd.DataFrame(dict(day=[h.day.min()] * new.train.nunique(), train=new.train.unique(), dep=-999, bad=np.nan))]) if len(new) else h; globals()["history"] = lambda: h2
    try: g["hour"], g["own"] = fore(g)
    finally: globals()["history"] = real
    y = h[h.day > h.day.max() - pd.Timedelta(days=365)]; k = g[["train", "dep"]].assign(we=g.day.dt.weekday >= 5).drop_duplicates(); y = y.assign(we=y.day.dt.weekday >= 5); ok = set(covered()); y = y[y.day.isin(ok)]; m = k.merge(y, on=["train", "we"], suffixes=("", "_y")); m = m[(m.dep - m.dep_y).abs() <= 10]; v = late(); v = v[v.bad].drop_duplicates(["day", "train"]); m = m.merge(v[["day", "train", "m"]], on=["day", "train"], how="left"); s = m.groupby(["train", "dep", "we"]).agg(n=("bad", "size"), late=("bad", "sum"), typical=("m", "median")).reset_index(); g["we"] = g.day.dt.weekday >= 5; return g.merge(s, on=["train", "dep", "we"], how="left")


def seal(month):
    """chances for every Stamford train of a month to come, locked"""
    import hashlib
    a = pd.Timestamp(month + "-01"); g = coming(a, a + pd.offsets.MonthEnd(0)); out = Path("ledger/mnrtrains"); out.mkdir(exist_ok=True); f = out / f"trains_{month}.csv"; assert not f.exists(), "already sealed"; g[["day", "train", "inb", "stam", "period", "hour", "own"]].round(5).to_csv(f, index=False)
    L = dict(month=month, rows=len(g), trains=int(g.train.nunique()), list_until=str(late().day.max().date()), sha256=hashlib.sha256(f.read_bytes()).hexdigest(), claims=["worst tenth of trains by forecast: at least 1.7 times the average share of bad days", "area under the curve at least .60", "weekday trains to New York passing Stamford 7:00 to 8:59 at least 1.6 times as often bad as those from 5:00 to 5:59"], score="when the list covers the month: python -m augur.mnrtrains later " + month); (out / f"seal_{month}.json").write_text(json.dumps(L, indent=1)); return L


def later(month):
    import hashlib
    f = Path(f"ledger/mnrtrains/trains_{month}.csv"); L = json.loads(Path(f"ledger/mnrtrains/seal_{month}.json").read_text()); assert hashlib.sha256(f.read_bytes()).hexdigest() == L["sha256"], "sealed file was changed"; g = pd.read_csv(f, parse_dates=["day"]); v = late(); assert v.day.max() >= g.day.max(), "the list does not cover the month yet"
    v = v[v.bad].drop_duplicates(["day", "train"]); g = g.merge(v[["day", "train"]].assign(bad=1.), on=["day", "train"], how="left"); g["bad"] = g.bad.fillna(0.); wd = (g.period != "weekend") & (g.inb == 1); s = lambda a, b: float(g.bad[wd & g.stam.between(a, b)].mean()); x = tenth(g, g.own.values); u = auc(g.bad.values, g.own.values); r = dict(bad=round(100 * float(g.bad.mean()), 2), said=round(100 * float(g.own.mean()), 2), auc=round(u, 3), tenth=x, early=round(100 * s(300, 359), 1), rush=round(100 * s(420, 539), 1), claims=[x["worst"] >= 1.7 * x["all"], u >= .60, s(420, 539) >= 1.6 * s(300, 359)]); (R / f"later_{month}.json").write_text(json.dumps(r, indent=1)); return r


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "days": o = days(); print(len(o), o.day.nunique())
    elif a[0] == "check": print(check().to_string())
    elif a[0] == "practice": print(json.dumps(practice()))
    elif a[0] == "exam": print(json.dumps(exam()))
    elif a[0] == "seal": print(json.dumps(seal(a[1])))
    elif a[0] == "later": print(json.dumps(later(a[1])))
