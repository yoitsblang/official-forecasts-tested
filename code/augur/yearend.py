"""F479: does Connecticut rush to spend before June 30? Rules: research/yearend/PLAN.md.
python -m augur.yearend get | count"""
import json, sys, time, urllib.parse, urllib.request
import pandas as pd
D = "AUGUR_DATA/yearend/"
WAIT = "54060 54150 54151 54153 54154 55700 53920 55610 55690 54180 54200 54240 54020 54190".split(); MUST = "54050 54040 54140 53331 53338 53334 54090".split()

def get():
    fr = []
    for a in WAIT + MUST:
        q = {"$select": "date_trunc_ym(invoice_date) as m,fund_code,program,sum(amount) as s,count(*) as n", "$where": f"account='{a}' and invoice_date>='2019-07-01' and invoice_date<'2026-07-01' and department!='System Benefits Charge subsidy' and department not like 'E V Charging%'", "$group": "date_trunc_ym(invoice_date),fund_code,program", "$limit": 200000}
        d = pd.read_csv(urllib.request.urlopen(urllib.request.Request("https://data.ct.gov/resource/ajdm-rvz7.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"}), timeout=170)); d["account"] = a; fr.append(d); print(a, len(d), round(d.s.sum()), flush=True); time.sleep(.5)
    pd.concat(fr).to_pickle(D + "months.pkl")

def ratio(d, k=6):
    m = d.groupby(["fy", "mo"]).s.sum().unstack().reindex(columns=range(1, 13)).fillna(0); o = m.drop(columns=k).mean(axis=1); return (m[k] / o).round(2).to_dict(), round(m[k].sum() / o.sum(), 3), round(float((m[k] - o).sum()), 0)

def count():
    d = pd.read_pickle(D + "months.pkl"); t = pd.to_datetime(d.m); d["mo"] = t.dt.month; d["fy"] = t.dt.year + (d.mo >= 7); d["w"] = d.account.isin(WAIT); d["gf"] = d.fund_code.astype(str).eq("11000"); out = {}
    for w, a in ((True, "wait"), (False, "must")):
        for g, b in ((True, "general"), (False, "other")):
            q = d[(d.w == w) & (d.gf == g)]; out[a + "_" + b] = {"dollars": round(q.s.sum()), "june": ratio(q), "may": ratio(q, 5), "by_month": {int(k): round(v) for k, v in q.groupby("mo").s.sum().items()}}
            print(a, b, out[a + "_" + b], flush=True)
    q = d[d.w & d.gf]; ag = {}
    for k, z in q.groupby("program"):
        if z.s.sum() >= 1e6: r = ratio(z); ag[k] = [round(z.s.sum()), r[1], r[2], r[0]]
    out["agencies"] = ag; json.dump(out, open("research/yearend/audit.json", "w"), indent=1, default=float)
    for k, v in sorted(ag.items(), key=lambda x: -x[1][2]): print(k, v)

if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
