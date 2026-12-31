"""F646, final count: one result per system and period, "16" means over 15.0 and up to 16.0.  python -m augur.leadline_final   Rules: research/leadline/PLAN.md"""
import json, numpy as np, pandas as pd
W = "AUGUR_DATA/water/x/"
def base():
    s = pd.read_csv(W + "SDWA_PUB_WATER_SYSTEMS.csv", dtype=str, usecols=["PWSID", "PWS_TYPE_CODE", "POPULATION_SERVED_COUNT"]).drop_duplicates("PWSID"); s = s[(s.PWS_TYPE_CODE == "CWS") & (pd.to_numeric(s.POPULATION_SERVED_COUNT) > 3300)]
    d = pd.read_csv(W + "SDWA_LCR_SAMPLES.csv", dtype=str, usecols=["PWSID", "SAMPLE_ID", "SAMPLING_START_DATE", "SAMPLING_END_DATE", "CONTAMINANT_CODE", "SAMPLE_MEASURE", "SAR_FIRST_REPORTED_DATE"]); d = d[(d.CONTAMINANT_CODE == "PB90") & d.PWSID.isin(s.PWSID)]
    d["ppb"] = (pd.to_numeric(d.SAMPLE_MEASURE, errors="coerce") * 1000).round(4); d["end"] = pd.to_datetime(d.SAMPLING_END_DATE, errors="coerce"); d["rep"] = pd.to_datetime(d.SAR_FIRST_REPORTED_DATE, errors="coerce"); d = d[(d.ppb > 0) & (d.end <= "2026-12-31")]
    d = d.sort_values("rep").drop_duplicates(["PWSID", "SAMPLING_START_DATE", "SAMPLING_END_DATE"], keep="last"); d["k"] = np.ceil(d.ppb - 1e-6).astype(int); d["y"] = d.end.dt.year; return d
def ratio(k): h = k.value_counts(); g = lambda *a: h.reindex(a).fillna(0).sum(); return round(g(16, 17) / g(13, 14), 3), int(g(13, 14)), int(g(16, 17))
def expect(k, lo=(7, 13), hi=(19, 24), deg=2):
    h = k.value_counts(); ks = np.array([i for i in [*range(lo[0], lo[1]), *range(hi[0], hi[1])] if i not in (10, 20)]); y = h.reindex(ks).fillna(0).values; return np.polyfit(ks - 15, np.log(y + .5), deg, w=np.sqrt(y + 1))
if __name__ == "__main__":
    d = base(); g = d.groupby("PWSID").k.apply(np.array).values; R = np.random.RandomState(7); o = {"results": len(d), "systems": d.PWSID.nunique()}
    def rng(q):
        g = q.groupby("PWSID").k.apply(np.array).values; return np.percentile([ratio(pd.Series(np.concatenate(g[R.randint(0, len(g), len(g))])))[0] for _ in range(200)], [2.5, 97.5]).round(2).tolist()
    for nm, q in [("all", d), ("1992-1993", d[d.y.between(1992, 1993)])] + [(f"{a}-{b}", d[d.y.between(a, b)]) for a, b in ((1992, 1996), (1997, 2001), (2002, 2006), (2007, 2011), (2012, 2016), (2017, 2021), (2022, 2026))] + [("one per system", d.sample(frac=1, random_state=1).drop_duplicates("PWSID")), ("with decimals", d[d.ppb % 1 > 0])]: o[nm] = [*ratio(q.k), *rng(q)]
    h = d.k.value_counts(); c = expect(d.k); e = lambda n: float(np.exp(np.polyval(c, n - 15))); o["at_15_16"] = [int(h[15]), int(h[16])]; o["expected_16_18"] = [round(e(n)) for n in (16, 17, 18)]; o["found_16_18"] = [int(h[n]) for n in (16, 17, 18)]; o["share_of_expected_16"] = round(h[16] / e(16), 2); o["next_over_previous"] = {n: round(h[n + 1] / h[n - 1], 2) for n in range(7, 25)}; o["curve"] = c.tolist()
    json.dump(o, open("research/leadline/final.json", "w"), indent=1); h.sort_index().loc[:60].rename_axis("ppb_up_to").rename("results").to_csv("research/leadline/counts.csv"); print(json.dumps(o))
