"""F646: lead results around the limit of 15 ppb.  python -m augur.leadline A|B   Rules: research/leadline/PLAN.md"""
import sys, json, hashlib, numpy as np, pandas as pd
F = "AUGUR_DATA/water/x/SDWA_LCR_SAMPLES.csv"
def load(code="PB90"):
    d = pd.read_csv(F, dtype=str, usecols=["PWSID", "SAMPLE_ID", "SAMPLING_END_DATE", "SAMPLING_START_DATE", "CONTAMINANT_CODE", "RESULT_SIGN_CODE", "SAMPLE_MEASURE", "UNIT_OF_MEASURE"]); d = d[d.CONTAMINANT_CODE == code]; d["v"] = pd.to_numeric(d.SAMPLE_MEASURE, errors="coerce"); d["end"] = pd.to_datetime(d.SAMPLING_END_DATE, errors="coerce"); d["y"] = d.end.dt.year
    d = d[d.v.notna()].drop_duplicates(["PWSID", "SAMPLE_ID", "v"]); d["half"] = [("A" if int(hashlib.md5(x.encode()).hexdigest(), 16) % 2 == 0 else "B") for x in d.PWSID]; d["ppb"] = d.v * (1000 if code == "PB90" else 1); return d
def pile(k, lim=15, lo=(6, 12), hi=(19, 28), deg=2, skip=()):
    h = k.value_counts(); ks = np.array([i for i in list(range(lo[0], lo[1] + 1)) + list(range(hi[0], hi[1] + 1)) if i not in skip]); y = np.log(h.reindex(ks).fillna(0).values + .5); w = np.sqrt(h.reindex(ks).fillna(0).values + 1); c = np.polyfit(ks - lim, y, deg, w=w); t = np.arange(lim - 2, lim + 4); e = np.exp(np.polyval(c, t - lim)); o = h.reindex(t).fillna(0).values
    return dict(obs=o.astype(int).tolist(), exp=e.round().astype(int).tolist(), under=o[:3].sum() / e[:3].sum(), over=o[3:].sum() / e[3:].sum(), step=(o[2] / max(o[3], 1)) / (e[2] / e[3]))
def boot(d, n=200, **k):
    g = d.groupby("PWSID").k.apply(np.array).values; rng = np.random.RandomState(1); r = []
    for _ in range(n): s = np.concatenate(g[rng.randint(0, len(g), len(g))]); p = pile(pd.Series(s), **k); r.append((p["under"], p["over"], p["step"]))
    return np.percentile(np.array(r), [2.5, 97.5], axis=0).round(2).tolist()
if __name__ == "__main__":
    half = sys.argv[1]; d = load(); print(d.UNIT_OF_MEASURE.value_counts().to_dict(), d.RESULT_SIGN_CODE.value_counts(dropna=False).to_dict(), len(d)); d = d[(d.half == half) & (d.ppb > 0) & (d.ppb < 200)]; d["k"] = np.floor(d.ppb + .5 + 1e-7).astype(int)
    print("half", half, len(d), d.PWSID.nunique()); print(d.k.value_counts().sort_index().loc[1:32].to_dict()); o = {}
    for nm, q in (("all", d), ("to 2005", d[d.y <= 2005]), ("2006-2015", d[d.y.between(2006, 2015)]), ("2016 on", d[d.y >= 2016])): o[nm] = pile(q.k, skip=(10, 20, 25)); print(nm, len(q), {a: (round(b, 2) if isinstance(b, float) else b) for a, b in o[nm].items()})
    o["range"] = boot(d, skip=(10, 20, 25)); print("range under, over, step", o["range"]); f = d[(d.ppb * 10).round(6) % 10 != 0]; print("results with decimals", len(f), {a: (round(b, 2) if isinstance(b, float) else b) for a, b in pile(np.floor(f.ppb).astype(int) + 1).items()}, "(k = up to and including k)"); print("tenths 14.0 to 16.4:", (f.ppb.round(1)[f.ppb.between(13.95, 16.95)]).value_counts().sort_index().to_dict())
    json.dump(o, open(f"research/leadline/half_{half}.json", "w"), indent=1, default=float)
