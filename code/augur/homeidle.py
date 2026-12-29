"""HOME, the yearly federal housing grant: who has not been paid anything for years? (F440)  get | count | stamford"""
import json, os, re, sys, time, urllib.request
import pandas as pd
from augur import january25 as J
D = "AUGUR_DATA/homeidle/"
FIELDS = ["Award ID", "Recipient Name", "Award Amount", "Total Outlays", "COVID-19 Obligations", "Start Date", "End Date", "Base Obligation Date", "Last Modified Date", "Recipient Location", "generated_internal_id"]
TYPES = ["02", "03", "04", "05", "F001", "F002"]


def get():
    out = {}
    for y in range(2019, 2025):
        p = 1
        while True:
            j = J.ask(dict(filters=dict(award_type_codes=TYPES, program_numbers=["14.239"], time_period=[dict(start_date=f"{y}-01-01", end_date=f"{y}-12-31", date_type="new_awards_only")]), fields=FIELDS, limit=100, page=p, sort="Award Amount", order="desc", subawards=False))
            for x in j["results"]: out[x["generated_internal_id"]] = x
            if not j["page_metadata"]["hasNext"]: break
            p += 1
        print(y, len(out), flush=True)
    json.dump(list(out.values()), open(D + "awards.json", "w"))


def load():
    d = pd.DataFrame(json.load(open(D + "awards.json"))); n = lambda c: pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["money"], d["paid"], d["covid"] = n("Award Amount"), n("Total Outlays"), n("COVID-19 Obligations"); d["blank"] = d["Total Outlays"].isna()
    x = d["Award ID"].str.replace(r"[^A-Z0-9]", "", regex=True).str.extract(r"^M(\d\d)([A-Z])([A-Z])(\d{6})$"); d["year"] = pd.to_numeric(x[0]) + 2000; d["kind"] = x[1] + x[2]; d["place"] = x[1] + x[3]
    d["st"] = d["Recipient Location"].map(lambda v: (v or {}).get("state_code")); d["name"] = d["Recipient Name"]; return d


def count():
    d = load(); print(len(d), "grants; number not read:", int(d.year.isna().sum()), d[d.year.isna()]["Award ID"].head(8).tolist()); print(d.groupby("kind", dropna=False).size().to_dict())
    d = d[(d.covid <= 0) & (d.kind.str[1] != "P") & d.year.between(2020, 2024) & (d.money > 0)]
    print("blank payment fields:", int(d.blank.sum()), "repeats of place and year:", int(d.duplicated(["place", "year"]).sum()))
    g = d.groupby("place").agg(name=("name", "last"), st=("st", "last"), years=("year", "nunique"), promised=("money", "sum"), paid=("paid", "sum")).reset_index(); g = g[g.years >= 4].copy(); g["share"] = g.paid / g.promised
    r = dict(places=len(g), promised=round(g.promised.sum(), 2), paid=round(g.paid.sum(), 2), share=round(g.paid.sum() / g.promised.sum(), 4), median=round(g.share.median(), 4), nothing=int((g.paid <= 0).sum()), nothing_promised=round(g[g.paid <= 0].promised.sum(), 2), at_most_5=int((g.share <= .05).sum()), at_most_10=int((g.share <= .10).sum()))
    y = d[d.place.isin(g.place)].groupby("year").agg(promised=("money", "sum"), paid=("paid", "sum")); r["by_year"] = (y.paid / y.promised).round(3).to_dict(); print(json.dumps(r, indent=1)); json.dump(r, open("research/homeidle/summary.json", "w"), indent=1)
    g = g.sort_values(["share", "promised"], ascending=[True, False]); g.round(4).to_csv("research/homeidle/places.csv", index=False); print(g.head(45).to_string(index=False)); print(g[g.st == "CT"].to_string(index=False))


def stamford():
    """The city's own grants, 2018 to 2026, with the homelessness money of 2021 (raw file: one search for the city on USAspending)"""
    d = pd.DataFrame(json.load(open(D + "stamford.json"))); d = d[d["Award ID"].str.match(r"M\d\d-M[CP]090204")].copy(); d["year"] = 2000 + d["Award ID"].str[1:3].astype(int); d["arp"] = d["Award ID"].str.contains("MP")
    d["promised"] = pd.to_numeric(d["Award Amount"]); d["paid"] = pd.to_numeric(d["Total Outlays"]).fillna(0); d = d[d.year >= 2018].sort_values(["arp", "year"])[["Award ID", "year", "arp", "promised", "paid", "End Date"]]
    d.to_csv("research/homeidle/stamford.csv", index=False); print(d.to_string(index=False)); return d


def img(out="public_repo/findings/img/stamford-home-money.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    d = stamford(); paid, left, ink, soft, bg = "#2F7F86", "#D9622B", "#1F2933", "#5F6B76", "#FBFAF7"
    fig, ax = plt.subplots(figsize=(11, 6), dpi=160); fig.patch.set_facecolor(bg); ax.set_facecolor(bg); n = len(d)
    for i, r in enumerate(d.itertuples()):
        y = n - 1 - i; ax.barh(y, r.paid, color=paid, height=.66); ax.barh(y, r.promised - r.paid, left=r.paid, color=left, height=.66)
        ax.text(-22000, y, "2021 homelessness money" if r.arp else str(r.year), ha="right", va="center", fontsize=11.5, color=ink)
        t = f"\\${r.paid:,.0f} of \\${r.promised:,.0f} paid" if r.paid > 0 else f"\\$0 of \\${r.promised:,.0f} paid"
        ax.text(r.promised + 14000, y, t, ha="left", va="center", fontsize=11, color=ink)
    ax.set_xlim(-10000, 2150000); ax.set_ylim(-.6, n - .4); ax.axis("off")
    fig.text(.035, .955, "Stamford's federal housing money, grant by grant", fontsize=18, fontweight="bold", color=ink, va="top")
    fig.text(.035, .885, "The yearly HOME grant for affordable housing, and the one-time grant for people without a home.", fontsize=11.5, color=soft, va="top")
    fig.text(.035, .838, "\u25A0", fontsize=14, color=paid, va="top"); fig.text(.057, .835, "paid out", fontsize=11.5, color=ink, va="top"); fig.text(.15, .838, "\u25A0", fontsize=14, color=left, va="top"); fig.text(.172, .835, "not paid out", fontsize=11.5, color=ink, va="top")
    fig.text(.035, .03, "Payments up to September 30, 2026. Source: USAspending.gov, program 14.239", fontsize=9.5, color=soft)
    fig.subplots_adjust(left=.235, right=.985, top=.79, bottom=.075); fig.savefig(out); print(out)


if __name__ == "__main__":
    dict(get=get, count=count, stamford=stamford, img=img)[sys.argv[1]]()
