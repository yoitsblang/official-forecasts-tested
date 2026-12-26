"""F336: how long will a used car still last? British yearly car tests (plan research/carlife/PLAN.md; Claude, 2026-12-26).
python -m augur.carlife slim r2013 ... | slimitems i2013 ... | practice"""
from __future__ import annotations
import gzip, json, sys, zipfile
import os
from pathlib import Path
from .paths import DATA

D = DATA / "mot"


def streams(name):
    """The csv files inside one download (gz up to 2016, zip after; some zips are packed in a way that only 7-Zip reads)."""
    import subprocess as sp
    g = D / f"{name}.gz"
    if g.exists(): yield gzip.open(g); return
    z = D / f"{name}.zip"
    for m in sorted(i.filename for i in zipfile.ZipFile(z).infolist() if i.file_size > 1e5 and "__MACOSX" not in i.filename and i.filename.lower().endswith((".csv", ".txt"))):
        p = sp.Popen([os.environ.get("SEVENZIP", "7z"), "e", "-so", "-bd", str(z), m], stdout=sp.PIPE, stderr=sp.DEVNULL, bufsize=1 << 20); yield p.stdout; p.stdout.close(); p.wait()


class Clean:
    """The stream without header lines repeated in the middle (2024 is glued together from parts)."""
    closed = False
    def __init__(self, f, head): self.f, self.h, self.left, self.end = f, head, b"", False
    def readable(self): return True
    def read(self, n=-1):
        while not self.end:
            b = self.f.read(n if n and n > 0 else 1 << 24); self.end = not b; x = self.left + b; k = len(x) if self.end else x.rfind(b"\n") + 1; self.left = x[k:]; x = x[:k]
            if x: self.out = b"".join(l for l in x.splitlines(True) if not l.startswith(b"test_id")) if b"test_id" in x else x; return self.out
        return b""


def table(f, keep, types):
    """Reader of one csv in blocks; the separator is a bar in old files, a comma in some new ones. Quote marks are read as plain letters: a single stray one swallowed a fifth of 2018."""
    import pyarrow.csv as pc
    import io
    head = f.readline().decode("utf8", "replace").strip().lstrip("\\ufeff"); sep = "|" if "|" in head else ","; cols = [c.strip().strip('"').lower() for c in head.split(sep)]
    bad = []; import pyarrow as pa; rd = pc.open_csv(pa.PythonFile(Clean(f, head), mode="r"), read_options=pc.ReadOptions(column_names=cols, block_size=64 << 20, encoding="latin1", use_threads=False), parse_options=pc.ParseOptions(delimiter=sep, quote_char=False, invalid_row_handler=lambda r: (bad.append(1), "skip")[1]),
        convert_options=pc.ConvertOptions(include_columns=[c for c in keep if c in cols], column_types=types, strings_can_be_null=True, null_values=["", '""', "NULL", "\\\\N"]))
    for b in rd: yield b
    if bad: print("rows skipped", len(bad))


def slim(*names):
    """Class 4 only, one parquet per year: every test with car number, day, type, result, miles, make, model, fuel, engine, first use."""
    import pyarrow as pa, pyarrow.compute as c, pyarrow.parquet as q
    keep = ["test_id", "vehicle_id", "test_date", "test_class_id", "test_type", "test_result", "test_mileage", "postcode_area", "make", "model", "fuel_type", "cylinder_capacity", "first_use_date"]
    T = {k: pa.string() for k in keep} | {"test_id": pa.int64(), "vehicle_id": pa.int64(), "test_mileage": pa.float64(), "cylinder_capacity": pa.float64()}
    for n in names:
        w = None; k = m = 0; out = D / f"{n}.parquet"
        for f in streams(n):
            for b in table(f, keep, T):
                t = pa.Table.from_batches([b]); k += len(t); t = t.filter(c.equal(t["test_class_id"], "4")).select([x for x in keep if x != "test_class_id"]); m += len(t)
                for d in ("test_date", "first_use_date"): t = t.set_column(t.column_names.index(d), d, c.cast(c.strptime(c.utf8_slice_codeunits(t[d], 0, 10), "%Y-%m-%d", "s", error_is_null=True), pa.date32()))
                w = w or q.ParquetWriter(str(out) + ".tmp", t.schema, compression="zstd"); w.write_table(t)
        w.close(); Path(str(out) + ".tmp").replace(out); print(n, k, "tests,", m, "of class 4", flush=True)


SEC = {"brakes": ["Brakes"], "steering": ["Steering"], "suspension": ["Suspension"], "tires": ["Tyres"], "body": ["Body, Structure and General Items", "Body, chassis, structure"], "exhaust": ["Exhaust, Fuel and Emissions", "Noise, emissions and leaks"], "lights": ["Lamps, Reflectors and Electrical Equipment", "Lamps, reflectors and electrical equipment"]}


def codes():
    """Fault number -> bits: one per section, and one for rust (the wording says corroded, corrosion or rust)."""
    import csv
    r = lambda n: list(csv.DictReader(open(D / "lk" / n, encoding="latin1"), delimiter="|", quoting=csv.QUOTE_NONE)); up = {(x["test_class_id"], x["test_item_id"]): (x["parent_id"], x["item_name"]) for x in r("item_group.csv")}; C = {}
    for x in r("item_detail.csv"):
        if x["test_class_id"] != "4": continue
        i = x["test_item_id"]; top = None
        for _ in range(12):
            if ("4", i) not in up: break
            par, nm = up[("4", i)]
            if par == "0" or i == "0": top = nm; break
            i = par
        b = sum(1 << k for k, v in enumerate(SEC.values()) if top and top.strip() in v)
        if any(w in " ".join(str(v) for v in (x["rfr_desc"], x["rfr_insp_manual_desc"], x["rfr_advisory_text"])).lower() for w in ("corro", "rust")) and "corro" in ((x["rfr_desc"] or "") + (x["rfr_advisory_text"] or "")).lower(): b |= 1 << 7
        C[int(x["rfr_id"])] = b
    return C


def base(y):
    """Each car's first full test from January to June of year y, age 3 to 20."""
    import numpy as np, pandas as pd, pyarrow.parquet as q, datetime as dt
    t = q.read_table(D / f"r{y}.parquet", columns=["test_id", "vehicle_id", "test_date", "test_type", "test_result", "test_mileage", "postcode_area", "make", "model", "fuel_type", "cylinder_capacity", "first_use_date"], filters=[("test_date", "<=", dt.date(int(y), 6, 30)), ("test_type", "=", "NT")]).to_pandas(date_as_object=False); t = t[t.test_result.isin(["P", "F", "PRS"])]
    t["age"] = (t.test_date - t.first_use_date).dt.days / 365.25; t = t[(t.age >= 2.8) & (t.age < 20.5) & t.first_use_date.notna() & (t.first_use_date != "1971-01-01")]
    return t.sort_values(["vehicle_id", "test_date", "test_id"]).drop_duplicates("vehicle_id").reset_index(drop=True)


def slimitems(*names):
    """Faults of the base tests only: bits of what failed and of what was only noted (advice, minor)."""
    import numpy as np, pandas as pd, pyarrow as pa
    C = codes(); m = np.zeros(max(C) + 1, np.uint8)
    for k, v in C.items(): m[k] = v
    T = {"test_id": pa.int64(), "rfr_id": pa.int64(), "rfr_type_code": pa.string()}
    for n in names:
        ids = np.sort(base(n[1:]).test_id.values); O = {j: np.zeros(len(ids), np.uint8) for j in ("fail", "note")}; cnt = {j: np.zeros(len(ids), np.uint8) for j in O}; k = 0
        for f in streams(n):
            for b in table(f, list(T), T):
                t, r = b.column(0).to_numpy(zero_copy_only=False), b.column(1).to_numpy(zero_copy_only=False); c = np.array(b.column(2).to_pylist() if False else b.column(2).fill_null("").to_pandas().values, dtype=object); k += len(t); i = np.searchsorted(ids, t).clip(0, len(ids) - 1); ok = ids[i] == t; r = np.where(r <= max(C), r, 0)
                for j, w in (("fail", ("F", "P")), ("note", ("A", "M"))): g = ok & np.isin(c.astype(str), w); np.bitwise_or.at(O[j], i[g], m[r[g]]); np.add.at(cnt[j], i[g], 1)
        pd.DataFrame(dict(test_id=ids, fail=O["fail"], note=O["note"], n_fail=cnt["fail"], n_note=cnt["note"])).to_parquet(D / f"{n}.parquet"); print(n, k, "faults", len(ids), "base tests", (O["fail"] > 0).mean().round(3), (O["note"] > 0).mean().round(3), flush=True)


def peak():
    """Highest memory of this process so far, in GB."""
    import ctypes as c, ctypes.wintypes as w
    class M(c.Structure): _fields_ = [("cb", w.DWORD), ("f", w.DWORD)] + [(k, c.c_size_t) for k in "abcdefgh"]
    m = M(); m.cb = c.sizeof(m); g = c.windll.kernel32.K32GetProcessMemoryInfo; g.argtypes = [w.HANDLE, c.c_void_p, w.DWORD]; c.windll.kernel32.GetCurrentProcess.restype = w.HANDLE; g(c.windll.kernel32.GetCurrentProcess(), c.byref(m), m.cb); return round(m.h / 1e9, 1), round(m.a / 1e9, 1)


def alive(ids, day, y, h=5):
    """For sorted car numbers and their test days: tested again between h - .5 and h + .5 years later? Read in blocks."""
    import numpy as np, pyarrow.parquet as q
    out = np.zeros(len(ids), bool); y = int(y)
    for k in (y + h - 1, y + h):
        for b in q.ParquetFile(D / f"r{k}.parquet").iter_batches(4_000_000, columns=["vehicle_id", "test_date"]):
            v, t = b.column(0).to_numpy(), b.column(1).cast("int32").to_numpy(); i = np.searchsorted(ids, v).clip(0, len(ids) - 1); g = (t - day[i]) / 365.25; out[i[(ids[i] == v) & (g >= h - .5) & (g <= h + .5)]] = True
    return out


def before(ids, y):
    """The last test of the year before: its day and miles, per car."""
    import numpy as np, pyarrow.parquet as q
    day, mi = np.full(len(ids), -1, np.int32), np.full(len(ids), np.nan)
    for b in q.ParquetFile(D / f"r{int(y) - 1}.parquet").iter_batches(4_000_000, columns=["vehicle_id", "test_date", "test_mileage"]):
        v, t, m = b.column(0).to_numpy(), b.column(1).cast("int32").to_numpy(), b.column(2).to_numpy(zero_copy_only=False); i = np.searchsorted(ids, v).clip(0, len(ids) - 1); k = (ids[i] == v) & np.isfinite(m); i, t, m = i[k], t[k], m[k]; o = np.argsort(t, kind="stable"); i, t, m = i[o], t[o], m[o]; k = t >= day[i]; day[i[k]] = t[k]; mi[i[k]] = m[k]
    return day, mi


def cases(y, name="cases"):
    """One row per car: its first full test of January to June, last year's miles, the faults of this test, and whether it is tested again 4.5 to 5.5 years later."""
    import numpy as np, pandas as pd
    f = D / f"{name}{y}.parquet"
    if f.exists(): return pd.read_parquet(f)
    t = base(y).drop(columns=["test_type", "postcode_area"]); n0 = len(t)          # sorted by car number
    for c in ("make", "model", "fuel_type", "test_result"): t[c] = t[c].str.strip().astype("category")
    ids = t.vehicle_id.values; day = (t.test_date.values.astype("datetime64[D]").astype("int64")).astype(np.int32); t["alive"] = alive(ids, day, y).astype("int8"); d0, m0 = before(ids, y); dt = (day - d0) / 365.25; my = (t.test_mileage.values - m0) / np.where(dt > 0, dt, np.nan); t["my"] = np.where((d0 >= 0) & (dt > .4) & (my >= 0) & (my < 100000), my, np.nan).astype("f4"); t["seen_before"] = (d0 >= 0).astype("int8")
    i = pd.read_parquet(D / f"i{y}.parquet"); k = np.searchsorted(i.test_id.values, t.test_id.values); assert (i.test_id.values[k] == t.test_id.values).all()
    for c in ("fail", "note", "n_fail", "n_note"): t[c] = i[c].values[k]
    t["miles"] = t.test_mileage.where((t.test_mileage >= 500) & (t.test_mileage < 400000)).astype("f4"); t["y0"] = t.first_use_date.dt.year.astype("int16"); t["age"] = t.age.astype("f4"); t["cylinder_capacity"] = t.cylinder_capacity.astype("f4"); t = t.rename(columns={"cylinder_capacity": "cc", "test_result": "res"}); t = t[["vehicle_id", "test_date", "res", "miles", "my", "seen_before", "age", "make", "model", "fuel_type", "cc", "y0", "fail", "note", "n_fail", "n_note", "alive"]]; t.to_parquet(f); print(y, n0, "cars", t.alive.mean().round(4), "still tested five years later; miles missing", t.miles.isna().mean().round(4), "peak GB", peak(), flush=True); return t


def look(y):
    """Practice tables."""
    import numpy as np, pandas as pd
    t = cases(y); s = lambda g: g.alive.agg(["size", "mean"]).round(3)
    t["a"] = t.age.round().astype(int); print(s(t.groupby("a")).T.to_string()); t["m"] = pd.cut(t.miles, [0, 2e4, 4e4, 6e4, 8e4, 1e5, 1.2e5, 1.5e5, 4e5], labels=["<20", "20-40", "40-60", "60-80", "80-100", "100-120", "120-150", "150+"])
    p = t.pivot_table(index="a", columns="m", values="alive", aggfunc="mean", observed=True).round(2); n = t.pivot_table(index="a", columns="m", values="alive", aggfunc="size", observed=True); print(p.where(n >= 300).to_string()); print(s(t.groupby("res")), s(t.groupby("fuel_type")))
    for k, nm in enumerate([*SEC, "rust"]):
        b = 1 << k; e = t[t.age.between(8, 13)]; print(nm, "age 8 to 13: none", round(e.alive[(e.fail | e.note) & b == 0].mean(), 3), "noted", round(e.alive[(e.note & b > 0) & (e.fail & b == 0)].mean(), 3), "failed", round(e.alive[e.fail & b > 0].mean(), 3), int((e.fail & b > 0).sum()))


def prep(t):
    import numpy as np, pandas as pd
    t = t[t.miles.notna()].copy(); t["mm"] = pd.Categorical(t.make.astype(str) + " " + t.model.astype(str)); t["make"] = t.make.astype(str).astype("category"); t["a"] = np.floor(t.age + .2).astype(int); t["k10"] = np.floor(t.miles / 1e4).clip(0, 24).astype(int)
    t["fuel"] = np.select([t.fuel_type == "PE", t.fuel_type == "DI", t.fuel_type.isin(["HY", "EL"])], ["P", "D", "H"], "O"); t["rust"] = np.where(t.fail & 128 > 0, 2, np.where(t.note & 128 > 0, 1, 0)); return t


def step(t, keys, col, d, lo=30):
    """Same cell but `col` higher by d: difference in the share still on the road, weighted by the smaller cell."""
    import numpy as np
    g = t.groupby([*keys, col]).alive.agg(["sum", "size"]).reset_index(); g = g[g["size"] >= lo]; h = g.copy(); h[col] -= d; m = g.merge(h, on=[*keys, col], suffixes=("", "2")); w = 1 / (1 / m["size"] + 1 / m["size2"]); m["d"] = 100 * (m["sum2"] / m["size2"] - m["sum"] / m["size"])
    return float(np.average(m.d, weights=w)), int(w.sum()), m.assign(w=w)


def facts(y):
    """Questions B to E on one year of tests."""
    import numpy as np, pandas as pd
    t = prep(cases(y)); R = dict(cars=len(t), alive=round(float(t.alive.mean()), 4)); u = t.loc[t.a.between(4, 12) & t.k10.between(2, 13), ["mm", "fuel", "a", "k10", "alive"]]
    # B: years or miles
    B = {}
    for nm, z in (("ages 4 to 12", u), ("ages 4 to 7", u[u.a <= 7]), ("ages 8 to 12", u[u.a >= 8])):
        ml = step(z, ["mm", "fuel", "a"], "k10", 3); yr = step(z, ["mm", "fuel", "k10"], "a", 3); one = step(z, ["mm", "fuel", "k10"], "a", 1); ten = step(z, ["mm", "fuel", "a"], "k10", 1); B[nm] = dict(miles_30k=round(ml[0], 2), years_3=round(yr[0], 2), one_year=round(one[0], 2), ten_k=round(ten[0], 2), miles_worth_a_year=round(1e4 * one[0] / ten[0]))
    R["years_or_miles"] = B
    # C: an old car with few miles against a younger one with more
    v = t.loc[t.my.notna(), ["mm", "fuel", "a", "k10", "my", "alive"]]; v = v.assign(use=pd.cut(v.my, [-1, 2000, 4000, 6000, 8000, 10000, 12000, 15000, 20000, 1e6], labels=False)); g = v.groupby(["mm", "fuel", "a", "k10"]); v["e"] = v.alive - g.alive.transform("mean"); v = v[g.alive.transform("size") >= 50]; R["miles last year, same model, age and total miles"] = {n: [len(k), round(100 * float(k.e.mean()), 2)] for n, (i, k) in zip(["<2k", "2-4k", "4-6k", "6-8k", "8-10k", "10-12k", "12-15k", "15-20k", ">20k"], v.groupby("use"))}
    del v, g
    # D: what the test report says, same model, age and miles; one fault type at a time and all together
    z = t.loc[t.a.between(5, 14), ["mm", "fuel", "a", "k10", "fail", "note", "n_fail", "n_note", "alive"]]; c = z.groupby(["mm", "fuel", "a", "k10"], sort=False); n = c.alive.transform("size").values; z = z[n >= 50]; code = z.groupby(["mm", "fuel", "a", "k10"], sort=False).ngroup().values; size = np.bincount(code).astype(float); mid = lambda x: (x - (np.bincount(code, x) / size)[code]).astype(np.float32); Y = mid(z.alive.values.astype(float)); N, L, share = [], [], {}
    for k, n in enumerate([*SEC, "rust"]):
        fl, nt = (z.fail.values >> k) & 1, (z.note.values >> k) & 1
        for w, x in ((n + " failed", fl), (n + " noted", nt & (1 - fl))): N.append(w); share[w] = float(x.mean()); L.append(mid(x.astype(float)))
    G = np.array([[float(np.dot(i.astype(float), j)) for j in L] for i in L]); h = np.array([float(np.dot(i.astype(float), Y)) for i in L]); b = np.linalg.solve(G, h); R["faults, points, all together"] = {n: [round(100 * float(q), 2), round(share[n], 4), round(100 * float(h[i] / G[i, i]), 2)] for i, (n, q) in enumerate(zip(N, b))}
    k = ((z.n_fail == 0) & (z.n_note == 0)).values; R["clean sheet against the rest"] = round(100 * float(Y[k].mean() - Y[~k].mean()), 2); del L, z, Y
    # E: models, age and miles held equal
    w = t.loc[t.a.between(5, 12) & t.k10.between(1, 15), ["a", "k10", "mm", "make", "alive"]].copy(); w["e"] = w.alive - w.groupby(["a", "k10"]).alive.transform("mean"); m = w.groupby("mm").e.agg(["size", "mean"]); m = m[m["size"] >= 2000]; m.to_parquet(D / f"models{y}.parquet"); m["mean"] *= 100; m = m.sort_values("mean"); R["models"] = len(m); R["worst"] = m.head(15)["mean"].round(1).to_dict(); R["best"] = m.tail(20)["mean"].round(1).to_dict(); R["spread 10 to 90"] = m["mean"].quantile([.1, .9]).round(1).tolist()
    x = w.groupby("make").e.agg(["size", "mean"]); x = x[x["size"] >= 15000]; R["makes"] = (100 * x["mean"]).round(1).sort_values().to_dict(); return R


FEAT = ["age", "miles", "my", "seen_before", "cc", "fu", "re", "n_fail", "n_note", "rust", "eff", "effmake", *[f"f{k}" for k in range(7)], *[f"n{k}" for k in range(7)]]


def fit(teach, n=2_000_000):
    """Learns from one year: (b) share by age, (c) share by age and miles, the models' own places (cars not used for the trees), boosted trees."""
    import numpy as np, pandas as pd, lightgbm as lgb
    t = prep(cases(teach)); r = np.random.default_rng(336).random(len(t)); A = t[r < .5]; one = t.alive.mean(); g = t.groupby("a").alive.agg(["sum", "size"]); age = (g["sum"] + 5 * one) / (g["size"] + 5); g = t.groupby(["a", "k10"]).alive.agg(["sum", "size"]); am = (g["sum"] + 50 * age.reindex(g.index.get_level_values(0)).values) / (g["size"] + 50)
    e = A.alive - am.reindex(pd.MultiIndex.from_frame(A[["a", "k10"]])).values; mk = e.groupby(A.make).agg(["sum", "size"]); mk = mk["sum"] / (mk["size"] + 200); m = e.groupby(A.mm).agg(["sum", "size"]); pm = mk.reindex(A.drop_duplicates("mm").set_index("mm").make.reindex(m.index)).values; mo = (m["sum"] + 100 * pm) / (m["size"] + 100)
    M = dict(one=one, age=age, am=am, make=mk, model=mo); B = t[r >= .5]; B = B.sample(min(n, len(B)), random_state=1); M["lgb"] = lgb.LGBMClassifier(n_estimators=500, learning_rate=.06, num_leaves=63, min_child_samples=400, subsample=.7, subsample_freq=1, colsample_bytree=.8, reg_lambda=20, n_jobs=6, verbose=-1, random_state=336).fit(feats(B, M), B.alive); return M


def feats(t, M):
    import numpy as np, pandas as pd
    X = pd.DataFrame(dict(age=t.age, miles=t.miles, my=t.my, seen_before=t.seen_before, cc=t.cc, fu=t.fuel.map({"P": 0, "D": 1, "H": 2, "O": 3}), re=t.res.map({"P": 0, "PRS": 1, "F": 2}), n_fail=t.n_fail, n_note=t.n_note, rust=t.rust, effmake=t.make.map(M["make"]).fillna(0)), index=t.index).astype("f4"); X["eff"] = t.mm.map(M["model"]).fillna(X.effmake).astype("f4")
    for k in range(7): X[f"f{k}"] = ((t.fail.values >> k) & 1).astype("f4"); X[f"n{k}"] = ((t.note.values >> k) & 1).astype("f4")
    return X[FEAT]


def judge(M, y, n=1_500_000):
    """Error of the four rules on another year's cars; ranges resample whole models."""
    import numpy as np, pandas as pd
    t = prep(cases(y)); t = t.sample(min(n, len(t)), random_state=2); Q = dict(one=np.full(len(t), M["one"]), age=t.a.map(M["age"]).fillna(M["one"]).values, table=M["am"].reindex(pd.MultiIndex.from_frame(t[["a", "k10"]])).values, ours=M["lgb"].predict_proba(feats(t, M))[:, 1]); Q["table"] = np.where(np.isnan(Q["table"]), Q["age"], Q["table"]); y_ = t.alive.values
    L = {k: -(y_ * np.log(np.clip(q, .002, .998)) + (1 - y_) * np.log(1 - np.clip(q, .002, .998))) for k, q in Q.items()}; c = pd.factorize(t.mm)[0]; S = {k: np.bincount(c, v) for k, v in L.items()}; rg = np.random.default_rng(3); I = rg.integers(0, c.max() + 1, (1000, c.max() + 1)); out = dict(cars=len(t), came=round(float(y_.mean()), 4), said={k: round(float(q.mean()), 4) for k, q in Q.items()}, loss={k: round(float(v.mean()), 4) for k, v in L.items()})
    for b in ("one", "age", "table"): g = 100 * (1 - S["ours"][I].sum(1) / S[b][I].sum(1)); out[f"ours on {b}"] = [round(float(100 * (1 - L["ours"].mean() / L[b].mean())), 2), *np.percentile(g, [2.5, 97.5]).round(2).tolist()]
    q = Q["ours"]; out["bands"] = [[lo, hi, int(k.sum()), round(float(q[k].mean()), 3), round(float(y_[k].mean()), 3)] for lo, hi in zip([0, .1, .2, .3, .4, .5, .6, .7, .8, .9], [.1, .2, .3, .4, .5, .6, .7, .8, .9, 1.01]) for k in [(q >= lo) & (q < hi)] if k.sum() > 1000]
    from sklearn.metrics import roc_auc_score as au
    out["pairs right"] = {k: round(float(au(y_, v)), 3) for k, v in Q.items() if k != "one"}; return out


def practice():
    F = facts(2013); M = fit(2012); J = judge(M, 2013); J["weight"] = dict(sorted(zip(FEAT, [int(v) for v in M["lgb"].booster_.feature_importance("gain") / 1e3]), key=lambda x: -x[1])[:12]); f = Path("research/carlife/practice.json"); f.write_bytes(json.dumps(dict(facts=F, forecast=J), indent=1, default=float).encode()); print(json.dumps(J, indent=1))


def exam():
    """Tests of 2019, followed to the end of 2024, once; learned from 2013."""
    import numpy as np, pandas as pd
    f = Path("research/carlife/exam.json"); assert not f.exists(), "opened already"
    t = prep(cases(2019)); g = t.groupby(t.age.round().astype(int)).alive.agg(["size", "mean"]); F = facts(2019); m = [pd.read_parquet(D / f"models{y}.parquet")["mean"] for y in (2013, 2019)]; j = pd.concat(m, axis=1, keys=["a", "b"]).dropna(); k = pd.concat([pd.Series(json.loads(Path("research/carlife/practice.json").read_text())["facts"]["makes"]), pd.Series(F["makes"])], axis=1, keys=["a", "b"]).dropna()
    R = dict(by_age={int(a): [int(v["size"]), round(float(v["mean"]), 4)] for a, v in g.iterrows()}, facts=F, models_last=[len(j), round(float(j.a.corr(j.b, method="spearman")), 3)], makes_last=[len(k), round(float(k.a.corr(k.b, method="spearman")), 3)], make_sizes=t.make.value_counts().head(30).to_dict(), forecast=judge(fit(2013), 2019)); f.write_bytes(json.dumps(R, indent=1, default=float).encode()); print(json.dumps(R, default=float))


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
