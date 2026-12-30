"""F596: does a professional agent keep a company from being closed on paper? Plan: research/agentwatch/PLAN.md"""
import pandas as pd
D = "AUGUR_DATA/closedholder/"; L = "AUGUR_DATA/liens/"; NOW = pd.Timestamp("2026-12-30")
BINS = [0, 1, 4, 19, 199, 10**9]; LAB = ["1", "2-4", "5-19", "20-199", "200+"]

def key(s):
    s = s.fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True).str.replace(r"\b(LLC|INC|LLP|PC|P C|CORP|CO|ESQ|ESQUIRE|ATTY|CORPORATION|LTD|L L C)\b", " ", regex=True)
    return s.str.replace(r"\s+", " ", regex=True).str.strip()

def main():
    a = pd.read_csv(L + "agents.csv", dtype=str); a["k"] = key(a.name__c); a = a[a.k != ""].drop_duplicates("business_key")
    a["size"] = a.k.map(a.groupby("k").business_key.nunique()); a = a.set_index("business_key")
    r = pd.read_csv(L + "ct_reg.csv", dtype=str, usecols=["id", "status", "business_type", "date_registration"]).drop_duplicates("id").set_index("id")
    f = pd.read_pickle(D + "wave.pkl"); T = pd.read_pickle(D + "notices.pkl")
    T = T[T.n <= NOW - pd.Timedelta(days=93)].copy(); T["size"] = T.index.map(a["size"]); T["st"] = T.index.map(a.business_state); T["bt"] = T.index.map(r.business_type); T["reg"] = pd.to_datetime(T.index.map(r.date_registration), errors="coerce")
    T["closed"] = T.c.notna(); T["resc"] = T.r.notna() & (T.c.isna() | (T.r < T.c)); T["q"] = T.n.dt.to_period("Q").astype(str); T["g"] = pd.cut(T["size"], BINS, labels=LAB)
    print("companies", len(T), "no agent", T["size"].isna().sum())
    def show(t, name):
        g = t.groupby("g", observed=True).agg(n=("resc", "size"), rescued=("resc", "mean"), closed=("closed", "mean")); print("\n" + name); print(g.round(3).to_string())
    show(T, "ALL"); show(T[T.bt == "LLC"], "LLC"); show(T[T.reg < "2020"], "registered to 2019"); show(T[T.reg >= "2020"], "registered 2020 on"); show(T[T.st == "CT"], "agent in CT")
    print(T.pivot_table(index="q", columns="g", values="resc", observed=True).round(3).to_string()); print(T.q.value_counts().sort_index().to_dict())
    # D
    c = f[f.filing_type.str.contains("Dissolution/Rev")].sort_values("d").drop_duplicates("account", keep="first").set_index("account").d
    ri = f[f.filing_type == "Certificate of Reinstatement"]; k = pd.DataFrame({"c": c}); m = ri[["account", "d"]].merge(k, left_on="account", right_index=True); m = m[m.d >= m.c].groupby("account").d.min(); k["back"] = k.index.map(m); k["days"] = (k.back - k.c).dt.days; k["g"] = pd.cut(k.index.map(a["size"]), BINS, labels=LAB)
    e = k[(k.c >= "2025-09-01") & (k.c < "2026-01-01")]; print("\nclosed Sep-Dec 2025", len(e), "back", e.back.notna().sum(), round(e.back.notna().mean(), 3), "days", e.days.describe().round(0).to_dict()); print(e.groupby("g", observed=True).back.agg(["size", lambda s: s.notna().mean()]).round(3).to_string())
    # C
    G = a.assign(act=a.index.map(r.status).fillna("").str.startswith("Active")).groupby("k").agg(active=("act", "sum"), st=("business_state", lambda s: s.mode().iat[0] if len(s.mode()) else ""), name=("name__c", "first"), typ=("type", "first"), city=("business_city", lambda s: s.mode().iat[0] if len(s.mode()) else ""))
    late = k[(k.c >= "2026-10-01")]; now = f[f.filing_type.str.contains("Dissolution/Rev") & (f.d >= "2026-10-01")].account.unique(); back = set(ri[ri.d >= "2026-10-01"].account); now = [z for z in now if z in a.index]
    q = a.loc[now].assign(back=[z in back for z in now]).groupby("k").agg(shut=("back", "size"), back=("back", "sum")); G = G.join(q).fillna({"shut": 0, "back": 0}); G.to_pickle(D + "offices.pkl")
    O = G[(G.st == "CT") & G.active.between(10, 1500)]; print("\nCT offices 10-1500", len(O), "10+ closed", (O.shut >= 10).sum(), "5+", (O.shut >= 5).sum(), "clients closed", int(O.shut.sum()), "held by 10+", int(O[O.shut >= 10].shut.sum()), "back", int(O.back.sum())); print("closed in window", len(now), "back", len(back & set(now)))
    print("Stamford 5+", ((O.shut >= 5) & (O.city.fillna("").str.upper() == "STAMFORD")).sum())

if __name__ == "__main__": main()
