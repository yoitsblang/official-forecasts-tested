"""F335: will a hard drive die soon? (plan research/drives/PLAN.md; Claude, 2026-12-26). python -m augur.drives get 2022 2023"""
from __future__ import annotations
import io, json, re, sys, time, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, requests

D = DATA / "drives"; URL = "https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/data_Q{q}_{y}.zip"; UA = {"User-Agent": "augur-research/0.5 (public research)"}
S = {"smart_5_raw": "s5", "smart_187_raw": "s187", "smart_188_raw": "s188", "smart_197_raw": "s197", "smart_198_raw": "s198", "smart_199_raw": "s199", "smart_9_raw": "hours", "smart_194_raw": "temp", "smart_12_raw": "cycles", "smart_192_raw": "s192", "smart_193_raw": "loads"}; FOUR = ["s5", "s187", "s197", "s198"]


def slim(z, y, q):
    """One quarter in one pass: all drives on the first and last day (A), every day on which one of the four fault numbers is above zero (B), all failures with that day's numbers (F)."""
    import pyarrow as pa, pyarrow.csv as pc
    pa.set_cpu_count(4); f = zipfile.ZipFile(z); L = sorted(n for n in f.namelist() if re.search(r"\d{4}-\d\d-\d\d\.csv$", n) and "MACOSX" not in n); A, B, F = [], [], []; base = ["date", "serial_number", "model", "capacity_bytes", "failure"]
    for k, n in enumerate(L):
        b = f.read(n); head = b[:b.index(b"\n")].decode().strip().split(","); use = base + [c for c in S if c in head]
        t = pc.read_csv(pa.BufferReader(b), convert_options=pc.ConvertOptions(include_columns=use, column_types={**{c: pa.float64() for c in S}, "serial_number": pa.string(), "model": pa.string(), "date": pa.string(), "failure": pa.int8()})).to_pandas().rename(columns=S)
        for c in S.values(): t[c] = t[c].astype("float64") if c in t else np.nan
        t["date"] = t.date.str[:10]; F.append(t[t.failure == 1])
        if k in (0, len(L) - 1): A.append(t.assign(edge=int(k > 0)))
        B.append(t.loc[(t[FOUR] > 0).any(axis=1), ["date", "serial_number"] + FOUR])
    for n, X in (("A", A), ("B", B), ("F", F)): pd.concat(X, ignore_index=True).to_parquet(D / f"{n}_{y}Q{q}.parquet")
    return len(L), len(A[0]), sum(map(len, F)), sum(map(len, B))


def get(a, b):
    """Quarter by quarter, one download at a time; the big file goes after reading."""
    for y in range(int(a), int(b) + 1):
        for q in (1, 2, 3, 4):
            if (D / f"F_{y}Q{q}.parquet").exists(): continue
            z = D / "zip" / f"{y}Q{q}.zip"
            for k in range(3):
                try:
                    with requests.get(URL.format(y=y, q=q), headers=UA, stream=True, timeout=(20, 120)) as r:
                        if r.status_code == 404: print(y, q, "not there", flush=True); break
                        r.raise_for_status()
                        with open(z, "wb") as h:
                            for c in r.iter_content(1 << 22): h.write(c)
                    t = time.time(); r = slim(z, y, q); z.unlink(); print(time.strftime("%H:%M"), f"{y}Q{q}", "days, drives on day one, failures, rows with a fault:", *(r if int(a) < 2024 else r[:2]), round(time.time() - t), "s", flush=True); break
                except Exception as e: print(y, q, type(e).__name__, str(e)[:200], flush=True); time.sleep(20)
    print("done", flush=True)


SSD = r"(?i)ssd|^ZA\d|^CT\d+MX|DELLBOSS|MTFD|WDS\d|Micron|SA510"
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
QS = lambda a, b: [f"{y}Q{q}" for y in range(a, b + 1) for q in (1, 2, 3, 4) if (D / f"F_{y}Q{q}.parquet").exists()]


def frame(qs):
    """One row per hard drive and quarter: numbers on the first day, how much they grew since the first day of the quarter before, failed within the quarter or not, left without failing or not."""
    L, prev = [], None
    for q in qs:
        a = pd.read_parquet(D / f"A_{q}.parquet"); a = a[(a.capacity_bytes >= 1e12) & ~a.model.str.contains(SSD, regex=True)]; one, last = a[a.edge == 0].drop_duplicates("serial_number").set_index("serial_number"), set(a[a.edge == 1].serial_number); f = pd.read_parquet(D / f"F_{q}.parquet"); one["failed"] = one.index.isin(f.serial_number).astype(int); one["left"] = (~one.index.isin(last) & (one.failed == 0)).astype(int)
        for c in ("s5", "s187", "s197", "s198", "s199"): one["d" + c] = (one[c] - prev[c].reindex(one.index)) if prev is not None else np.nan
        prev = one; one["q"] = q; L.append(one.reset_index()[["serial_number", "model", "capacity_bytes", "failed", "left", "q"] + list(S.values()) + ["ds5", "ds187", "ds197", "ds198", "ds199"]])
    d = pd.concat(L, ignore_index=True); d["tb"] = (d.capacity_bytes / 1e12).round(1); d["maker"] = np.select([d.model.str.startswith("ST"), d.model.str.contains("WDC|WD"), d.model.str.contains("HGST|Hitachi"), d.model.str.contains("TOSHIBA", case=False)], [0, 1, 2, 3], 4); d["bad"] = (d[FOUR].fillna(0) > 0).sum(axis=1); d["any"] = (d.bad > 0).astype(int); return d


COL = ["rate", "tb", "maker", "hours", "temp", "cycles", "loads", "s5", "s187", "s188", "s197", "s198", "s199", "s192", "ds5", "ds187", "ds197", "ds198", "ds199", "bad"]


def modelrate(tr, te, k=4000):
    m = tr.failed.mean(); g = tr.groupby("model").failed.agg(["sum", "size"]); return te.model.map((g["sum"] + k * m) / (g["size"] + k)).fillna(m).values


def walk(d, qs, back=8, seeds=2):
    import lightgbm as lgb
    A = sorted(d.q.unique()); O = []
    for q in qs:
        i = A.index(q); tr, te = d[d.q.isin(A[max(0, i - back):i])].copy(), d[d.q == q].copy(); m = tr.failed.mean(); te["one"] = m; te["model_rate"] = modelrate(tr, te); g = tr.groupby("any").failed.mean(); te["two"] = te["any"].map(g).values; tr["rate"] = 0.
        for z in tr.q.unique(): o = tr[tr.q != z]; tr.loc[tr.q == z, "rate"] = np.log(modelrate(o if len(o) else tr, tr[tr.q == z]))
        te["rate"] = np.log(te.model_rate); par = dict(objective="binary", learning_rate=.03, num_leaves=15, min_data_in_leaf=300, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=20, verbose=-1, num_threads=6, monotone_constraints=[1 if c in ("rate", "bad", "s187", "s197", "s198") else 0 for c in COL]); M = [lgb.train(dict(par, seed=s), lgb.Dataset(tr[COL], tr.failed), 250) for s in range(seeds)]; te["ours"] = np.mean([x.predict(te[COL]) for x in M], 0); walk.m = M[0]; O.append(te)
    return pd.concat(O, ignore_index=True)


def compare(o, a, b, n=300, seed=5):
    A, B = ll(o[a], o.failed).values, ll(o[b], o.failed).values; r = np.random.default_rng(seed); f = np.flatnonzero(o.failed.values == 1); s = np.flatnonzero(o.failed.values == 0); sa, sb = A[s].sum(), B[s].sum(); g = lambda i: 100 * (1 - (B[f[i]].sum() + sb) / (A[f[i]].sum() + sa)); c = [g(r.integers(0, len(f), len(f))) for _ in range(n)]; return [round(float(g(slice(None))), 2), *np.percentile(c, [2.5, 97.5]).round(2).tolist()]      # nearly all of the noise sits in the few failures


def warnings(qs):
    """Question C: how many of the failed drives had a clean record before? Question B: after the first fault of a clean drive, how many fail in 7, 30, 90 days?"""
    F = pd.concat([pd.read_parquet(D / f"F_{q}.parquet") for q in qs]); F = F[(F.capacity_bytes >= 1e12) & ~F.model.str.contains(SSD, regex=True)].drop_duplicates("serial_number"); F["date"] = pd.to_datetime(F.date); B = pd.concat([pd.read_parquet(D / f"B_{q}.parquet") for q in qs]); B["date"] = pd.to_datetime(B.date); Q0 = pd.Timestamp(pd.Period(qs[0], "Q").start_time); end = pd.Timestamp(pd.Period(qs[-1], "Q").end_time); R = {}
    first = B.sort_values("date").drop_duplicates("serial_number").set_index("serial_number"); f1 = F.serial_number.map(first.date); u = F.date >= Q0 + pd.Timedelta(days=90); R["failures"] = int(u.sum())
    for k in (1, 7, 30, 90): R[f"clean {k} days before"] = round(float((~(f1 <= F.date - pd.Timedelta(days=k)))[u].mean()), 3)
    R["clean on the last day itself"] = round(float((F[FOUR].fillna(0) <= 0).all(axis=1)[u].mean()), 3); R["by maker, clean a day before"] = {n: [int((u & m).sum()), round(float((~(f1 <= F.date - pd.Timedelta(days=1)))[u & m].mean()), 3)] for n, m in (("Seagate", F.model.str.startswith("ST")), ("WDC", F.model.str.contains("WDC")), ("HGST", F.model.str.contains("HGST")), ("Toshiba", F.model.str.contains("TOSHIBA", case=False)))}
    ok = pd.concat([(lambda a: a[(a.edge == 0) & (a.capacity_bytes >= 1e12) & ~a.model.str.contains(SSD, regex=True) & (a[FOUR].fillna(0) <= 0).all(axis=1)][["serial_number"]].assign(day=pd.Timestamp(pd.Period(q, "Q").start_time)))(pd.read_parquet(D / f"A_{q}.parquet")) for q in qs]).drop_duplicates("serial_number").set_index("serial_number").day      # first quarter in which the drive was clean on day one
    e = first[first.index.isin(ok.index)].copy(); e = e[(e.date > ok.reindex(e.index)) & (e.date <= end - pd.Timedelta(days=90))]; fd = F.set_index("serial_number").date.reindex(e.index); gap = (fd - e.date).dt.days; R["first faults"] = len(e); R["fail after the first fault within"] = {k: round(float((gap <= k).mean()), 4) for k in (7, 30, 90)}
    for c in FOUR: v = e[(e[c] > 0) & (e[[x for x in FOUR if x != c]].fillna(0) <= 0).all(axis=1)]; g = gap.reindex(v.index); R[f"first fault only {c}"] = [len(v)] + [round(float((g <= k).mean()), 4) for k in (7, 30, 90)]
    v = e[(e[FOUR] > 0).sum(axis=1) >= 2]; g = gap.reindex(v.index); R["first fault two or more at once"] = [len(v)] + [round(float((g <= k).mean()), 4) for k in (7, 30, 90)]; return R


def report(d, o, qs):
    yr = lambda p: round(100 * (1 - (1 - p) ** 4), 2); s = lambda v: [len(v), int(v.failed.sum()), round(100 * float(v.failed.mean()), 3), yr(float(v.failed.mean()))]; e = d[d.q.isin(o.q.unique())]; R = dict(drive_quarters=len(e), failed=int(e.failed.sum()), left=int(e.left.sum()), all=s(e), clean=s(e[e["any"] == 0]), any_fault=s(e[e["any"] == 1]), faults={int(k): s(v) for k, v in e.groupby("bad")})
    for c in FOUR + ["s188", "s199"]: R[c] = {str(k): s(v) for k, v in e.groupby(pd.cut(e[c], [-1, 0, 1, 8, 100, 1e18]), observed=True)}
    R["grew in the last quarter"] = {c: s(e[e["d" + c] > 0]) for c in FOUR}; R["fault but no growth"] = s(e[(e["any"] == 1) & (e[["d" + c for c in FOUR]].fillna(0) <= 0).all(axis=1) & e.ds5.notna()]); R["age in years"] = {str(k): s(v) for k, v in e.groupby(pd.cut(e.hours / 8766, [-1, .25, 1, 2, 3, 4, 5, 6, 7, 8, 20]), observed=True)}; R["temp"] = {str(k): s(v) for k, v in e.groupby(pd.cut(e.temp, [0, 22, 26, 30, 34, 38, 80]), observed=True)}; R["maker"] = {n: s(e[e.maker == i]) for i, n in enumerate(("Seagate", "WDC", "HGST", "Toshiba"))}; R["size"] = {str(k): s(v) for k, v in e.groupby("tb") if len(v) > 5000}
    R["forecast"] = {f"{b} on {a}": compare(o, a, b) for a, b in (("one", "model_rate"), ("one", "two"), ("one", "ours"), ("model_rate", "ours"), ("two", "ours"))}; R["by_quarter ours on two"] = {q: compare(g, "two", "ours", n=20)[0] for q, g in o.groupby("q")}; k = o.groupby("q").ours.rank(ascending=False, method="first") <= o.groupby("q").ours.transform("size") * .01; R["top 1% holds"] = [round(float(o.failed[k].sum() / o.failed.sum()), 3), round(float(o.failed[k].mean()), 3)]; R["bands"] = [[lo, hi, len(v), round(100 * float(v.ours.mean()), 3), round(100 * float(v.failed.mean()), 3)] for lo, hi in zip([0, .001, .002, .004, .01, .03, .1, .3], [.001, .002, .004, .01, .03, .1, .3, 1]) for v in [o[(o.ours >= lo) & (o.ours < hi)]] if len(v)]
    A = sorted(d.q.unique()); C = []
    for q in o.q.unique():
        i = A.index(q); a, b = d[d.q.isin(A[max(0, i - 4):i])].groupby("model").failed.agg(["mean", "size"]), d[d.q == q].groupby("model").failed.agg(["mean", "size"]); j = a.join(b, lsuffix="0", rsuffix="1").dropna(); j = j[(j.size0 >= 4000) & (j.size1 >= 1000)]; C.append([q, len(j), round(float(j.mean0.corr(j.mean1, method="spearman")), 2)])
    R["model rate lasts"] = C; R["warnings"] = warnings(qs); return R


def year():
    """What happened within a real year (365 days) after the first day of a quarter, 2024 Q1 to 2025 Q3 (the last start with a full year). Not planned; replaces the yearly numbers worked out from one quarter, which are wrong because clean drives get faults during the year."""
    qs = QS(2022, 2026); d = frame(qs); F = pd.concat([pd.read_parquet(D / f"F_{q}.parquet", columns=["serial_number", "date"]) for q in qs]); dead = pd.to_datetime(F.drop_duplicates("serial_number").set_index("serial_number").date); L = []
    for q in [q for q in qs if "2024" <= q <= "2025Q3"]: x = d[d.q == q]; s0 = pd.Period(q, "Q").start_time; g = (dead.reindex(x.serial_number).values - np.datetime64(s0)) / np.timedelta64(1, "D"); L.append(x.assign(y1=g < 365, m3=g < 90))
    x = pd.concat(L, ignore_index=True); v = x[FOUR].fillna(0); gr = (x[["d" + c for c in FOUR]].fillna(0) > 0).any(axis=1); known = x.ds5.notna(); read = (v[["s187", "s197", "s198"]] > 0).any(axis=1); lev = pd.cut(v.max(axis=1), [-1, 0, 8, 100, 1e18], labels=["0", "1 to 8", "9 to 100", "over 100"]).astype(str); s = lambda i: [int(i.sum()), int(x.y1[i].sum()), round(100 * float(x.y1[i].mean()), 2), round(100 * float(x.m3[i].mean()), 2)]; an = x["any"] == 1; R = dict(rule="[drives on day one, failed within a year, % within a year, % within 90 days]", all=s(x["any"] >= 0), clean=s(~an), fault=s(an), same=s(an & known & ~gr), grown=s(gr))
    for st, i in (("same", an & known & ~gr), ("grown", gr), ("first look", an)):
        for kind, j in (("only 5", ~read), ("187, 197 or 198", read)):
            for l in ("1 to 8", "9 to 100", "over 100"): R[f"{st} | {kind} | {l}"] = s(i & j & (lev == l))
    age = pd.cut(x.hours / 8766, [-1, 1, 2, 3, 4, 5, 6, 7, 8, 20], labels=["under 1", "1", "2", "3", "4", "5", "6", "7", "8 or more"]).astype(str); R["clean by age"] = {a: s(~an & (age == a)) for a in ("under 1", "1", "2", "3", "4", "5", "6", "7", "8 or more")}; R["by maker"] = {n: dict(clean=s(~an & (x.maker == i)), same=s(an & known & ~gr & (x.maker == i)), grown=s(gr & (x.maker == i))) for i, n in enumerate(("Seagate", "WDC", "HGST", "Toshiba"))}; R["grown, by number"] = {c: s(x["d" + c] > 0) for c in FOUR}; Path("research/drives/year.json").write_bytes(json.dumps(R, indent=1).encode()); print("\n".join(f"{k}: {v}" for k, v in R.items()))


def exam():
    """Opened once: 2024 Q1 to 2026 Q3."""
    f = Path("research/drives/exam.json"); assert not f.exists(), "already opened"; qs = QS(2022, 2026); new = [q for q in qs if q >= "2024"]; d = frame(qs); o = walk(d, new); o.to_parquet(D / "exam.parquet"); R = report(d, o, new); f.write_bytes(json.dumps(R, indent=1).encode()); print("\n".join(f"{k}: {v}" for k, v in R.items()))


def practice():
    qs = QS(2022, 2023); d = frame(qs); o = walk(d, qs[4:]); R = report(d, o, qs); Path("research/drives/practice.json").write_bytes(json.dumps(R, indent=1).encode()); print("\n".join(f"{k}: {v}" for k, v in R.items())); print(dict(sorted(zip(COL, walk.m.feature_importance("gain").round()), key=lambda z: -z[1])))


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
