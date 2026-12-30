"""F599: which companies will the state warn next? get CUT | practice | exam | seal. Plan: research/nextnotice/PLAN.md"""
import sys, os, time, requests, pandas as pd
D = "AUGUR_DATA/nextnotice/"; UA = {"User-Agent": "ResearchClient/1.0"}; REG = "AUGUR_DATA/liens/ct_reg.csv"
END = "'Certificate of Dissolution/Revocation','Certificate of Dissolution','Certificate of Withdrawal','Statement of Withdrawal Registration','Certificate of Merger','Certificate of Cancellation','Certificate of Conversion','Cancellation of Registration'"

def grp(sel, where):
    out, off = [], 0
    while True:
        for t in range(5):
            try:
                r = requests.get("https://data.ct.gov/resource/ah3s-bes7.json", params={"$select": "account," + sel, "$where": where, "$group": "account", "$order": "account", "$limit": 50000, "$offset": off}, headers=UA, timeout=600)
                if r.ok: break
            except Exception as e: print("again", e, flush=True)
            time.sleep(10)
        r.raise_for_status(); j = r.json(); out += j; off += 50000; print(where[:60], off, len(out), flush=True)
        if len(j) < 50000: return pd.DataFrame(out).set_index("account")

def get(cut):
    os.makedirs(D, exist_ok=True); w = f"filing_date<'{cut}' AND "
    a = grp("max(report_year) as ry,max(filing_date) as rd,count(*) as nr", w + "filing_type='Annual Report'")
    b = grp("max(filing_date) as ed", w + f"filing_type in({END})"); c = grp("max(filing_date) as bd", w + "filing_type in('Certificate of Reinstatement','Revocation of Dissolution')"); d = grp("max(filing_date) as nd,count(*) as nn", w + "filing_type='Notice of Intent to Dissolve/Revoke'")
    a.join([b, c, d], how="outer").to_pickle(D + f"state_{cut}.pkl")

def table(cut, until=None):
    s = pd.read_pickle(D + f"state_{cut}.pkl"); r = pd.read_csv(REG, dtype=str, usecols=["id", "status", "sub_status", "business_type", "date_registration", "business_name_in_state_country", "billingstate"]).drop_duplicates("id").set_index("id")
    r["reg"] = pd.to_datetime(r.date_registration.str[:10], errors="coerce"); r = r[(r.reg < cut) & ~r.status.isin(["Rejected", "Expired Reservation", "Reserved"])]
    t = r.join(s); t["ry"] = pd.to_numeric(t.ry, errors="coerce"); t = t[t.ed.isna() | (t.bd.notna() & (t.bd >= t.ed))]; t["regy"] = t.reg.dt.year
    if until:
        w = pd.read_pickle("AUGUR_DATA/closedholder/wave.pkl"); w = w[w.filing_type.str.startswith("Notice") & (w.d >= cut) & (w.d <= until)]; t["y"] = t.index.isin(w.account); print("open companies", len(t), "noticed", t.y.sum(), "of", w.account.nunique(), "notices in the window")
    return t

if __name__ == "__main__":
    if sys.argv[1] == "get": get(sys.argv[2])
    elif sys.argv[1] == "look":
        t = table("2025-06-01", "2025-09-30"); t["ry2"] = t.ry.fillna(0).astype(int).clip(lower=2015).where(t.ry.notna(), 0); g = t.groupby("ry2").y.agg(["size", "sum", "mean"]).round(3); print(g)
        q = t[t.ry2.isin([0, 2015, 2021, 2022, 2023, 2024])]; print(q.pivot_table(index="regy", columns="ry2", values="y", aggfunc=["mean", "size"]).tail(14).round(2).to_string()); print(t.groupby("business_type").y.agg(["size", "sum", "mean"]).sort_values("size", ascending=False).head(9).round(3))
    elif sys.argv[1] == "look2":
        t = table("2025-06-01", "2025-09-30"); t["last"] = pd.to_datetime(t.rd.str[:10]); t["ly"] = t["last"].dt.year.fillna(0).astype(int).clip(lower=2010).where(t["last"].notna(), 0); t.to_pickle(D + "practice.pkl")
        print(t.groupby("ly").y.agg(["size", "sum", "mean"]).round(3)); z = t[t.ly == 0]; print("never", z.groupby(z.regy.clip(lower=2010)).y.agg(["size", "sum", "mean"]).round(3)); print("status now", pd.crosstab(t.status, t.y)); print("never by type", z.groupby("business_type").y.agg(["size", "sum"]).sort_values("size", ascending=False).head(6))
    elif sys.argv[1] == "look3":
        t = pd.read_pickle(D + "practice.pkl"); a = t[t.ly == 2023].copy(); a["dom"] = a.business_name_in_state_country.fillna("").eq(""); a["m"] = a["last"].dt.month; a["noticed_before"] = a.nd.notna(); a["nd"] = pd.to_datetime(a.nd.str[:10]); a["recent_notice"] = a.nd > a["last"]
        for k in ["business_type", "m", "dom", "recent_notice", "status", "ry"]: print(a.groupby(k, dropna=False).y.agg(["size", "sum", "mean"]).sort_values("size", ascending=False).head(12).round(3))
        L = a[(a.business_type == "LLC") & ~a.recent_notice]; print("LLC no recent notice", len(L), L.y.mean(), L.status.groupby(L.y).value_counts().to_dict()); print(L.groupby([L.reg.dt.year.clip(lower=2018)]).y.agg(["size", "mean"]).round(3))
        S = t[(t.business_type == "Stock") & (t.y)]; print("stock last filing", S["last"].dt.to_period("Q").value_counts().head(12).to_dict(), "never", S["last"].isna().sum())
        b = t[t.y & ~t.ly.isin([2023])]; print("noticed outside rule", len(b), b.business_type.value_counts().head(4).to_dict()); print("their earlier notice", (pd.to_datetime(b.nd.str[:10]) > "2024-06-01").sum(), b.nd.notna().sum()); w = pd.read_pickle("AUGUR_DATA/closedholder/wave.pkl"); w = w[w.filing_type.str.startswith("Notice")].drop_duplicates("account").set_index("account").d; a["d"] = a.index.map(w); print(a[a.y].d.dt.date.value_counts().sort_index().tail(12).to_dict()); b = b.assign(d=b.index.map(w)); print(b.d.dt.date.value_counts().sort_index().to_dict())
    elif sys.argv[1] == "exam":
        for cut, until in (("2025-06-01", "2025-09-30"), ("2026-07-01", "2026-09-30")):
            t = table(cut, until); Y = int(cut[:4]); t["last"] = pd.to_datetime(t.rd.str[:10]); t["ly"] = t["last"].dt.year; t["nd"] = pd.to_datetime(t.nd.str[:10]); nn = ~(t.nd > t["last"]); T = t.business_type
            R = (t.ly == Y - 2) & nn & T.isin(["LLC", "Stock", "B Corp", "LLP"]); L = t["last"] < f"{Y-1}-01-01"
            for k, m, base in (("R", R, t.y), ("R-LLC", R & (T == "LLC"), t.y & (T == "LLC")), ("lazy", L, t.y), ("lazy, no notice since", L & nn, t.y)): print(cut, k, "flagged", m.sum(), "noticed", (m & t.y).sum(), "precision", round(t.y[m].mean(), 3), "caught", round((m & t.y).sum() / base.sum(), 3))
            t.to_pickle(D + f"table_{cut}.pkl")
        print(t.groupby(t.ly.clip(lower=2015).fillna(0)).y.agg(["size", "sum", "mean"]).round(3)); z = t[t.ly.isna()]; print(z.groupby(z.regy.clip(lower=2014)).y.agg(["size", "sum", "mean"]).round(3)); print(t[R].groupby("business_type").y.agg(["size", "mean"]).round(3)); print(t[R & ~t.y].status.value_counts().head(6))
    elif sys.argv[1] == "seal":
        def groups(cut, Y, until=None):
            t = table(cut, until); t["last"] = pd.to_datetime(t.rd.str[:10]); t["nd"] = pd.to_datetime(t.nd.str[:10]); T = t.business_type; a = (t["last"].dt.year == Y - 2) & ~(t.nd > t["last"]) & T.isin(["LLC", "Stock", "B Corp", "LLP"]); b = t["last"].isna() & (t.regy == Y - 2) & t.nd.isna(); return t.assign(g=a.map({True: "report", False: ""}).where(~b, "never")), T
        t, T = groups("2026-01-01", 2026, "2026-09-30"); w = pd.read_pickle("AUGUR_DATA/closedholder/wave.pkl"); w = w[w.filing_type.str.startswith("Notice") & (w.d >= "2026-07-01") & (w.d <= "2026-09-30")]; t["y"] = t.index.isin(w.account)
        q = t[t.g != ""]; print("HALF A YEAR AHEAD (as of Jan 1, 2026)"); print(q.groupby("g").y.agg(["size", "sum", "mean"]).round(3)); print(q.groupby(["g", "business_type"]).y.agg(["size", "mean"]).round(3)); print("both", len(q), q.y.sum(), round(q.y.mean(), 3), "of all", round(q.y.sum() / w.account.nunique(), 3))
        q["m"] = q["last"].dt.month; print(q[(q.g == "report") & (q.business_type == "LLC")].groupby("m").y.agg(["size", "mean"]).round(3).T.to_string())
        n, _ = groups("2026-12-31", 2027); k = n[n.g != ""]; k = k[k.status.str.startswith("Active")]; print("NOW"); print(k.groupby(["g", "business_type"]).size().sort_values(ascending=False).head(8)); k[["g", "business_type", "reg", "last", "billingstate"]].to_pickle(D + "now.pkl"); q.to_pickle(D + "ahead2026.pkl")
        if len(sys.argv) > 2:
            import hashlib; o = k[["g", "business_type"]].copy(); r = q.groupby(["g", "business_type"]).y.agg(["size", "mean"]); o["p"] = [round(float(r["mean"].get((a, b), .3)) if r["size"].get((a, b), 0) >= 30 else .3, 3) for a, b in zip(o.g, o.business_type)]; f = D + "sealed_F599.csv"; assert not os.path.exists(f); o.sort_index().to_csv(f); print(len(o), "expected", round(o.p.sum()), hashlib.sha256(open(f, "rb").read()).hexdigest())
