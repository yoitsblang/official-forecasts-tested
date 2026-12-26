"""F337: at the end of a car lease, is the car worth more than its buyout price?   python -m augur.leaseend index | get [workers] | exam
Source: Form ABS-EE, exhibit 102 (every lease in the public lease trusts, monthly), SEC EDGAR, free of rights."""
import io, re, sys, time, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd
import requests

D = DATA / "lease"; UA = {"User-Agent": "augur-research/0.5 (public research; contact" + "@" + "example.org)"}
TRUST = re.compile(r"(auto(mobile)?|vehicle|lease) leas|lease (owner )?trust|leasing trust", re.I); NOT = re.compile(r"\bLLC\b|\bL\.?P\.?$|\bcorp|\binc\b|\bltd\b|titling|depositor|underwritten|company", re.I)
KEEP = {"assetNumber": "id", "reportingPeriodEndDate": "end", "originationDate": "start", "originalLeaseTermNumber": "term", "scheduledTerminationDate": "due", "vehicleManufacturerName": "make", "vehicleModelName": "model", "vehicleNewUsedCode": "new", "vehicleModelYear": "my", "vehicleTypeCode": "type", "vehicleValueAmount": "msrp", "baseResidualValue": "base", "contractResidualValue": "resid",
        "lesseeCreditScore": "score", "lesseeGeographicLocation": "st", "remainingTermNumber": "left", "zeroBalanceEffectiveDate": "zdate", "zeroBalanceCode": "zcode", "terminationIndicator": "tcode", "liquidationProceedsAmount": "sold", "excessFeeAmount": "excess", "chargedOffAmount": "off", "acquisitionCost": "cost", "reportingPeriodEndingActualBalanceAmount": "bal", "lessorOwnedResidual": "own", "leaseExtended": "ext", "totalActualAmountPaid": "paid", "actualOtherCollectedAmount": "other"}
NUM = "term new my type msrp base resid score left sold excess off cost bal paid other".split()


def _get(u, tries=5):
    for k in range(tries):
        try:
            r = requests.get(u, headers=UA, timeout=180)
            if r.status_code == 200: return r.content
            if r.status_code == 404: return None
        except requests.RequestException: pass
        time.sleep(5 * (k + 1))
    raise RuntimeError(u)


def index(y0=2016, y1=2026):
    D.mkdir(parents=True, exist_ok=True); R = []
    for y in range(y0, y1 + 1):
        for q in range(1, 5):
            if (y, q) < (2016, 4): continue
            t = _get(f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx")
            if t is None: continue
            for l in t.decode("latin1").splitlines():
                if l.startswith("ABS-EE"):
                    m = re.match(r"(ABS-EE(?:/A)?)\s+(.*?)\s+(\d+)\s+(\d{4}-?\d\d-?\d\d)\s+(\S+)\s*$", l)
                    if m and TRUST.search(m[2]) and not NOT.search(m[2]): R.append(m.groups())
            print(y, q, len(R), flush=True); time.sleep(.3)
    I = pd.DataFrame(R, columns=["form", "trust", "cik", "filed", "path"]); I["acc"] = I.path.str.extract(r"([\d-]+)\.txt"); I = I.drop_duplicates("acc"); I.to_parquet(D / "index.parquet"); print(I.groupby(I.trust.str.replace(r"\s*20\d\d.*", "", regex=True)).agg(n=("acc", "size"), a=("filed", "min"), b=("filed", "max")).to_string())


def parse(b):
    """All leases of one filing as a table."""
    X = []
    if b[:2] == b"PK": z = zipfile.ZipFile(io.BytesIO(b)); parts = (z.read(n) for n in z.namelist() if n.lower().endswith(".xml"))
    else: parts = [b]                                                        # the full text file, when the server cannot make the zip
    for s in parts:
        if b[:2] == b"PK" and b"autolease" not in s[:2000].lower(): continue
        s = s.decode("utf8", "replace")
        for a in re.split(r"</(?:\w+:)?assets>", s)[:-1]:
            v = dict(re.findall(r"<(?:\w+:)?(\w+)>([^<]*)</", a)); X.append([v.get(k) for k in KEEP])
    if not X: return None
    t = pd.DataFrame(X, columns=list(KEEP.values()))
    for c in NUM: t[c] = pd.to_numeric(t[c], errors="coerce").astype("float32")
    return t


def one(r):
    from types import SimpleNamespace
    r = SimpleNamespace(cik=r[3], acc=r[6]); f = D / "m" / f"{r.acc}.parquet"
    if f.exists(): return 0
    u = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.acc.replace('-', '')}/{r.acc}"
    try:
        try: b = _get(u + ".zip", 2); t = parse(b) if b else None
        except (RuntimeError, zipfile.BadZipFile): t = None
        if t is None: b = _get(u + ".txt"); t = parse(b) if b else None
    except Exception as e:
        with open(D / "failed.txt", "a") as g: g.write(f"{r.acc} {e!r}\n")
        return -1
    if t is None: t = pd.DataFrame(columns=list(KEEP.values()))
    n = len(t); t["zd"] = pd.to_datetime(t.zdate, format="%m/%Y", errors="coerce"); t["e"] = pd.to_datetime(t.end, format="%m-%d-%Y", errors="coerce")
    gone = (t.sold > 0) | (t.zd >= t.e - pd.Timedelta(days=62)) | (t.off.abs() > 0); w = D / "t" / f"{r.acc}.parquet"; t.loc[t.tcode.notna() | t.zcode.notna(), ["id", "end", "tcode", "zcode", "zdate", "left"]].to_parquet(w)
    st = D / "all" / f"{r.cik}.parquet"
    if n and not st.exists(): t.drop(columns=["zd", "e"]).to_parquet(st)
    t[gone].drop(columns=["zd", "e"]).to_parquet(f); return n


def get(workers=3, where=None):
    for d in ("m", "t", "all"): (D / d).mkdir(exist_ok=True)
    I = pd.read_parquet(D / "index.parquet").sort_values("filed"); I = I if where is None else where(I); t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for i, n in enumerate(ex.map(one, list(I.itertuples(name=None)))):
            if i % 25 == 0: print(i, len(I), n, round(time.time() - t0), flush=True)


LAST = pd.Timestamp("2021-12-31")                                               # nothing after this day is looked at before the claims are written


def cases(last=LAST):
    """One row per finished lease: how it ended, when, and what a returned car brought."""
    I = pd.read_parquet(D / "index.parquet"); have = {f.stem for f in (D / "m").glob("*.parquet")}; I = I[I.acc.isin(have)].copy(); I["mk"] = I.trust.str.split().str[0].str.upper().str.replace("MERCEDEZ", "MERCEDES"); I["filed"] = pd.to_datetime(I.filed.str.replace("-", "")); I = I[I.filed <= last + pd.Timedelta(days=62)]; O = []
    for cik, g in I.sort_values("filed").groupby("cik", sort=False):
        a = [(x.acc, x.filed) for x in g.itertuples()]; m = pd.concat([pd.read_parquet(D / "m" / f"{k}.parquet").assign(o=i, filed=f) for i, (k, f) in enumerate(a)], ignore_index=True); u = pd.concat([pd.read_parquet(D / "t" / f"{k}.parquet").assign(o=i, filed=f) for i, (k, f) in enumerate(a)], ignore_index=True)
        for t in (m, u): t["e"] = pd.to_datetime(t.end, format="%m-%d-%Y", errors="coerce").fillna(t.filed - pd.offsets.MonthEnd(1)); t.drop(t.index[t.e > last], inplace=True)
        m = m.drop_duplicates(["id", "e"], keep="last"); u = u.drop_duplicates(["id", "e"], keep="last").sort_values("e"); u = u[u.tcode.notna() | u.zcode.isin(["1", "2", "3"])]
        k = u.groupby("id").agg(tcode=("tcode", "last"), zcode=("zcode", "last"), seen=("e", "first"), zdate=("zdate", "last"))
        p = m[m.sold > 0].sort_values("sold"); q = p.groupby("id").agg(sold=("sold", "sum"), big=("sold", "last"), sale=("e", "last"), parts=("sold", "size")); ex = m.groupby("id")[["excess", "off"]].sum()
        st = pd.concat([m, pd.read_parquet(D / "all" / f"{cik}.parquet")] if (D / "all" / f"{cik}.parquet").exists() else [m], ignore_index=True); st = st[st.resid.notna()].drop_duplicates("id")[["id", "start", "term", "due", "make", "model", "new", "my", "type", "msrp", "base", "resid", "score", "st", "cost"]].set_index("id")
        t = st.join(k, how="inner").join(q).join(ex); t["mk"] = g.mk.iloc[0]; t["trust"] = g.trust.iloc[0]; t["cik"] = cik; O.append(t.reset_index())
    t = pd.concat(O, ignore_index=True); t["z"] = pd.to_datetime(t.zdate, format="%m/%Y", errors="coerce"); t["due"] = pd.to_datetime(t.due, format="%m/%Y", errors="coerce"); t["start"] = pd.to_datetime(t.start, format="%m/%Y", errors="coerce"); return t


MAIN = ["FORD", "GM", "NISSAN", "WORLD"]                                          # lenders whose files show what a returned car brought (BMW: never; Mercedes: returned and bought not told apart; Volkswagen: apart, shown alone)
EV = r"BOLT|\bLEAF\b|MACH-?E|LIGHTNING|\bID\.? ?4|E-?TRON|ARIYA|LYRIQ|BZ4X|SOLTERRA|BLAZER EV|EQUINOX EV|HUMMER|TAYCAN|\bRZ|Q4 ?E|OPTIQ|PROLOGUE|SILVERADO EV"


def ready(t):
    """Leases that ran to about their end (at most 3 months early or late), returned or bought."""
    t = t.copy(); t["model"] = t.model.astype(str).str.upper().str.replace(r"\s+", " ", regex=True).str.strip(); t["e"] = t.z.fillna(t.seen.dt.to_period("M").dt.to_timestamp()); t["late"] = (t.e.dt.year - t.due.dt.year) * 12 + t.e.dt.month - t.due.dt.month
    t = t[(t.late.abs() <= 3) & t.tcode.isin(["1", "2"]) & (t.resid > 2000) & (t.msrp > 8000) & (t.resid / t.msrp).between(.15, .95)]; t = t[~((t.mk == "NISSAN") & (t.e < "2018-10-01"))]
    t["r"] = t.sold / t.resid; t["ret"] = t.tcode == "2"; t["ok"] = t.ret & t.r.between(.2, 3); t["gap"] = (t.sold - t.resid).where(t.ok); t["m"] = t.e.dt.year * 12 + t.e.dt.month - 1; t["s"] = t.sale.dt.year * 12 + t.sale.dt.month - 1; t["k"] = t.mk + "|" + t.model; t["ev"] = t.model.str.contains(EV, regex=True); t["y"] = np.log(t.sold / t.msrp).where(t.ok); t["c"] = np.log(t.resid / t.msrp); return t.reset_index(drop=True)


def inputs(t):
    """For every lease what was known two months before its end: recent sales of the lender, the model and the model with the same model year."""
    t = t.copy(); o = t[t.ok]; M = range(int(t.m.min()), int(t.m.max()) + 1); A = []
    for m in M:
        w = t[t.m == m]
        if not len(w): continue
        h = o[(o.s <= m - 2) & (o.s > m - 14)].copy(); w = w[["k", "mk", "my"]].copy()
        h["u"] = h.y - h.c; h["a"] = m - 2 - h.s; last = h[h.a < 3]; w["lender3"] = w.mk.map(last.groupby("mk").u.mean()); w["lender1"] = w.mk.map(h[h.a < 1].groupby("mk").u.mean()); w["all3"] = last.u.mean(); w["all1"] = h[h.a < 1].u.mean(); w["all12"] = h.u.mean()
        g = last.groupby("k").agg(n3=("u", "size"), u3=("u", "mean"), y3=("y", "mean"), sd=("y", "std")); g["plus3"] = last.assign(p=last.gap > 500).groupby("k").p.mean(); w = w.join(g, on="k"); w["y12"] = w.k.map(h.groupby("k").y.mean()); w["n12"] = w.k.map(h.groupby("k").size())
        q = last.groupby(["k", "my"]).y.agg(["mean", "size"]).rename(columns={"mean": "ym", "size": "nm"}); w = w.join(q, on=["k", "my"]); A.append(w.drop(columns=["k", "mk", "my"]))
    t = t.join(pd.concat(A)); t["base1"] = t["lender3"].fillna(t.all3); n = t.n3.fillna(0); t["ruler"] = (t.u3.fillna(0) * n + 20 * t.base1) / (n + 20); t["my_age"] = t.m / 12 - t.my; t["mon"] = t.m % 12; t["bc"] = np.log((t.base / t.resid).where(t.base > 0)); t["lm"] = np.log(t.msrp); return t


F = ["c", "bc", "lm", "term", "late", "my_age", "mon", "lender3", "lender1", "all3", "all1", "all12", "n3", "u3", "y3", "sd", "plus3", "y12", "n12", "ym", "nm", "score"]


def predict(t, months, back=24):
    """Month by month: learn what is left over the simple model rule, from leases whose sale was reported two months before."""
    import lightgbm as lgb
    O, past = [], {k: {} for k in ("ours", "ruler", "base1")}                    # past: how far whole months were off, a market that moves
    for m in months:
        a = t[t.ok & (t.s <= m - 2) & (t.m > m - 2 - back) & t.ruler.notna()]; w = t[(t.m == m) & t.ruler.notna()].copy()
        if len(a) < 3000 or not len(w): continue
        z = np.clip(a.y - a.c - a.ruler, -1, 1); M = lgb.LGBMRegressor(objective="l1", n_estimators=250, learning_rate=.05, num_leaves=31, min_child_samples=100, subsample=.8, subsample_freq=1, colsample_bytree=.7, n_jobs=4, verbose=-1).fit(a[F], z, sample_weight=.93 ** (m - a.m)); w["ours"] = w.ruler + M.predict(w[F]); lo = a[a.m > m - 8]; e = np.sort((lo.y - lo.c - lo.ruler - M.predict(lo[F])).values)
        for k in ("ours", "ruler", "base1"): d = e if k == "ours" else np.sort((lo.y - lo.c - lo[k]).dropna().values); know = [v for j, v in past[k].items() if m - 15 <= j <= m - 3] or [0.]; w["p_" + k] = np.mean([1 - np.searchsorted(d, np.log(1 + 500 / w.resid) - w[k] - v) / len(d) for v in know], axis=0); past[k][m] = float((w.y - w.c - w[k])[w.ok].median()) if w.ok.any() else 0.
        O.append(w)
    return pd.concat(O)


def facts(t, w=None):
    """What drivers did and what it was worth, year by year, and whether models keep their place."""
    r = t[t.mk.isin(MAIN)]; o = r[r.ok].copy(); o["yr"] = o.m // 12; R = {}; g = o.groupby("yr"); f = lambda x, d=3: round(float(x), d)
    R["returned, by year"] = {int(y): dict(cars=len(v), worth_more=f((v.gap > 500).mean()), middle_gap=f(v.gap.median(), 0), when_more=f(v.gap[v.gap > 500].median(), 0), given_away_million=f(v.gap[v.gap > 500].sum() / 1e6, 1)) for y, v in g}
    r = r.assign(yr=r.m // 12); R["bought or traded, share"] = {int(y): f(1 - v.ret.mean()) for y, v in r.groupby("yr")}; R["by lender"] = {k: {int(y): [len(v), f((v.gap > 500).mean()), f(v.r.median())] for y, v in q.groupby("yr")} for k, q in o.groupby("mk")}
    a = o.groupby(["yr", "k"]).r.agg(["size", "mean"]).reset_index(); a = a[a["size"] >= 200]; a["d"] = a["mean"] - a.k.map(o.groupby("k").mk.first()).to_frame("mk").assign(yr=a.yr).merge(o.groupby(["yr", "mk"]).r.mean().rename("b").reset_index(), on=["yr", "mk"], how="left").b.values; P = a.pivot(index="k", columns="yr", values="d"); R["models keep their place"] = {f"{y} to {y + 1}": [int((P[y].notna() & P[y + 1].notna()).sum()), f(P[y].corr(P[y + 1], method="spearman"))] for y in P.columns if y + 1 in P.columns}
    R["models"] = {int(y): {k: [int(n), f(m)] for k, n, m in v.sort_values("mean")[["k", "size", "mean"]].itertuples(index=False)} for y, v in a.groupby("yr")}
    e = o[o.ev]; R["electric"] = {int(y): [len(v), f(v.r.median()), f((v.gap > 500).mean()), f(v.gap.median(), 0)] for y, v in e.groupby("yr") if len(v) >= 50}
    if w is not None: w = w.assign(b=pd.cut(np.exp(w.ruler), [0, .8, .9, 1, 1.1, 1.25, 9]), yr=w.m // 12); R["share bought by what the model lately brought over the buyout price"] = {int(y): {str(k): [len(v), f(1 - v.ret.mean())] for k, v in z.groupby("b", observed=True) if len(v) > 100} for y, z in w.groupby("yr")}
    return R


def judge(w, B=1000):
    """Mean absolute error in percent of the buyout price, and log loss of 'worth at least $500 more'; whole months resampled."""
    w = w[w.ok].copy(); E = {k: (np.exp(v) - w.r).abs() * 100 for k, v in dict(zero=0 * w.c, lender=w.base1, model=w.ruler, ours=w.ours).items()}; y = (w.gap > 500).values; q = lambda p: np.clip(p, .01, .99); LL = {k: -(y * np.log(q(p)) + (1 - y) * np.log(1 - q(p))) for k, p in dict(lender=w.p_base1, model=w.p_ruler, ours=w.p_ours).items()}
    R = dict(cars=len(w), miss={k: round(float(v.mean()), 2) for k, v in E.items()}, came=round(float(y.mean()), 3), said=round(float(w.p_ours.mean()), 3), loss={k: round(float(np.mean(v)), 4) for k, v in LL.items()}); G = w.groupby("m").ngroup().values; n = G.max() + 1; r = np.random.default_rng(3); s = lambda v: np.bincount(G, np.asarray(v, float), n)
    for nm, D_ in (("miss", E), ("loss", LL)):
        for k in D_:
            if k == "ours": continue
            a, b = s(D_["ours"]), s(D_[k]); x = [(lambda i: 100 * (1 - a[i].sum() / b[i].sum()))(r.integers(0, n, n)) for _ in range(B)]; R[f"{nm}: ours better than {k}"] = [round(100 * (1 - a.sum() / b.sum()), 1), *np.round(np.percentile(x, [2.5, 97.5]), 1).tolist(), f"{int((a < b).sum())} of {n} months"]
    R["bands"] = [[f"{i.left:.1f} to {i.right:.1f}", len(g), round(float(g.p_ours.mean()), 3), round(float((g.gap > 500).mean()), 3)] for i, g in w.groupby(pd.cut(w.p_ours, np.linspace(0, 1, 6), include_lowest=True), observed=True)]; return R


def exam():
    """Once: leases that ended January 2023 to August 2026."""
    import json
    f = D / "cases_all.parquet"; C = ["id", "mk", "model", "k", "my", "msrp", "base", "resid", "score", "term", "st", "ret", "ok", "r", "gap", "sold", "m", "s", "late", "ev", "y", "c"]
    if not f.exists(): ready(cases(pd.Timestamp("2026-11-30"))).to_parquet(f)     # made on December 26, 4:07 PM; the run was then stopped for lack of memory before any result was printed
    t = pd.read_parquet(f, columns=C)
    for c in ("mk", "st"): t[c] = t[c].astype(object)
    a, b = 2023 * 12, 2026 * 12 + 7; x = inputs(t[t.mk.isin(MAIN) & (t.m >= 2020 * 12) & (t.m <= b)]); w = predict(x, range(2022 * 12, b + 1)); w.to_parquet(D / "pred_exam.parquet"); e = w[w.m >= a]
    R = dict(judge={"all": judge(e), **{str(y): judge(e[e.m // 12 == y]) for y in range(2023, 2027)}, "2022, learning year": judge(w[w.m < a])}, facts=facts(t[t.m <= b], w)); h = e[e.ok & (e.p_ours >= .8)]; R["we had said 80% or more"] = [len(h), round(float((h.gap > 500).mean()), 3), round(float(h.gap.median()))]; z = t[t.mk.eq("VOLKSWAGEN") & t.ok & (t.m <= b)]; R["Volkswagen, alone"] = {int(y): [len(v), round(float(v.r.median()), 3), round(float((v.gap > 500).mean()), 3)] for y, v in z.groupby(z.m // 12)}
    f = Path(__file__).resolve().parents[1] / "research/leaseend/exam.json"; f.write_text(json.dumps(R, indent=0)); print(json.dumps({k: v for k, v in R.items() if k != "facts"})); print(json.dumps({k: v for k, v in R["facts"].items() if k != "models"}))


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "index": index()
    if a == "get": get(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
    if a == "exam": exam()
