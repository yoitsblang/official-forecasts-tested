"""F639: small businesses and outside electricity sellers in 13 states (EIA-861, 2024 and 2025). Follows F509 (Connecticut). Rules: plans/shop-power-us.md.  python -m augur.shoppowerus"""
import json
import pandas as pd
D = "AUGUR_DATA/downloads/eia/"


def load(y, state=None):
    d = pd.read_excel(f"{D}Sales_Ult_Cust_{y}.xlsx", header=[0, 1, 2]); d.columns = ["|".join(str(a).strip() for a in c if "Unnamed" not in str(a)) for c in d.columns]
    g = lambda w: [c for c in d.columns if c.endswith(w)][0]; o = pd.DataFrame({"name": d[g("Utility Name")], "svc": d[[c for c in d.columns if "Service Type" in c][0]], "state": d[g("State")], "own": d[g("Ownership")], "obs": d[[c for c in d.columns if "Data Type" in c][0]]})
    for k in ("COMMERCIAL", "RESIDENTIAL"):
        for w, n in (("Revenues", "rev"), ("Sales", "mwh"), ("Customers", "cust")): o[k[0] + n] = pd.to_numeric(d[[c for c in d.columns if c.startswith(k) and w in c][0]], errors="coerce")
        o[k[0] + "c"] = o[k[0] + "rev"] * 100 / o[k[0] + "mwh"]
    return o[o.state == state] if state else o


def small(y):
    """Small-business sellers of all states: commercial sellers only (own type Retail Power Marketer: no town buying groups), observed data, 100+ business accounts using under 50 MWh each; mid = price at which half of the state's accounts is reached."""
    d = load(y); s = d[(d.svc == "Energy") & d.own.eq("Retail Power Marketer") & (d.obs == "O") & (d.Cmwh > 0) & (d.Ccust >= 100) & (d.Cmwh / d.Ccust < 50)].sort_values(["state", "Cc"]).copy()
    c = s.groupby("state").Ccust.cumsum(); t = s.groupby("state").Ccust.transform("sum"); s["mid"] = s.state.map(s[c >= t / 2].groupby("state").Cc.first()); s["extra"] = (s.Cc - s.mid) * s.Cmwh / 100; s["sellers"] = s.groupby("state").name.transform("nunique"); return s


def nation():
    T = {}
    for y in (2024, 2025):
        s = T[y] = small(y); print(y, "states", s.state.nunique(), "sellers", len(s), "accounts", int(s.Ccust.sum()))
        for f in (1.25, 1.5): x = s[s.Cc >= f * s.mid]; print("  at", f, "times the state's middle price:", len(x), "sellers,", int(x.Ccust.sum()), "accounts, extra $ million", round(x.extra.sum() / 1000, 1), "per account $", round(1000 * x.extra.sum() / x.Ccust.sum()))
    j = T[2024].assign(dear=lambda z: z.Cc >= 1.5 * z.mid).merge(T[2025].assign(again=lambda z: z.Cc >= 1.5 * z.mid), on=["name", "state"]); print("in both years", len(j)); print(j.groupby("dear").again.agg(["size", "sum", "mean"]).round(3).to_string())


def save():
    o = {}
    for y in (2024, 2025):
        s = small(y); x = s[s.Cc >= 1.5 * s.mid]; z = s[s.Cc >= 1.25 * s.mid]; o[y] = dict(states=int(s.state.nunique()), sellers=len(s), accounts=int(s.Ccust.sum()), dear_sellers=len(x), dear_accounts=int(x.Ccust.sum()), dear_extra_dollars=round(1000 * x.extra.sum()), at_1_25_accounts=int(z.Ccust.sum()), at_1_25_extra_dollars=round(1000 * z.extra.sum()))
    json.dump(o, open("research/shoppowerus/count.json", "w"), indent=1)


if __name__ == "__main__": nation(); save()
