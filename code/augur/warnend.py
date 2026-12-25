"""F322: does a weather warning end when it says, and how often does a watch come true?   python -m augur.warnend get 2016 ... 2021"""
import io, struct, sys, time, urllib.request, zipfile
from pathlib import Path
from .paths import DATA

D = DATA / "warnend"; U = "https://mesonet.agron.iastate.edu/pickup/wwa/"


class Far(io.RawIOBase):
    """a zip file on the server, read in pieces: only the table is loaded, not the maps"""
    def __init__(s, u): s.u, s.p, s.n = u, 0, int(urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=60).headers["Content-Length"])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = [0, s.p, s.n][w] + o; return s.p
    def readinto(s, b):
        if s.p >= s.n: return 0
        e = min(s.n, s.p + max(len(b), 1)) - 1; time.sleep(1.5); d = urllib.request.urlopen(urllib.request.Request(s.u, headers={"Range": f"bytes={s.p}-{e}"}), timeout=120).read(); b[:len(d)] = d; s.p += len(d); return len(d)


def dbf(b):
    import pandas as pd
    n, h, r = struct.unpack("<IHH", b[4:12]); F, o = [], 1
    for i in range(32, h - 1, 32): F.append((b[i:i + 11].split(b"\0")[0].decode(), o, b[i + 16])); o += b[i + 16]
    import numpy as np
    a = np.frombuffer(b, dtype=np.dtype({"names": [f for f, _, _ in F], "formats": [f"S{w}" for _, _, w in F], "offsets": [o for _, o, _ in F], "itemsize": r}), count=n, offset=h); return pd.DataFrame({f: pd.Series(a[f]).str.decode("latin1").str.strip() for f, _, _ in F})


def get(*Y):
    D.mkdir(parents=True, exist_ok=True)
    for y in Y:
        f = D / f"{y}.parquet"
        if f.exists(): continue
        z = zipfile.ZipFile(io.BufferedReader(Far(f"{U}{y}_all.zip"), 8 << 20)); n = next(x for x in z.namelist() if x.endswith(".dbf")); x = dbf(z.read(n)); x.to_parquet(f); print(y, len(x), flush=True); time.sleep(20)


KIND = {"FL.W": "River flood warning", "FA.W": "Flood warning (areal)", "FA.Y": "Flood advisory", "FF.W": "Flash flood warning", "FF.A": "Flood watch (flash)", "FA.A": "Flood watch", "SV.W": "Severe thunderstorm warning", "TO.W": "Tornado warning", "SV.A": "Severe thunderstorm watch", "TO.A": "Tornado watch", "WS.W": "Winter storm warning", "WS.A": "Winter storm watch", "WW.Y": "Winter weather advisory", "BZ.W": "Blizzard warning", "IS.W": "Ice storm warning", "LE.W": "Lake effect snow warning", "WI.Y": "Wind advisory", "HW.W": "High wind warning", "HW.A": "High wind watch", "FG.Y": "Dense fog advisory", "HT.Y": "Heat advisory", "EH.W": "Extreme heat warning", "EH.A": "Extreme heat watch", "XH.W": "Extreme heat warning", "XH.A": "Extreme heat watch", "WC.Y": "Cold advisory", "WC.W": "Extreme cold warning", "CW.Y": "Cold advisory", "EC.W": "Extreme cold warning", "FR.Y": "Frost advisory", "FZ.W": "Freeze warning", "FZ.A": "Freeze watch", "CF.Y": "Coastal flood advisory", "CF.W": "Coastal flood warning", "CF.A": "Coastal flood watch", "FW.W": "Red flag warning", "FW.A": "Fire weather watch", "SU.Y": "High surf advisory", "DU.Y": "Dust advisory", "AS.Y": "Air stagnation advisory"}


def rows(*Y):
    """one row per county or zone and notice: said = first stated end, end = real end, both in minutes from the first issue"""
    import pandas as pd
    x = pd.concat([pd.read_parquet(D / f"{y}.parquet").query("GTYPE=='C'").assign(year=int(y)) for y in Y], ignore_index=True); x["k"] = x.PHENOM + "." + x.SIG
    for c in ("ISSUED", "EXPIRED", "INIT_ISS", "INIT_EXP"): x[c] = pd.to_datetime(x[c], format="%Y%m%d%H%M", errors="coerce")
    x["said"] = (x.INIT_EXP - x.INIT_ISS).dt.total_seconds() / 60; x["end"] = (x.EXPIRED - x.INIT_ISS).dt.total_seconds() / 60; return x.drop(columns=["GTYPE", "AREA_KM2", "WINDTAG", "HAILTAG", "TORNTAG", "DAMAGTAG", "POLY_BEG", "POLY_END"])


def events(x):
    """one row per notice (office, kind, number): the areas of the first notice, the one that lasts longest decides"""
    import numpy as np
    i = ["year", "WFO", "k", "ETN"]; f = x.groupby(i).INIT_ISS.transform("min"); q = x[(x.INIT_ISS - f).dt.total_seconds() <= 300]; e = q.groupby(i).agg(iss=("INIT_ISS", "min"), begin=("ISSUED", "min"), said=("said", "max"), end=("end", "max"), last=("STATUS", "last"), up=("STATUS", lambda v: (v == "UPG").all()), n=("NWS_UGC", "nunique"), ugc=("NWS_UGC", "min"), point=("HV_NWSLI", "max")).reset_index()
    e["open"] = e.said >= 14 * 1440; d = e.end - e.said; e["what"] = np.select([e.up, d < -15, d <= 15], ["replaced", "early", "on time"], "extended"); e["over"] = d <= 15; e["ratio"] = e.end / e.said.clip(lower=1); return e


def look(e, least=150):
    import pandas as pd
    q = e[~e.open]; g = q.groupby("k"); t = pd.DataFrame(dict(n=g.size(), hours=(g.said.median() / 60).round(1), over=g.over.mean(), early=g.what.apply(lambda v: (v == "early").mean()), on=g.what.apply(lambda v: (v == "on time").mean()), replaced=g.what.apply(lambda v: (v == "replaced").mean()), extended=g.what.apply(lambda v: (v == "extended").mean()))); z = q[q.what == "extended"]; t["longer_h"] = ((z.end - z.said).groupby(z.k).median() / 60).round(1); w = q[q.what == "early"]; t["sooner_h"] = ((w.said - w.end).groupby(w.k).median() / 60).round(1); t["open"] = e.groupby("k").open.mean(); t = t[t.n >= least].sort_values("n", ascending=False).round(2); t.insert(0, "name", [KIND.get(k, "") for k in t.index]); return t


TRUE = {"WS.A": (["WS.W", "BZ.W", "IS.W", "LE.W"], ["WW.Y", "LE.Y", "BS.Y"]), "BZ.A": (["BZ.W", "WS.W"], ["WW.Y"]), "LE.A": (["LE.W", "WS.W", "BZ.W"], ["WW.Y", "LE.Y"]), "HW.A": (["HW.W"], ["WI.Y"]), "CF.A": (["CF.W"], ["CF.Y"]), "FZ.A": (["FZ.W", "HZ.W"], ["FR.Y"]), "HZ.A": (["HZ.W", "FZ.W"], ["FR.Y"]), "EH.A": (["EH.W"], ["HT.Y"]), "XH.A": (["XH.W"], ["HT.Y"]), "WC.A": (["WC.W"], ["WC.Y"]), "EC.A": (["EC.W"], ["CW.Y"]), "FW.A": (["FW.W"], []), "TO.A": (["TO.W"], ["SV.W"]), "SV.A": (["SV.W", "TO.W"], [])}


def watches(x):
    """each area under a watch: a matching warning (true), else a lesser notice, issued there from the watch's issue to its stated end and beginning by then"""
    import numpy as np, pandas as pd
    out = []
    for k, (hard, soft) in TRUE.items():
        w = x[x.k == k].sort_values("INIT_ISS").copy()
        if not len(w): continue
        w["till"] = w[["INIT_EXP", "ISSUED"]].max(axis=1)
        for name, S in (("true", hard), ("less", soft)):
            q = x[x.k.isin(S)]; G = {u: np.sort(g.values) for u, g in q.groupby("NWS_UGC").INIT_ISS}; w[name] = [False if u not in G else bool(((G[u] >= np.datetime64(a)) & (G[u] <= np.datetime64(b))).any()) for u, a, b in zip(w.NWS_UGC, w.INIT_ISS, w.till)]
        out.append(w)
    w = pd.concat(out); w["less"] &= ~w.true; w["event"] = w.year.astype(str) + w.WFO + w.k + w.ETN; return w


def watchlook(w, least=100):
    import numpy as np, pandas as pd
    r = np.random.default_rng(1)
    def span(q):
        g = q.groupby("event").true.agg(["sum", "size"]).values; m = [(lambda v: v[0] / v[1])(g[r.integers(0, len(g), len(g))].sum(0)) for _ in range(500)]; return "%.2f-%.2f" % tuple(np.percentile(m, [2.5, 97.5]))
    return pd.DataFrame([dict(k=k, name=KIND.get(k, ""), watches=q.event.nunique(), areas=len(q), true=round(q.true.mean(), 3), range=span(q), less=round(q.less.mean(), 3), nothing=round(1 - q.true.mean() - q.less.mean(), 3)) for k, q in w.groupby("k") if len(q) >= least])


def followers(x, kinds=("TO.W", "SV.W", "FF.W", "FA.W", "FA.Y", "FG.Y", "WI.Y", "WW.Y", "WS.W", "HT.Y", "CF.Y"), gap=30):
    """per county: does another notice of the same kind (or, for a tornado or storm warning, either of the two) with a new number take over, from the issue of the first to `gap` minutes after its end, and last longer?"""
    import numpy as np, pandas as pd
    out = []
    for k in kinds:
        same = {"TO.W": ["TO.W"], "SV.W": ["SV.W", "TO.W"]}.get(k, [k]); q = x[x.k == k].sort_values("INIT_ISS"); G = {u: (g.INIT_ISS.values, g.EXPIRED.values) for u, g in x[x.k.isin(same)].sort_values("INIT_ISS").groupby("NWS_UGC")}; n = 0; g30 = np.timedelta64(gap, "m")
        for u, i, e in zip(q.NWS_UGC, q.INIT_ISS.values, q.EXPIRED.values): I, X = G[u]; a, b = np.searchsorted(I, i, "right"), np.searchsorted(I, e + g30, "right"); n += bool((X[a:b] > e + np.timedelta64(5, "m")).any())
        out.append(dict(k=k, name=KIND[k], counties=len(q), again=round(n / max(1, len(q)), 3)))
    return pd.DataFrame(out)


def forecast(e, first, last, kinds=None):
    """year by year: chance that a notice is over by its first stated end, learned from earlier years; beside it the past share by kind and length"""
    import lightgbm as lgb, numpy as np, pandas as pd
    q = e[~e.open & ~e.up & e.k.isin(kinds or list(KIND)) & ~e.k.isin(["TO.W", "SV.W"]) & (e.k.str[-1] != "A")].reset_index(drop=True); q["len"] = pd.cut(q.said / 60, [-1, 2, 4, 8, 14, 26, 50, 1e4], labels=False); F = pd.DataFrame(dict(k=q.k.astype("category").cat.codes, w=q.WFO.astype("category").cat.codes, said=q.said / 60, lead=(q.begin - q.iss).dt.total_seconds() / 3600, hour=q.iss.dt.hour, endhour=(q.iss + pd.to_timedelta(q.said, unit="m")).dt.hour, month=q.iss.dt.month, n=q.n)); out = []
    for y in range(first, last + 1):
        tr, te = (q.year < y).values, (q.year == y).values; M = [lgb.train(dict(objective="binary", learning_rate=.05, num_leaves=31, min_data_in_leaf=60, feature_fraction=.7, bagging_fraction=.7, bagging_freq=1, lambda_l2=10, cat_smooth=30, num_threads=2, verbose=-1, seed=s), lgb.Dataset(F[tr], q.over[tr], categorical_feature=["k", "w"]), 250) for s in range(2)]; g = q[tr].groupby(["k", "len"]).over.agg(["sum", "size"]); kk = q[tr].groupby("k").over.mean(); i = pd.MultiIndex.from_frame(q.loc[te, ["k", "len"]]); r = g.reindex(i).fillna(0); m = q.loc[te, "k"].map(kk).fillna(q.over[tr].mean()).values; out.append(q[te].assign(p=np.mean([b.predict(F[te], num_threads=2) for b in M], axis=0), base=(r["sum"].values + 20 * m) / (r["size"].values + 20)))
    return pd.concat(out)


def judge(W):
    import numpy as np, pandas as pd
    a, b = (W.base - W.over) ** 2, (W.p - W.over) ** 2; g = pd.DataFrame(dict(a=a, b=b)).groupby([W.WFO, W.iss.dt.to_period("M")]).sum().values; r = np.random.default_rng(1); B = [1 - (lambda s: s[1] / s[0])(g[r.integers(0, len(g), len(g))].sum(0)) for _ in range(500)]; print(len(W), "notices | squared error, past share by kind and length", round(a.mean(), 4), "ours", round(b.mean(), 4), "better by", round(1 - b.sum() / a.sum(), 3), np.percentile(B, [2.5, 97.5]).round(3)); print(W.groupby(pd.cut(W.p, [0, .4, .5, .6, .7, .8, .9, .95, 1])).agg(n=("p", "size"), said=("p", "mean"), was=("over", "mean")).round(3).to_string())


def part(y, last="2026-12-20"):
    """one exam year: notices and watches, kept in files so that the years can be made at the same time"""
    y = int(y); x = rows(y); x = x[x.INIT_ISS < pd_day(last)]; e = events(x); e.to_parquet(D / f"exam_events_{y}.parquet"); w = watches(x); w[["year", "WFO", "k", "ETN", "NWS_UGC", "true", "less", "event"]].to_parquet(D / f"exam_watch_{y}.parquet"); print(y, len(e), "notices", len(w), "watch areas", round(float(x.INIT_EXP.isna().mean()), 4), "without a first end", flush=True)


def pd_day(d):
    import pandas as pd
    return pd.Timestamp(d) + pd.Timedelta(days=1)


def exam(first=2022, last=2026, old="events_1621", save="research/warnend/exam.json"):
    """the ten claims of PLAN.md from the parts"""
    import json
    import numpy as np, pandas as pd
    Y = range(int(first), int(last) + 1); e = pd.concat([pd.read_parquet(D / f"exam_events_{y}.parquet") for y in Y], ignore_index=True); w = pd.concat([pd.read_parquet(D / f"exam_watch_{y}.parquet") for y in Y], ignore_index=True); q = e[~e.open]; r = np.random.default_rng(1)
    def share(k):
        """share over by the first end, 95% range over offices and months"""
        z = q[q.k == k]; g = z.groupby([z.WFO, z.iss.dt.to_period("M")]).over.agg(["sum", "size"]).values.astype(float); m = [(lambda v: v[0] / v[1])(g[r.integers(0, len(g), len(g))].sum(0)) for _ in range(1000)]; x = z[z.what == "extended"]; return dict(n=len(z), over=round(float(z.over.mean()), 3), range=np.percentile(m, [2.5, 97.5]).round(3).tolist(), early=round(float((z.what == "early").mean()), 3), longer_hours=round(float(((x.end - x.said) / 60).median()), 1), longer_10_90=((x.end - x.said) / 60).quantile([.1, .9]).round(1).tolist(), by_year={int(y): round(float(v), 3) for y, v in z.groupby("year").over.mean().items()})
    R = dict(notices=len(e), by_year={int(y): int(n) for y, n in e.year.value_counts().sort_index().items()}, ends={f"{k} {KIND.get(k, '')}".strip(): share(k) for k in q.k.value_counts().index if (q.k == k).sum() >= 300}, watches=json.loads(watchlook(w).to_json(orient="records")), watch_by_year={k: {int(y): round(float(v), 3) for y, v in g.groupby("year").true.mean().items()} for k, g in w.groupby("k") if len(g) > 1000})
    A = pd.concat([pd.read_parquet(D / f"{old}.parquet"), e], ignore_index=True); W = forecast(A, int(first), int(last)); W.to_parquet(D / "exam_forecast.parquet"); a, b = (W.base - W.over) ** 2, (W.p - W.over) ** 2; g = pd.DataFrame(dict(a=a, b=b)).groupby([W.WFO, W.iss.dt.to_period("M")]).sum().values; B = [1 - (lambda s: s[1] / s[0])(g[r.integers(0, len(g), len(g))].sum(0)) for _ in range(1000)]; R["forecast"] = dict(n=len(W), better=round(float(1 - b.sum() / a.sum()), 4), range=np.percentile(B, [2.5, 97.5]).round(4).tolist())
    ct = q[q.ugc.str.startswith("CT")]; R["Connecticut (notices whose first area is there)"] = {k: [len(z), round(float(z.over.mean()), 2)] for k, z in ct.groupby("k") if len(z) >= 20}; cw = w[w.NWS_UGC.str.startswith("CT")]; R["Connecticut watches, areas"] = {k: [len(z), round(float(z.true.mean()), 2)] for k, z in cw.groupby("k") if len(z) >= 20}; Path(save).write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps(R))


SAME = {"TO.W": ["TO.W"], "SV.W": ["SV.W", "TO.W"], "FF.W": ["FF.W"], "FA.W": ["FA.W"], "FL.W": ["FL.W"], "WS.W": ["WS.W", "BZ.W", "IS.W"], "WW.Y": ["WW.Y", "WS.W", "BZ.W", "IS.W"], "WI.Y": ["WI.Y", "HW.W"], "HW.W": ["HW.W"], "FG.Y": ["FG.Y"], "HT.Y": ["HT.Y", "EH.W", "XH.W"], "CF.Y": ["CF.Y", "CF.W"], "FZ.W": ["FZ.W"]}


def still(*Y, last="2026-12-20"):
    """what people at home notice (written after the exam): is the county or zone still, or within 30 minutes again, under a notice of that kind (or the stronger one) after the first stated end? One line per year and kind"""
    import json
    import numpy as np
    H = np.timedelta64(1, "m")
    for y in Y:
        x = rows(int(y)); x = x[(x.INIT_ISS < pd_day(last)) & (x.said < 14 * 1440)]
        for k, same in SAME.items():
            q = x[x.k == k].drop_duplicates(["WFO", "ETN", "NWS_UGC"]); G = {u: (g.INIT_ISS.values, g.EXPIRED.values, g.ISSUED.values) for u, g in x[x.k.isin(same)].sort_values("INIT_ISS").groupby("NWS_UGC")}; f_ = q.INIT_EXP.values; ext = q.EXPIRED.values > f_ + 15 * H; new = np.zeros(len(q), bool)
            for i, (u, a, f) in enumerate(zip(q.NWS_UGC, q.INIT_ISS.values, f_)): I, X, B = G[u]; j, m = np.searchsorted(I, a, "right"), np.searchsorted(I, f + 30 * H, "right"); new[i] = ((X[j:m] > f + 15 * H) & (B[j:m] <= f + 30 * H)).any()
            up = (q.STATUS == "UPG").values; print(json.dumps(dict(year=int(y), k=k, areas=len(q), extended=round(float(ext.mean()), 4), again=round(float((new & ~ext).mean()), 4), still=round(float((ext | new).mean()), 4), early=round(float((~ext & ~new & ~up & (q.EXPIRED.values < f_ - 15 * H)).mean()), 4), hours=round(float(q.said.median() / 60), 1))), flush=True)


def tables(R="research/warnend"):
    """still_all.jsonl and exam.json put together for the page and the chart"""
    import json
    import pandas as pd
    d = pd.DataFrame([json.loads(l) for l in open(f"{R}/still_all.jsonl", encoding="utf8")]); X = json.load(open(f"{R}/exam.json", encoding="utf8")); lon = {k.split()[0]: v["longer_hours"] for k, v in X["ends"].items()}; out = {}
    for k, g in d.groupby("k"): n = g.areas.sum(); out[k] = dict(name=KIND[k], areas=int(n), still=round(float((g.still * g.areas).sum() / n), 3), by_year=[float(g.still.min()), float(g.still.max())], early=round(float((g.early * g.areas).sum() / n), 3), stated_hours=round(float((g.hours * g.areas).sum() / n), 1), longer_hours=None if k in ("TO.W", "SV.W") else lon.get(k))
    g = pd.concat([pd.read_parquet(D / f"exam_watch_{y}.parquet") for y in range(2022, 2027)]).groupby("k")[["true", "less"]].mean(); W = {w["k"]: w | dict(true=round(float(g.true[w["k"]]), 4), less=round(float(g.less[w["k"]]), 4), nothing=round(float(1 - g.true[w["k"]] - g.less[w["k"]]), 4)) for w in X["watches"]}
    Path(f"{R}/tables.json").write_text(json.dumps(dict(still=out, watches=W), indent=1), encoding="utf8", newline="\n"); return out


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
