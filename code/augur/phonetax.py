"""Connecticut's state-assessed phone company property tax against where the fiber is (F443).  count | picture"""
import json, sys
import numpy as np, pandas as pd
D = "AUGUR_DATA/ctaid/"; FOUR = ["Beacon Falls", "Harwinton", "East Haven", "Bloomfield"]; OWN = ["Wallingford", "Cromwell", "Avon", "Durham", "Portland", "Bridgeport"]


def load():
    t = pd.read_csv(D + "rxj3-7avr.csv"); t = t[t.municipality != "Totals"]
    s = t.pivot_table(index="municipality", columns="fiscal_year", values="snet", aggfunc="sum"); s.columns = [c[3:] for c in s.columns]; s = s.rename(index={"Groton (Town)": "Groton"})
    h = pd.read_csv(D + "homes.csv"); s["homes"] = h[h.year == h.year.max()].set_index("town")["_2010_census"]
    B = {r["Municipality"]: r for r in json.load(open(D + "bb_2026_Broadband_Availability_by_Municipality_0.json"))}
    for a, b in (("fiber", "t_loc_tech_50"), ("places", "total_locations"), ("who", "fiber_provs")): s[a] = pd.Series({k: v[b] for k, v in B.items()})
    return s, s[s.homes.notna()].copy()


def fit(x, a="22-23", b="24-25", c="25-26"):
    A = x[[a, b]].values; y = x[c].values; k, *_ = np.linalg.lstsq(A / y[:, None], np.ones(len(y)), rcond=None); e = pd.Series(A @ k / y - 1, x.index); return k, e


def count():
    s, x = load(); L = "25-26"; x["gain"] = x[L] - x["22-23"]; x["per_fiber"] = x[L] / x.fiber; x["value"] = x[L] / .047 / .7; x["value_home"] = x.value / x.homes; f = x.loc[FOUR]; w = x.drop(index="Wallingford")
    k, e = fit(x.drop(index=OWN)); only = x[x.who == "Frontier"]
    R = dict(all_by_year={y: round(float(s[y].sum()), 2) for y in s.columns[:21]}, four=dict(tax=round(float(f[L].sum()), 2), gain=round(float(f.gain.sum()), 2), homes=float(f.homes.sum() / x.homes.sum()), fiber=float(f.fiber.sum() / x.fiber.sum()), share_tax=float(f[L].sum() / x[L].sum()), share_gain=float(f.gain.sum() / x.gain.sum()), share_gain_without_wallingford=float(f.gain.sum() / w.gain.sum())),
             fit=dict(a=float(k[0]), b=float(k[1]), towns=len(e), within1=int((e.abs() < .01).sum()), within3=int((e.abs() < .03).sum()), median=float(e.abs().median())), median_per_fiber=float(x.per_fiber.median()), median_value_home=float(x.value_home.median()), only_frontier=len(only))
    print(json.dumps(R, indent=1)); print(only[["fiber", "22-23", L, "per_fiber"]].round(2).sort_values("per_fiber").to_string()); print(x.sort_values("per_fiber", ascending=False)[["homes", "fiber", "22-23", "23-24", "24-25", L, "per_fiber", "value_home", "who"]].round(2).head(12).to_string())
    print(x.loc[["Stamford", "Hartford", "New Haven", "Darien", "Madison", "Tolland", "Seymour", "Bolton"], ["homes", "fiber", "22-23", L, "per_fiber", "value_home", "who"]].round(2).to_string())
    json.dump(R, open("research/phonetax/summary.json", "w"), indent=1); x[["homes", "fiber", "who", "21-22", "22-23", "23-24", "24-25", L, "per_fiber", "value_home"]].round(2).to_csv("research/phonetax/towns.csv", index_label="town", lineterminator="\n"); return x


def picture():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    x = load()[1]; x["p"] = x["25-26"] / x.fiber; T = FOUR + ["New Haven", "Darien", "Hartford", "Stamford", "Seymour", "Killingworth", "Hebron", "Tolland"]; T = sorted(T, key=lambda t: x.p[t]); c = ["#c2410c" if t in FOUR else "#64748b" for t in T]
    fig, a = plt.subplots(figsize=(10, 6.2), dpi=160); a.barh(T, [x.p[t] for t in T], color=c)
    for i, t in enumerate(T): a.text(x.p[t] + 5, i, f"\\${x.p[t]:,.0f}   (\\${x['25-26'][t]:,.0f} for {int(x.fiber[t]):,} places with fiber)", va="center", fontsize=9)
    a.set_xlim(0, 760); a.spines[["top", "right", "bottom"]].set_visible(False); a.set_xticks([]); a.set_title("Phone company property tax for each place that can get fiber, 2025-26", loc="left", fontsize=13, weight="bold")
    fig.text(.01, .01, "Connecticut OPM (Southern New England Telephone) and the state's 2026 broadband file. In some towns other companies have fiber too.", fontsize=8, color="#475569"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig("public_repo/findings/img/phone-tax-towns.png"); print("ok")


if __name__ == "__main__":
    dict(count=count, picture=picture)[sys.argv[1]]()
