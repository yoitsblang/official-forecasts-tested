"""When will a new power plant really switch on? Developers' dates in the government's monthly list (EIA-860M) against what happened.
Plan, claims and results: research/plantdates/PLAN.md. Data: AUGUR_DATA/lateness/eia (m = monthly workbooks as downloaded, p = the same as parquet)
    python -m augur.plantdates read 0 2 & python -m augur.plantdates read 1 2      workbooks to parquet, in two halves
    then: yearly, panel, ready, mend; exam (once, done December 24, 2026); seal; settle plants 2026-11 (from the November 2027 file on)"""
import io, re, struct, sys, zipfile, openpyxl
import numpy as np, pandas as pd
from pathlib import Path
from .paths import DATA

HERE = Path(__file__).resolve().parents[1] / "research" / "plantdates"
D = DATA / "lateness/eia"
SHEETS = {"operating": "op", "planned": "plan", "retired": "ret", "canceled": "gone", "canceled or postponed": "gone"}
KEEP = {"entity id": "entity", "entity name": "ename", "plant id": "plant", "plant name": "pname", "plant state": "state", "county": "county", "balancing authority code": "ba", "sector": "sector", "sector_name": "sector", "generator id": "gen",
        "nameplate capacity (mw)": "mw", "net summer capacity (mw)": "smw", "technology": "tech", "energy source code": "fuel", "prime mover code": "mover", "operating month": "om", "operating year": "oy", "planned operation month": "om", "planned operation year": "oy", "status": "status"}


def read(k: str = "0", of: str = "1"):
    """every workbook: planned, canceled, operating and retired units, one parquet a month"""
    F = sorted((D / "m").glob("*.xlsx")); (D / "p").mkdir(exist_ok=True)
    for f in F[int(k)::int(of)]:
        out = D / "p" / f"{f.stem}.parquet"
        if out.exists(): continue
        L = []
        for s in openpyxl.load_workbook(f, read_only=True, data_only=True).worksheets:
            w = SHEETS.get(s.title.strip().lower())
            if not w: continue
            it = s.iter_rows(values_only=True); h = None
            for r in it:
                c = [re.sub(r"\s+", " ", str(x or "")).strip().lower() for x in r]
                if "plant id" in c: h = [(i, KEEP[x]) for i, x in enumerate(c) if x in KEEP]; break
            assert h, (f.name, s.title)
            j = next(i for i, n in h if n == "plant"); q = [{n: r[i] if i < len(r) else None for i, n in h} for r in it if len(r) > j and str(r[j] or "").strip().isdigit()]; d = pd.DataFrame(q); d["sheet"] = w; L.append(d)
        d = pd.concat(L, ignore_index=True); d["month"] = f.stem.replace("_", "-")
        for c in ("plant", "entity", "mw", "smw", "om", "oy"): d[c] = pd.to_numeric(d[c] if c in d else np.nan, errors="coerce")
        for c in d.columns.difference(["plant", "entity", "mw", "smw", "om", "oy"]): d[c] = d[c].astype(str).str.strip()
        d.to_parquet(out); print(f.stem, d.sheet.value_counts().to_dict(), flush=True)

YK = {"plant": "PLNTCODE PLANT_CODE", "gen": "GENCODE GENERATOR_ID", "entity": "UTILCODE UTILITY_ID", "ename": "UTILNAME UTILITY_NAME", "pname": "PLNTNAME PLANT_NAME", "state": "STATE", "county": "COUNTY", "status": "STATUS PROPOSED_STATUS", "mover": "PRIMEMOVER PRIME_MOVER", "tech": "TECHNOLOGY",
      "mw": "NAMEPLATE PROPOSED_NAMEPLATE NAMEPLATE_CAPACITY_(MW)", "smw": "SUMMCAP SUMMER_CAPACITY SUMMER_CAPABILITY PROPOSED_SUMMER_CAPABILITY SUMMER_CAPACITY_(MW)", "fuel": "ENSOURCE1 ENERGY_SOURCE_1 PROPOSED_ENERGY_SOURCE_1", "sector": "SECTOR_NAME",
      "om": "INSVMONTH OPERATING_MONTH CURMONTH CURRENT_MONTH", "oy": "INSVYEAR OPERATING_YEAR CURYEAR CURRENT_YEAR", "om0": "ORGMNTH ORG_MONTH EFFECTIVE_MONTH", "oy0": "ORGYEAR ORG_YEAR EFFECTIVE_YEAR"}


def dbf(b: bytes) -> list:
    n, h, l = struct.unpack("<xxxxLHH20x", b[:32]); f = []; i = 32
    while b[i] != 13: f.append((b[i:i + 11].split(b"\0")[0].decode(), b[i + 16])); i += 32
    out = [[x[0] for x in f]]
    for k in range(n):
        r = b[h + k * l:h + k * l + l]; j = 1; row = []
        for _, w in f: row.append(r[j:j + w].decode("latin1").strip()); j += w
        out.append(row)
    return out


def yearly(first: str = "2001", last: str = "2014"):
    """the yearly survey (state on December 31): proposed, existing and retired units, same columns as the monthly tables plus the date first given"""
    import xlrd
    for y in range(int(first), int(last) + 1):
        z = zipfile.ZipFile(D / "y" / f"eia860-{y}.zip"); L = []
        for i in z.infolist():
            n = i.filename.split("/")[-1].lower()
            if not re.match(r"geny|prgen|pcgen|generator|3_1", n): continue
            b = z.read(i)
            if n.endswith("dbf"): S = [(n, dbf(b))]
            elif n.endswith("xls"): S = [(n + " " + s.name, [s.row_values(k) for k in range(s.nrows)]) for s in xlrd.open_workbook(file_contents=b).sheets()]
            else: S = [(n + " " + s.title, [list(r) for r in s.iter_rows(values_only=True)]) for s in openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True).worksheets]
            for t, R in S:
                t = t.lower(); w = "plan" if "prgen" in t or t.split()[-1].startswith("prop") else "gone" if "pcgen" in t else "ret" if "ret" in t else "op"
                k = next((k for k, r in enumerate(R[:4]) if sum(bool(str(c or "").strip()) for c in r) > 8), None)
                if k is None: continue
                h = [re.sub(r"\s+", "_", str(c or "").strip().upper()) for c in R[k]]; d = pd.DataFrame(R[k + 1:], columns=range(len(h))); q = pd.DataFrame(index=d.index)
                for a, names in YK.items():
                    j = next((h.index(x) for x in names.split() if x in h), None)
                    if j is not None: q[a] = d[j]
                q["sheet"] = w; L.append(q)
        d = pd.concat(L, ignore_index=True)
        for c in YK:
            if c not in d: d[c] = np.nan
        num = ["plant", "entity", "mw", "smw", "om", "oy", "om0", "oy0"]
        for c in num: d[c] = pd.to_numeric(d[c], errors="coerce")
        for c in d.columns.difference(num): d[c] = d[c].map(lambda x: str(int(x)) if isinstance(x, float) and x == x and x == int(x) else "" if x is None or x != x else str(x).strip())
        d = d[d.plant.notna()].copy(); d["month"] = f"{y}-12"; d.to_parquet(D / "p" / f"Y{y}.parquet"); print(y, d.sheet.value_counts().to_dict(), "planned without date", int(d[d.sheet == "plan"].oy.isna().sum()), "MW", round(d[d.sheet == "plan"].mw.sum()), flush=True)


STAT = {"P": 1, "L": 2, "T": 3, "U": 4, "V": 5, "TS": 6, "OT": 0}      # not started, approvals pending, approved, building, more than half built, finished and testing


def group(tech: str, mover: str, fuel: str) -> str:
    t, m, f = tech.lower(), mover.upper(), fuel.upper()
    if "batter" in t or "flywheel" in t or m in ("BA", "ES", "FW"): return "battery"
    if "photovoltaic" in t or m == "PV": return "solar"
    if "offshore" in t or m == "WS": return "offshore wind"
    if "wind" in t or m == "WT": return "wind"
    if "nuclear" in t or f in ("NUC", "UR"): return "nuclear"
    if "pumped" in t or m == "PS": return "pumped hydro"
    if "hydroelectric" in t or m in ("HY", "HA", "HB", "HK") or f == "WAT": return "hydro"
    if f == "NG" or "natural gas" in t: return "gas combined" if m in ("CC", "CT", "CA", "CS") else "gas peaker" if m in ("GT", "IC") else "gas other"
    if f in ("BIT", "SUB", "LIG", "WC", "ANT", "PC", "SGC", "RC") or "coal" in t: return "coal"
    return "other"


def panel() -> pd.DataFrame:
    """one row for each unit in each list it was planned in, with what was known that month and when it really started (OD = month number, NaN = not yet)"""
    F = sorted((D / "p").glob("*.parquet"), key=lambda f: f.stem.replace("Y", "").replace("_", "-") + ("-12" if f.stem[0] == "Y" else "")); d = pd.concat([pd.read_parquet(f) for f in F], ignore_index=True)
    d["key"] = d.plant.astype(int).astype(str) + "|" + d.gen.str.upper().str.replace(r"\.0$", "", regex=True); d["t"] = d.month.str[:4].astype(int) * 12 + d.month.str[5:7].astype(int) - 1; d["am"] = d.oy * 12 + d.om.where(d.om.between(1, 12), 6) - 1
    for c in ("tech", "mover", "fuel", "status", "sector", "ba", "state", "ename"): d[c] = d[c].fillna("").replace("nan", "").astype(str)
    p = d[(d.sheet == "plan") & d.am.notna() & (d.oy > 1990)].copy(); p["mw"] = p.mw.fillna(p.smw); p = p[p.mw > 0]; k = p[["tech", "mover", "fuel"]].drop_duplicates(); k["g"] = [group(*r) for r in k.values]; p = p.merge(k, on=["tech", "mover", "fuel"])
    p["st"] = p.status.str.replace(r"^\((\w+)\).*", r"\1", regex=True).map(STAT); p = p[p.st.notna()].drop_duplicates(["t", "key"]).sort_values(["key", "t"]).reset_index(drop=True)
    o = d[d.sheet.isin(["op", "ret"]) & d.am.notna() & (d.oy > 1990)].sort_values("t"); fo = o.groupby("key").t.min(); la = o.drop_duplicates("key", keep="last").set_index("key"); T = int(d.t.max())
    f0 = p.groupby("key").t.min(); od = la.am.copy(); od = od[~((od < f0.reindex(od.index) - 6))]      # an older unit with the same number is not the new one
    p["fo"], p["od"] = p.key.map(fo), p.key.map(od); p.loc[p.od.isna(), "fo"] = np.nan
    lastp = p.groupby("key").tail(1).set_index("key"); van = lastp[lastp.od.isna() & (lastp.t < T)]; new = la[la.index.isin(fo.index[fo > 24180]) & ~la.index.isin(p.key)].copy(); kk = new[["tech", "mover", "fuel"]].drop_duplicates(); kk["g"] = [group(*r) for r in kk.values]; new = new.reset_index().merge(kk, on=["tech", "mover", "fuel"]); new["mw"] = new.mw.fillna(new.smw); used = set(); ren = {}
    for key, r in van.iterrows():      # the unit got another number when it started: same plant, same kind, about the same size, first seen running after the last planned entry
        c = new[(new.plant == r.plant) & (new.g == r.g) & ((new.mw - r.mw).abs() <= .25 * r.mw) & (new.am >= r.t - 3) & (new.am <= r.t + 12) & ~new.key.isin(used)]
        if len(c): used.add(c.key.iloc[0]); ren[key] = (c.am.iloc[0], fo[c.key.iloc[0]])
    m = p.key.isin(ren); p.loc[m, "od"] = p.key[m].map(lambda x: ren[x][0]); p.loc[m, "fo"] = p.key[m].map(lambda x: ren[x][1]); print("renumbered at the start:", len(ren), "of", len(van), "that left the list without starting")
    g = p.groupby("key"); p["togo"] = p.am - p.t; p["listed"] = p.t - g.t.transform("min"); prev = g.am.shift(); mv = ((p.am > prev) & prev.notna()); p["moves"] = mv.groupby(p.key).cumsum(); p["pulled"] = ((p.am < prev) & prev.notna()).groupby(p.key).cumsum(); first = g.am.transform("first")
    p["am0"] = p.oy0 * 12 + p.om0.where(p.om0.between(1, 12), 6) - 1; p["slip"] = p.am - np.fmin(first, p.am0.where(p.oy0 > 1990)); p["sincemove"] = p.t - p.t.where(mv).groupby(p.key).ffill(); ch = p.st != g.st.shift(); p["instat"] = p.t - p.t.where(ch).groupby(p.key).ffill()
    for b in (3, 12):
        q = p[["key", "t", "am", "st"]].copy(); q["t"] += b; p = p.merge(q.rename(columns={"am": f"am{b}", "st": f"st{b}"}), on=["key", "t"], how="left"); p[f"slip{b}"] = p.am - p[f"am{b}"]; p[f"up{b}"] = p.st - p[f"st{b}"]
    p["units"] = p.groupby(["t", "plant"]).key.transform("size"); p["pmw"] = p.groupby(["t", "plant"]).mw.transform("sum"); p["emw"] = p.groupby(["t", "entity"]).mw.transform("sum"); p["yearly"] = p.month.str.endswith("-12") & (p.t < 24180)
    p["T"] = (p.od - p.t).where(p.od.notna()); p["seen"] = T - p.t; p["T"] = p["T"].clip(lower=.5)
    p = p.drop(columns=["am3", "am12", "st3", "st12", "sheet", "om", "oy", "om0", "oy0", "am0"]); p.to_parquet(D / "panel.parquet"); o = la.assign(fo=fo, key=la.index).reset_index(drop=True); k = o[["tech", "mover", "fuel"]].drop_duplicates(); k["g"] = [group(*r) for r in k.values]; o = o.merge(k, on=["tech", "mover", "fuel"]); o["mw"] = o.mw.fillna(o.smw)
    o[["key", "plant", "g", "mw", "smw", "am", "fo", "state", "pname", "sheet"]].to_parquet(D / "started.parquet"); return p


EDGE = np.array([0, 1, 2, 3, 4, 6, 8, 10, 12, 15, 18, 24, 36, 60.])
NUM = ["togo", "st", "mw", "pmw", "emw", "units", "listed", "moves", "pulled", "slip", "sincemove", "instat", "slip3", "slip12", "up3", "up12", "rec6", "rec12", "ent", "entn"]; CAT = ["g", "state", "sector"]
TB = [-1e9, .5, 1.5, 3.5, 6.5, 9.5, 12.5, 24.5, 1e9]; BIG = {"solar": "solar", "battery": "battery", "wind": "wind", "gas combined": "gas", "gas peaker": "gas", "gas other": "gas"}


def known(q: pd.DataFrame, t: int) -> pd.DataFrame:
    """the outcomes as the file of month t showed them: a start that first appeared in a later file did not count yet"""
    q = q.copy(); late = ~(q.fo <= t); q.loc[late, "T"] = np.nan; q["cap"] = q["T"].fillna(999).clip(upper=36)
    for h in (6, 12, 24, 36): q[f"y{h}"] = (q["T"] <= h).astype(float)
    return q


def ready(src: str = "panel", out: str = "ready") -> pd.DataFrame:
    """panel + records known in the month of the list: how the kind of plant did lately, how the owner did, and two simple rivals"""
    f = pd.read_parquet(D / f"{src}.parquet"); f = f[f.togo >= -12].reset_index(drop=True); f["b"] = f.g.map(BIG).fillna("other"); f["tb"] = np.digitize(f.togo, TB); f["s4"] = f.st.clip(1, 6).replace({2: 1}); f["y12"] = (f["T"] <= 12).astype(float); f["y6"] = (f["T"] <= 6).astype(float)
    f["y24"], f["y36"] = (f["T"] <= 24).astype(float), (f["T"] <= 36).astype(float)
    for c in ("rec6", "rec12", "ent", "entn", "card12", "stat12", "stat24", "stat36", "cardmed"): f[c] = np.nan
    f["cap"] = f["T"].fillna(999).clip(upper=36); by = {t: g for t, g in f.groupby("t")}; ts = np.array(sorted(by))
    for t in ts:
        m = f.t == t; z = by[t]
        for h, c in ((6, "rec6"), (12, "rec12")):      # units due within h months in the list of h months ago: did they come, against the usual share for their stage
            a = by.get(t - h)
            if a is None or not (a.togo <= h).any(): continue
            a = known(a[a.togo <= h], t); y = a[f"y{h}"]; r = (y.groupby(a.b).sum() + 10 * y.mean()) / (y.groupby(a.b).size() + 10); f.loc[m, c] = z.b.map(r).fillna(y.mean()).values
        old = known(f[(f.t <= t - 12) & (f.t >= t - 60) & ((f.t % 3 == 2))], t)
        if len(old) < 500: continue
        g1 = old.groupby(["s4", "tb"]).y12.agg(["mean", "size"]); g2 = old.groupby(["s4", "tb", "b"]).y12.agg(["mean", "size"]); k1 = lambda q: pd.MultiIndex.from_frame(q[["s4", "tb"]]); k2 = lambda q: pd.MultiIndex.from_frame(q[["s4", "tb", "b"]])
        def card(q):
            a = g1["mean"].reindex(k1(q)).fillna(old.y12.mean()).values; n = g2["size"].reindex(k2(q)).fillna(0).values; return (g2["mean"].reindex(k2(q)).fillna(0).values * n + 30 * a) / (n + 30)
        f.loc[m, "card12"] = card(z); f.loc[m, "stat12"] = g1["mean"].reindex(k1(z)).fillna(old.y12.mean()).values
        e = pd.Series(old.y12.values - card(old)).groupby(old.entity.values).agg(["sum", "size"]); f.loc[m, "ent"] = z.entity.map(e["sum"] / (e["size"] + 20)).fillna(0).values; f.loc[m, "entn"] = np.log1p(z.entity.map(e["size"]).fillna(0)).values
        for h in (24, 36):      # the stage table for two and three years, from lists of the seven years before that could be followed that long
            q = known(f[(f.t <= t - h) & (f.t >= t - h - 84) & (f.t % 3 == 2)], t)
            if len(q) >= 500: f.loc[m, f"stat{h}"] = q.groupby(["s4", "tb"])[f"y{h}"].mean().reindex(k1(z)).fillna(q[f"y{h}"].mean()).values
        o2 = known(f[(f.t <= t - 36) & (f.t >= t - 96) & (f.t % 3 == 2)], t)
        if len(o2) >= 500: f.loc[m, "cardmed"] = o2.groupby(["s4", "tb"]).cap.median().reindex(k1(z)).fillna(36).values
    f.to_parquet(D / f"{out}.parquet"); return f


def stretch(f: pd.DataFrame, upto=None) -> tuple:
    n = len(EDGE) - 1; i = np.repeat(np.arange(len(f)), n); b = np.tile(np.arange(n), len(f)); lo, hi = EDGE[b], EDGE[b + 1]; T = f["T"].fillna(9999).values[i]
    if upto is None: keep = np.ones(len(i), bool); y = None
    else: w = np.asarray(upto)[i]; keep = (T > lo) & (w >= hi); y = (T <= hi)[keep].astype(np.int8)
    i, lo, hi = i[keep], lo[keep], hi[keep]; mid = (lo + hi) / 2; X = f[NUM].astype(np.float32).iloc[i].reset_index(drop=True); X["lo"], X["wide"], X["rel"] = lo.astype(np.float32), (hi - lo).astype(np.float32), (hi - f.togo.values[i]).astype(np.float32); X["cal"] = ((f.t.values[i] + hi) % 12).astype(np.float32)
    for c in CAT: X[c] = f[c].values[i]
    return X, y, i


def forecast(f: pd.DataFrame, t: int, drop=(), seed=0, rounds=80, every=3, years=12, wt=.5, leaves=31, least=150, mwt=0.) -> pd.DataFrame:
    """learn only from lists and starts known in month t, then a chance for every planned unit of list t"""
    import lightgbm as lgb
    te = f[f.t == t]; tr = f[(f.t < t) & (f.t >= t - 12 * years) & ((f.t - t) % every == 0) | (f.yearly & (f.t < t) & (f.t >= t - 12 * years))]; tr = known(tr, t); X, y, ix = stretch(tr, t - tr.t.values); W = (tr.units.values ** -float(wt) * np.maximum(tr.mw.values, 1) ** float(mwt))[ix]; Z, _, i = stretch(te); X, Z = X.drop(columns=list(drop)), Z.drop(columns=list(drop))
    for c in [c for c in CAT if c in X]: u = X[c].astype("category").cat.categories; X[c] = pd.Categorical(X[c], categories=u); Z[c] = pd.Categorical(Z[c], categories=u)
    m = lgb.train(dict(objective="binary", learning_rate=.05, num_leaves=leaves, min_data_in_leaf=least, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=5, cat_smooth=30, min_data_per_group=100, num_threads=2, verbosity=-1, seed=seed), lgb.Dataset(X, y, weight=W / W.mean()), rounds)
    cdf = np.c_[np.zeros(len(te)), 1 - np.cumprod(1 - m.predict(Z).reshape(len(te), -1), axis=1)]; o = te[["key", "t"]].copy()
    for k in (1, 3, 6, 12, 24, 36): o[f"p{k}"] = cdf[:, list(EDGE).index(k)]
    o["med"] = [np.interp(.5, c, EDGE) if c[-1] >= .5 else 60. for c in cdf]; o["pdue"] = [np.interp(np.clip(g, 1, 60), EDGE, c) for g, c in zip(te.togo, cdf)]; return o


def lists(first: int, last: int, step: int = 3) -> list: return [t for t in range(first, last + 1) if (t - first) % step == 0]


def ours(f: pd.DataFrame, t: int, seeds: int = 5, **k) -> pd.DataFrame:
    """the forecast used everywhere: the mean of five runs"""
    o = [forecast(f, t, seed=s, **k).set_index(["key", "t"]) for s in range(seeds)]; return (sum(o) / seeds).reset_index()


def totals(f: pd.DataFrame, o: pd.DataFrame, started: pd.DataFrame, h: int = 12) -> pd.DataFrame:
    """gigawatts that start in the h months after each list: the developers' dates, the same cut by the shares of the three years before, ours, and what came. `all` = whole country, b = kind of plant"""
    s = started.copy(); s["b"] = s.g.map(BIG).fillna("other"); f = f[["key", "t", "b", "mw", "togo", "st"]]; L = sorted(f.t.unique()); R = []; mem = {}
    def past(t):      # plan, start of listed units, start of units that were not in the list, by kind; only for lists h months old or older
        if t not in mem:
            z = f[f.t == t]; w = s[(s.am > t) & (s.am <= t + h)]; inn = w.key.isin(set(z.key)); mem[t] = pd.DataFrame(dict(plan=z[z.togo <= h].groupby("b").mw.sum(), listed=w[inn].groupby("b").mw.sum(), new=w[~inn].groupby("b").mw.sum())).fillna(0) / 1e3
        return mem[t]
    for t in sorted(o.t.unique()):
        z = o[o.t == t].merge(f[f.t == t], on=["key", "t"]); old = [min(L, key=lambda x: abs(x - (t - h - 12 * k))) for k in range(3)]; old = [x for x in old if x <= t - h]
        if len(old) < 3: continue
        P = [past(x) for x in old]; now = past(t); u = sorted(set().union(*[q.index for q in P], now.index)); P = [q.reindex(u).fillna(0) for q in P]; now = now.reindex(u).fillna(0); pl = sum(q.plan for q in P); ac = sum(q.listed + q.new for q in P); nw = sum(q.new for q in P)
        r = pd.DataFrame(dict(plan=now.plan, cut=now.plan.sum() * ac.sum() / pl.sum() * now.plan / now.plan.sum(), cutkind=now.plan * (ac / pl.where(pl > 0)).fillna(1).clip(upper=3), listed=(z[f"p{h}"] * z.mw).groupby(z.b).sum().reindex(u).fillna(0) / 1e3, late=now.plan * (nw / pl.where(pl > 0)).fillna(0).clip(upper=1), came=now.listed + now.new, new=now.new))
        r["ours"] = r.listed + r.late; r.loc["all"] = r.sum(); r["t"] = t; R.append(r.reset_index(names="b"))
    return pd.concat(R, ignore_index=True)


def score(o: pd.DataFrame, f: pd.DataFrame, T: int) -> dict:
    """o = forecasts; only units that could be followed to the end of each question (T = newest month in the data)"""
    z = o.merge(f, on=["key", "t"]); r = {}; B = lambda a, p, y, w=None: float(np.average((a[p] - a[y]) ** 2, weights=w))
    for h in (12, 24, 36):
        a = z[(z.togo <= h) & (z.t + h <= T)]
        if not len(a): continue
        r[f"h{h}"] = dict(lists=int(a.t.nunique()), n=len(a), units=int(a.key.nunique()), plants=int(a.plant.nunique()), came=float(a[f"y{h}"].mean()), said=float(a[f"p{h}"].mean()), came_mw=float(np.average(a[f"y{h}"], weights=a.mw)), said_mw=float(np.average(a[f"p{h}"], weights=a.mw)), ours=B(a, f"p{h}", f"y{h}"), table=B(a, f"stat{h}", f"y{h}"), developer=float(1 - a[f"y{h}"].mean()),
                            ours_plant=B(a, f"p{h}", f"y{h}", 1 / a.units), table_plant=B(a, f"stat{h}", f"y{h}", 1 / a.units), ours_mw=B(a, f"p{h}", f"y{h}", a.mw), table_mw=B(a, f"stat{h}", f"y{h}", a.mw))
    a = z[(z.togo <= 12) & (z.t + 12 <= T)]; r["ontime"] = float((a["T"] <= a.togo.clip(lower=0)).mean()); r["ontime3"] = float((a["T"] <= a.togo.clip(lower=0) + 3).mean())
    a = z[z.t + 36 <= T]
    if len(a): r["months"] = dict(n=len(a), ours=float((a.med.clip(upper=36) - a.cap).abs().mean()), table=float((a.cardmed - a.cap).abs().mean()), developer=float((a.togo.clip(1, 36) - a.cap).abs().mean())); q = a[a["T"] <= 36]; r["months"].update(came_ours=float((q.med.clip(upper=36) - q["T"]).abs().mean()), came_developer=float((q.togo.clip(1, 36) - q["T"]).abs().mean()))
    N = 100; w = l = d = 0; k = 0      # the 100 weakest promises for the next 12 months in each list: ours against the latest dates
    for t, g in z[(z.togo <= 12) & (z.t + 12 <= T) & (z.mw >= 5)].groupby("t"):
        if len(g) < 2 * N: continue
        k += N; w += (1 - g.nsmallest(N, "p12").y12).sum(); cut = np.sort(-g.togo.values)[N - 1]; sure, tie = -g.togo.values < cut, -g.togo.values == cut; miss = 1 - g.y12.values; l += miss[sure].sum() + miss[tie].mean() * (N - sure.sum()); d += (1 - g.nsmallest(N, "stat12").y12).sum()
    r["weakest"] = dict(n=k, ours=float(w), latest=float(l), table=float(d)); return r


EXAM = [t for t in range(24239, 24310) if (t - 24239) % 3 == 0]      # lists of December 2019, March, June, September 2020 ... September 2025


def gain(z: pd.DataFrame, p: str, q: str, y: str, w=None, n: int = 2000, seed: int = 0) -> list:
    """how much lower the squared error of p is than that of q, with a 95% range from redrawing whole plants"""
    w = np.ones(len(z)) if w is None else np.asarray(w, float); a = pd.DataFrame(dict(k=z.plant.values, a=w * (z[p] - z[y]).values ** 2, b=w * (z[q] - z[y]).values ** 2)).groupby("k")[["a", "b"]].sum().values
    r = np.random.default_rng(seed); g = [1 - (x := a[r.integers(0, len(a), len(a))].sum(0))[0] / x[1] for _ in range(n)]; return [round(float(v), 4) for v in (1 - a[:, 0].sum() / a[:, 1].sum(), *np.quantile(g, [.025, .975]))]


def placebo(f: pd.DataFrame, t: int) -> pd.DataFrame:
    """the same method when everything but the stage, the months to go and the kind of plant is dealt out at random"""
    g = f.copy(); r = np.random.default_rng(t); c = [c for c in NUM + CAT if c not in ("togo", "st", "g", "rec6", "rec12")]; g[c] = g[c].iloc[r.permutation(len(g))].values; g["units"] = f.units; return ours(g, t, seeds=2)


def exam():
    """one look: every quarterly list from December 2019 on"""
    import json
    f = pd.read_parquet(D / "ready.parquet"); T = int(f.t.max()); o = pd.concat([ours(f, t) for t in EXAM], ignore_index=True); o.to_parquet(D / "exam.parquet"); R = {"newest": T, "all": score(o, f, T)}; z = o.merge(f, on=["key", "t"])
    for h in (12, 24, 36):
        a = z[(z.togo <= h) & (z.t + h <= T)]; R[f"gain{h}"] = dict(unit=gain(a, f"p{h}", f"stat{h}", f"y{h}"), plant=gain(a, f"p{h}", f"stat{h}", f"y{h}", 1 / a.units), mw=gain(a, f"p{h}", f"stat{h}", f"y{h}", a.mw))
    a = z[(z.togo <= 12) & (z.t + 12 <= T)].copy(); a["zero"] = 1.; R["gain_developer"] = gain(a, "p12", "zero", "y12"); R["gain_card"] = gain(a, "p12", "card12", "y12"); B = lambda g: dict(n=len(g), came=round(g.y12.mean(), 3), said=round(g.p12.mean(), 3), ours=round(((g.p12 - g.y12) ** 2).mean(), 4), table=round(((g.stat12 - g.y12) ** 2).mean(), 4))
    R["by_year"] = {int(y): B(g) for y, g in a.groupby(a.t // 12)}; R["by_kind"] = {k: B(g) for k, g in a.groupby("b")}; R["by_stage"] = {int(k): B(g) for k, g in a.groupby("st")}; R["by_said"] = {round(float(k), 1): B(g) for k, g in a.groupby((a.p12 * 10).clip(upper=9.99) // 1 / 10)}; R["each_list"] = [int(t) for t, g in a.groupby("t") if ((g.p12 - g.y12) ** 2).mean() < ((g.stat12 - g.y12) ** 2).mean()]
    e = pd.concat([placebo(f, t) for t in EXAM[::4]]); m = e.merge(f, on=["key", "t"]); m = m[(m.togo <= 12) & (m.t + 12 <= T)]; q = a[a.t.isin(set(m.t))]; R["placebo"] = dict(lists=int(m.t.nunique()), placebo=round(((m.p12 - m.y12) ** 2).mean(), 4), ours=round(((q.p12 - q.y12) ** 2).mean(), 4), table=round(((q.stat12 - q.y12) ** 2).mean(), 4))
    n = totals(f, o[o.t + 12 <= T], pd.read_parquet(D / "started.parquet")); n.to_parquet(D / "examtot.parquet"); n = n[n.b == "all"]; R["totals"] = {c: round(float((n[c] - n.came).abs().mean()), 2) for c in ("plan", "cut", "cutkind", "ours")}; R["totals"]["came"] = round(float(n.came.mean()), 1); R["december"] = n[n.t % 12 == 11].round(1).drop(columns="b").to_dict("records")
    (HERE / "exam.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf8"); print(json.dumps(R, default=float))


def follow() -> pd.DataFrame:
    """units that left the monthly list without starting: did the same plant go on under other numbers? (found after the exam: one 1,105 MW plant was split in four when it opened)
    a successor is of the same kind, turns up within four months of the last planned entry, and has about the same size in total: at the same plant number, or in the same state under the same first word"""
    p = pd.read_parquet(D / "panel.parquet"); s = pd.read_parquet(D / "started.parquet"); T = int(p.t.max()); m = p[p.t >= 24182]; w1 = lambda x: next((w for w in re.sub(r"[^a-z0-9 ]", " ", str(x).lower()).split() if len(w) > 3 and w not in ("solar", "wind", "energy", "power", "project", "north", "south", "east", "west", "battery", "storage", "county", "city", "center", "station")), "")
    a = pd.concat([m[["key", "plant", "g", "mw", "state", "pname", "t"]], s[s.fo >= 24182].rename(columns={"fo": "t"})[["key", "plant", "g", "mw", "state", "pname", "t"]]]).sort_values("t").drop_duplicates("key"); a = a[a.t > 24186].copy(); a["w"] = a.pname.map(w1); a["am"] = a.key.map(s.set_index("key").am)
    l = m.sort_values("t").groupby("key").tail(1); v = l[l.od.isna() & (l.t < T)].copy(); v["w"] = v.pname.map(w1); R = []
    for (pl, g, t), q in v.groupby(["plant", "g", "t"]):
        c = a[(a.g == g) & (a.t > t) & (a.t <= t + 4) & ~a.key.isin(q.key)]; mw = q.mw.sum(); how = None
        x = c[c.plant == pl]
        if len(x) and abs(x.mw.sum() - mw) <= .3 * mw: how = "same plant"
        elif q.w.iloc[0]:
            x = c[(c.plant != pl) & (c.state == q.state.iloc[0]) & (c.w == q.w.iloc[0])]
            for pl2, y in x.groupby("plant"):
                if abs(y.mw.sum() - mw) <= .1 * mw: x, how = y, "same name"; break
        if how:
            on = x[x.am.notna()].sort_values("am"); half = on.am[on.mw.cumsum() >= .5 * x.mw.sum()]      # the month half of it was running
            for k in q.key: R.append((k, how, t, mw, x.key.str.cat(sep=" "), x.mw.sum(), half.iloc[0] if len(half) else np.nan, x.pname.iloc[0], q.pname.iloc[0]))
    return pd.DataFrame(R, columns=["key", "how", "last", "mw", "new", "newmw", "od", "newname", "name"])


def mend():
    """the same tables with those units followed under their new numbers (panel2, ready2); the exam's own files stay as they were"""
    p = pd.read_parquet(D / "panel.parquet"); r = follow(); r.to_parquet(D / "follow.parquet"); r = r[r.od >= r["last"] - 2].set_index("key"); m = p.key.isin(r.index); p.loc[m, "od"] = p.key[m].map(r.od); p.loc[m, "fo"] = np.maximum(p.key[m].map(r.od), p.key[m].map(r["last"]) + 1); p.loc[m, "T"] = (p.od - p.t)[m].clip(lower=.5); p.to_parquet(D / "panel2.parquet"); ready("panel2", "ready2")


YM = lambda x: "" if x != x else f"{int(x) // 12}-{int(x) % 12 + 1:02d}"


def sums(z: pd.DataFrame, cols: dict) -> dict:
    """gigawatts of the listed units due within h months, by kind and all together"""
    r = {}
    for h in (12, 24, 36):
        a = z[z.togo <= h]; w = a.mw / 1e3; r[str(h)] = {k: {n: round(float((w * (1. if c is None else a[c.format(h=h)]))[a.b.eq(k) | (k == "all")].sum()), 1) for n, c in cols.items()} for k in ("all", "solar", "battery", "wind", "gas", "other")}
    return r


def seal(name: str = "plants"):
    """lock the chances of every unit on the newest list; never rewritten"""
    import hashlib, json, datetime
    L = HERE.parents[1] / "ledger" / "world2027"; f = pd.read_parquet(D / "ready2.parquet"); T = int(f.t.max()); z = ours(f, T).merge(f, on=["key", "t"]); out = L / f"{name}_{YM(T)}.json"; assert not out.exists(), "sealed already"
    weak = z[(z.togo <= 12) & (z.mw >= 5)]; U = z.sort_values("p12", ascending=False)
    J = dict(what="chance that each generator on EIA's planned list is running within 12, 24 and 36 months of the list's month (by the end of " + ", ".join(YM(T + h) for h in (12, 24, 36)) + ")", list=YM(T), units=len(z), gw=round(z.mw.sum() / 1e3, 1), totals=sums(z, dict(promised=None, ours="p{h}", table="stat{h}")), rule="a unit counts when a later file of EIA-860M gives an operating month up to that month under the same plant and generator number, or under new numbers joined by the rule in augur/plantdates.py follow()",
             expect=dict(units_due12=int((z.togo <= 12).sum()), sum12=round(float(z.p12[z.togo <= 12].sum()), 1), weakest100=round(float(weak.nsmallest(100, "p12").p12.sum()), 1)), weakest=weak.nsmallest(100, "p12").key.tolist(), latest=weak.sort_values(["togo", "p12"], ascending=[False, True]).key.head(100).tolist(),
             chances=[[r.key, r.b, round(r.mw, 1), int(r.st), YM(r.am), round(r.p12, 3), round(r.p24, 3), round(r.p36, 3), round(r.stat12, 3), round(r.stat24, 3), round(r.stat36, 3)] for r in U.itertuples()])
    b = json.dumps(J, ensure_ascii=False, separators=(",", ":")).encode(); out.write_bytes(b); h = hashlib.sha256(b).hexdigest()
    with open(L / "seals.txt", "a", encoding="utf8", newline="") as q: q.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M} ET {out.name} {h}\n")
    print(out.name, h[:12], json.dumps(J["totals"]), J["expect"])


def settle(name: str = "plants", month: str = "2026-11"):
    """score a sealed list against the newest file; run get + read + mend first"""
    import json
    J = json.loads((HERE.parents[1] / "ledger" / "world2027" / f"{name}_{month}.json").read_text(encoding="utf8")); f = pd.read_parquet(D / "ready2.parquet"); T = int(f.t.max()); t = int(month[:4]) * 12 + int(month[5:]) - 1; z = pd.DataFrame(J["chances"], columns="key b mw st due p12 p24 p36 stat12 stat24 stat36".split()).merge(f[f.t == t][["key", "togo", "T"]], on="key", how="left")
    for h in (12, 24, 36):
        if t + h > T: print(h, "months: wait for the file of", YM(t + h)); continue
        a = z[z.togo <= h]; y = (a["T"] <= h).astype(float); w = a.mw / 1e3; print(h, "months:", len(a), "units, came", round(y.mean(), 3), "said", round(a[f"p{h}"].mean(), 3), "| error ours", round(((a[f"p{h}"] - y) ** 2).mean(), 4), "table", round(((a[f"stat{h}"] - y) ** 2).mean(), 4), "| GW promised", round(w.sum(), 1), "ours", round((w * a[f"p{h}"]).sum(), 1), "came", round((w * y).sum(), 1))
        if h == 12: g = z.set_index("key")["T"]; print("not running: our 100", int((~(g.reindex(J["weakest"]) <= 12)).sum()), "| 100 latest dates", int((~(g.reindex(J["latest"]) <= 12)).sum()))



if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
