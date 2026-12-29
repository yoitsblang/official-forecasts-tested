"""HOME-ARP, the 2021 homelessness housing money: who was never paid? (F439)  get | count"""
import json, os, sys
import pandas as pd
from augur import january25 as J
D = "AUGUR_DATA/homearp/"
FIELDS = ["Award ID", "Recipient Name", "Award Amount", "Total Outlays", "COVID-19 Obligations", "COVID-19 Outlays", "Start Date", "End Date", "Base Obligation Date", "Last Modified Date", "Recipient Location", "generated_internal_id"]


def get():
    out = []; p = 1
    while True:
        j = J.ask(dict(filters=dict(award_type_codes=["02", "03", "04", "05", "F001", "F002"], program_numbers=["14.239"], def_codes=["V"], time_period=[dict(start_date="2021-03-01", end_date="2026-12-28")]), fields=FIELDS, limit=100, page=p, sort="Award Amount", order="desc", subawards=False))
        out += j["results"]
        if not j["page_metadata"]["hasNext"]: break
        p += 1
    json.dump(out, open(D + "awards.json", "w")); print(len(out))


def load():
    d = pd.DataFrame(json.load(open(D + "awards.json"))).drop_duplicates("generated_internal_id"); n = lambda c: pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["money"], d["covid"], d["paid"], d["total"] = n("Award Amount"), n("COVID-19 Obligations"), n("COVID-19 Outlays"), n("Total Outlays")
    d["name"] = d["Recipient Name"]; d["st"] = d["Recipient Location"].map(lambda x: (x or {}).get("state_code")); d["end"] = pd.to_datetime(d["End Date"]); return d


def count():
    d = load(); print(len(d), "award = covid:", (abs(d.money - d.covid) < 1).sum(), "total = covid outlays:", (abs(d.total - d.paid) < 1).sum()); print(d.end.value_counts().head(4)); d = d[d.covid > 0].copy(); d["share"] = d.paid / d.covid
    t = lambda x: dict(places=int(len(x)), promised=round(float(x.covid.sum()), 2), paid=round(float(x.paid.sum()), 2), share=round(float(x.paid.sum() / x.covid.sum()), 4), never=int((x.paid <= 0).sum()), never_promised=round(float(x[x.paid <= 0].covid.sum()), 2), at_most_5=int((x.share <= .05).sum()), at_most_5_promised=round(float(x[x.share <= .05].covid.sum()), 2), at_most_15=int((x.share <= .15).sum()))
    size = pd.cut(d.covid, [0, 2e6, 5e6, 1e12], labels=["under 2M", "2 to 5M", "over 5M"]); r = dict(all=t(d), by_size={k: t(x) for k, x in d.groupby(size)}, connecticut=t(d[d.st == "CT"]))
    os.makedirs("research/homearp", exist_ok=True); json.dump(r, open("research/homearp/summary.json", "w"), indent=1); print(json.dumps(r, indent=1))
    c = d.sort_values("covid", ascending=False)[["Award ID", "name", "st", "covid", "paid", "share"]]; c.round(4).to_csv("research/homearp/places.csv", index=False)
    print(c[c.st == "CT"].to_string(index=False)); print(c[c.paid <= 0].head(70).to_string(index=False)); g = d.groupby("st").agg(n=("covid", "size"), promised=("covid", "sum"), paid=("paid", "sum"), never=("paid", lambda s: (s <= 0).sum())); g["share"] = g.paid / g.promised; print(g[g.n >= 5].sort_values("share").round(3).to_string())


NAMES = {"CITY OF PHILADELPHIA": "Philadelphia, PA", "CITY OF MILWAUKEE": "Milwaukee, WI", "HARRIS COUNTY": "Harris County, TX", "ST. LOUIS COUNTY, MISSOURI": "St. Louis County, MO", "CITY OF AUSTIN HOUSING": "Austin, TX", "HILLSBOROUGH COUNTY OF": "Hillsborough County, FL", "COUNTY OF PALM BEACH": "Palm Beach County, FL", "CITY OF ALBUQUERQUE": "Albuquerque, NM", "MONTGOMERY COUNTY, MARYLAND": "Montgomery County, MD", "CITY OF SAINT PAUL": "Saint Paul, MN", "CITY OF DAYTON": "Dayton, OH"}


def img(out="public_repo/findings/img/homeless-money-unpaid.png"):
    """the ten largest grants without any payment"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    d = load(); d = d[d.covid > 0]; never = d[d.paid <= 0].sort_values("covid", ascending=False); g = never.head(10); left, ink, soft, bg = "#D9622B", "#1F2933", "#5F6B76", "#FBFAF7"
    fig, ax = plt.subplots(figsize=(11, 6), dpi=160); fig.patch.set_facecolor(bg); ax.set_facecolor(bg); n = len(g)
    for i, r in enumerate(g.itertuples()):
        y = n - 1 - i; ax.barh(y, r.covid, color=left, height=.66); ax.text(-4e5, y, NAMES[r.name], ha="right", va="center", fontsize=11.5, color=ink)
        ax.text(r.covid + 3.5e5, y, f"\\${r.covid / 1e6:.1f} million", ha="left", va="center", fontsize=11, color=ink)
    ax.set_xlim(-2e5, 49e6); ax.set_ylim(-.6, n - .4); ax.axis("off")
    fig.text(.035, .955, "Money for people without a home, given in 2021 and not drawn yet", fontsize=17, fontweight="bold", color=ink, va="top")
    fig.text(.035, .885, f"The ten largest of {len(never)} places with nothing paid out. The money can be used until September 30, 2030.", fontsize=11.5, color=soft, va="top")
    fig.text(.035, .03, "Payments up to September 30, 2026. Source: USAspending.gov, program 14.239, pandemic money", fontsize=9.5, color=soft)
    fig.subplots_adjust(left=.225, right=.985, top=.83, bottom=.075); fig.savefig(out); print(out)


if __name__ == "__main__":
    dict(get=get, count=count, img=img)[sys.argv[1]]()
