"""F722: Connecticut's weekly count of active licenses against the register it is made from.  python -m augur.weeklycount"""
import json, re
import pandas as pd, requests
B = "https://data.ct.gov/resource/"; D = "2027-01-01"

def q(t, **k):
    r = requests.get(B + t + ".json", params={"$" + a: b for a, b in k.items()}, timeout=180); r.raise_for_status(); return pd.DataFrame(r.json())

def main():
    w = q("i74x-g8x3", limit=500000); w["n"] = pd.to_numeric(w["count"]); last = w.recordrefreshedon.max(); print("weeks", w.recordrefreshedon.nunique(), w.recordrefreshedon.min()[:10], last[:10]); c = w[w.recordrefreshedon == last].groupby("credential").n.sum()
    r = q("ngch-56tr", select="credential,status,statusreason,count(1) as n,sum(case(expirationdate<'%s',1,true,0)) as past" % D, where="active='1'", group="credential,status,statusreason", limit=50000); r["n"] = pd.to_numeric(r.n); r["past"] = pd.to_numeric(r.past)
    r["off"] = r.status.fillna("").str.contains("LAPS|RETIR|EXPIR|INACTIVE|VOID|SURREND|REVOK|SUSPEND|CLOSED|DECEAS|WITHDR|NULL", case=False) | r.statusreason.fillna("").str.contains("LAPS|EXPIRED|INACTIVE|DECEAS", case=False)
    print(r.groupby("off")[["n", "past"]].sum()); print(r[r.off].groupby(["status", "statusreason"], dropna=False).n.sum().sort_values(ascending=False).head(25).to_string())
    print(r[~r.off].groupby(["status", "statusreason"], dropna=False).agg(n=("n", "sum"), past=("past", "sum")).sort_values("past", ascending=False).head(12).to_string())
    t = pd.DataFrame(dict(count=c, act=r.groupby("credential").n.sum(), off=r[r.off].groupby("credential").n.sum(), past=r.groupby("credential").past.sum())).fillna(0); t["valid"] = t.act - t.past
    m = t[t["count"] > 0]; print("kinds", len(m), "total count", m["count"].sum(), "register active", t.act.sum(), "within 1%", ((m["count"] - m.act).abs() <= .01 * m.act.clip(lower=1)).mean().round(3)); t["over"] = t.off / (t["count"] - t.off).clip(lower=1)
    print("off in total", t.off.sum(), "kinds 500+ over 10%", ((t["count"] >= 500) & (t.over >= .1)).sum()); print(t[(t["count"] >= 200)].sort_values("over", ascending=False).head(25).round(2).to_string()); print(t.sort_values("off", ascending=False).head(15).round(2).to_string()); t.to_csv("research/weeklycount/kinds.csv"); return w, r, t

if __name__ == "__main__": main()
