"""F398: new companies per Connecticut town and region, with and without mailbox doors. Plan: research/ctnewco/PLAN.md. python -m augur.ctnewco count | chart
W holds master.csv (n7gp-d28j), hist.csv (ah3s-bes7, starts and stops since 2018) and regions.csv (5c5g-mddb), all from data.ct.gov."""
import json, sys
import pandas as pd

W = "AUGUR_DATA/ctnewco/"; Y = range(2018, 2027); START = ["Business Formation", "Business Registration", "Reinstatement"]; STOP = ["Dissolution", "Withdrawal", "Cancellation"]
CAP, WEST = "Capital", "Western Connecticut"


def master():
    m = pd.read_csv(W + "master.csv", dtype=str); m = m[m.billingstate.fillna("CT").str.upper().isin(["CT", "CONNECTICUT"])]
    r = pd.read_csv(W + "regions.csv"); reg = dict(zip(r.municipality.str.upper(), r.planningregion)); t = m.billingcity.str.upper().str.replace(r"[^A-Z ]", "", regex=True).str.split().str.join(" "); m["town"] = t.where(t.isin(reg)); m["typed"] = m.town
    z = m.billingpostalcode.str.extract(r"^(0?6\d{3})")[0].str.zfill(5)
    c = pd.DataFrame(dict(z=z, town=m.town)).dropna().value_counts().reset_index().drop_duplicates("z").set_index("z").town; m["town"] = m.town.fillna(z.map(c)); m["region"] = m.town.map(reg)
    s = m.billingstreet.fillna("").str.upper().str.replace(r"[.,#]", " ", regex=True); a = s.str.extract(r"^\s*(\d+)[A-Z]?\s+(?:(?:N|S|E|W|NORTH|SOUTH|EAST|WEST)\s+)?([A-Z]{3,})"); m["door"] = (a[0] + " " + a[1] + ", " + m.town).where(a[0].notna()); m["y"] = m.date_registration.str[:4]; return m.set_index("id")


def flows(m):
    h = pd.read_csv(W + "hist.csv", dtype=str); h["y"] = h.filing_date.str[:4]; h = h[h.type.isin(START + STOP)].drop_duplicates(["account", "type", "y"]); h["net"] = h.type.isin(START).map({True: 1, False: -1}); h["new"] = h.type.isin(START[:2]).astype(int); return h.join(m[["town", "region", "door"]], on="account")


def big(m, least=100): n = m[m.y.isin([str(y) for y in Y])].groupby(["door", "y"]).size(); return n[n >= least].groupby("door").max().sort_values(ascending=False)


if __name__ == "__main__" and sys.argv[1] == "look":
    m = master(); h = flows(m); print(m.town.notna().mean(), len(h)); g = h[h.y == "2024"]; print("net 2024 all", g.net.sum(), "with town", g[g.region.notna()].net.sum(), "published 44146 / 38899"); print(g.groupby("region").net.sum().sort_values(ascending=False).to_string())
    p = pd.read_csv(W + "ctdata_towns_2024.csv", sep="\t"); p["mine"] = p.Town.str.upper().map(g.groupby("town").net.sum()); print(p.sort_values("Count", ascending=False).head(15).to_string(index=False)); print(big(m).to_string())


def count():
    m = master(); h = flows(m); b = big(m); one = b.index[0]; r = dict(published_2024=dict(capitol=10447, western=8536), register_read="2026-12-28", busy_addresses=int(len(b)), years={})
    for y in Y:
        g = h[(h.y == str(y)) & h.region.notna()]; d = {}
        for k, x in dict(all=g, without_one=g[g.door != one], without_busy=g[~g.door.isin(b.index)]).items():
            n = x.groupby("region").net.sum(); s = x.groupby("region").new.sum(); d[k] = dict(capitol=int(n[CAP]), western=int(n[WEST]), lead=int(n[CAP] - n[WEST]), state=int(n.sum()), share_capitol=round(n[CAP] / n.sum() * 100, 1), share_western=round(n[WEST] / n.sum() * 100, 1), starts_capitol=int(s[CAP]), starts_western=int(s[WEST]))
        q = g[g.door == one]; d["one_net"] = int(q.net.sum()); d["one_new"] = int(q.new.sum()); d["busy_new"] = int(g[g.door.isin(b.index)].new.sum()); d["stops_state"] = int((g.net < 0).sum()); r["years"][str(y)] = d
    g = h[(h.y == "2024") & h.region.notna()]; r["lead_2024_if_busy_means"] = {}
    for k in (20, 50, 100): x = g[~g.door.isin(big(m, k).index)].groupby("region").net.sum(); r["lead_2024_if_busy_means"][k] = dict(addresses=int(len(big(m, k))), capitol=int(x[CAP]), western=int(x[WEST]), lead=int(x[CAP] - x[WEST]))
    n = m[(m.y == "2026") & m.typed.notna()]; t = n.groupby("town").size().sort_values(ascending=False); w = n[n.door != one].groupby("town").size().sort_values(ascending=False); g = "GLASTONBURY"
    r["towns_2026"] = dict(first=t.head(6).to_dict(), without=w.head(6).to_dict(), town_rank_without=int(list(w.index).index(g) + 1), town_without=int(w[g]), one=int((n.door == one).sum()), share_town=round((n.door == one).sum() / t[g] * 100, 1), share_state=round((n.door == one).mean() * 100, 2), next_addresses=[int(v) for v in n.door.value_counts().iloc[1:5]])
    json.dump(r, open("research/ctnewco/audit.json", "w"), indent=1, default=int); print(r["lead_2024_if_busy_means"], json.dumps(r["towns_2026"], indent=1, default=int))
    for y, d in r["years"].items(): print(y, *[f"{k}: {d[k]['capitol']}/{d[k]['western']} lead {d[k]['lead']} ({d[k]['share_capitol']}/{d[k]['share_western']}%) new {d[k]['starts_capitol']}/{d[k]['starts_western']}" for k in ("all", "without_one", "without_busy")], "| one net", d["one_net"], "new", d["one_new"], "stops", d["stops_state"])


if __name__ == "__main__" and sys.argv[1] == "count": count()


def chart(out="public_repo/findings/img/one-address.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = json.load(open("research/ctnewco/audit.json")); t = r["towns_2026"]; f = t["first"]; one = t["one"]; O, B, G = "#D9541E", "#3E6A93", "#9DB4CC"
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw=dict(width_ratios=[1, 1.12], wspace=.3))
    k = list(f)[::-1]; v = [f[x] for x in k]; a.barh(range(len(k)), v, color=G, height=.66); i = k.index("GLASTONBURY"); a.barh(i, one, left=f["GLASTONBURY"] - one, color=O, height=.66); a.text(f["GLASTONBURY"] - one / 2, i, f"one address: {one:,}", color="white", fontweight="bold", ha="center", va="center")
    for j, x in enumerate(v): a.text(x + 40, j, f"{x:,}", va="center", color="#333")
    a.set_yticks(range(len(k)), [x.title() for x in k]); a.set_xticks([]); a.set_xlim(0, max(v) * 1.15); a.tick_params(length=0); a.set_title("New companies in 2026, by town", loc="left", fontweight="bold", fontsize=14)
    Y_ = [y for y in r["years"] if y <= "2025"]; p = [r["years"][y]["all"]["lead"] for y in Y_]; q = [r["years"][y]["without_one"]["lead"] for y in Y_]; X = range(len(Y_)); b.axhline(0, color="#999", lw=1); b.fill_between(X, q, p, color=O, alpha=.15); b.plot(X, p, color=B, lw=3, marker="o"); b.plot(X, q, color=O, lw=3, marker="o")
    b.text(len(X) - .85, p[-1], f"{p[-1]:,}\nas counted", color=B, fontweight="bold", va="center"); b.text(len(X) - .85, q[-1], f"{q[-1]:,}\nwithout the\none address", color=O, fontweight="bold", va="center"); b.set_xticks(list(X), Y_); b.set_xlim(-.3, len(X) + .55); b.tick_params(length=0); b.set_title("How far the Hartford region is ahead of\nthe Stamford and Danbury region (net new companies)", loc="left", fontweight="bold", fontsize=14)
    for x in (a, b):
        for s in ("top", "right"): x.spines[s].set_visible(False)
    a.spines["bottom"].set_visible(False); fig.text(.012, .012, "Source: Connecticut Business Registry, data.ct.gov, read December 28, 2026. By town: as typed, through December 27. By region: starts and reinstatements minus stops, today's address.", color="#777", fontsize=9.5)
    fig.subplots_adjust(left=.09, right=.985, top=.86, bottom=.12); fig.savefig(out, dpi=140)


if __name__ == "__main__" and sys.argv[1] == "chart": chart()
