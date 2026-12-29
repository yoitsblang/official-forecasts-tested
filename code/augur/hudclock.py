"""City money with a hard stop: CDBG and HOME grants by year (F441).  get | count"""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from augur import january25 as J
from augur.homeidle import FIELDS, TYPES
D = "AUGUR_DATA/hudclock/"


def get():
    """one file per listing and quarter of signing, so that a broken run goes on where it stopped"""
    for prog in ("14.239", "14.218", "14.228"):
        out = {}
        for y in range(2018, 2022):
            for q, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
                f = Path(D + f"part_{prog}_{y}q{q + 1}.json")
                if not f.exists():
                    R, p = [], 1
                    while True:
                        j = J.ask(dict(filters=dict(award_type_codes=TYPES, program_numbers=[prog], time_period=[dict(start_date=f"{y}-{a}", end_date=f"{y}-{b}", date_type="new_awards_only")]), fields=FIELDS, limit=100, page=p, sort="Award Amount", order="desc", subawards=False))
                        R += j["results"]
                        if not j["page_metadata"]["hasNext"]: break
                        p += 1
                    f.write_text(json.dumps(R)); print(prog, y, q + 1, len(R), time.strftime("%H:%M:%S"), flush=True)
                for x in json.loads(f.read_text()): out[x["generated_internal_id"]] = x
        json.dump(list(out.values()), open(D + f"aw_{prog}.json", "w"))


def load(prog):
    d = pd.DataFrame(json.load(open(D + f"aw_{prog}.json"))); n = lambda c: pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["money"], d["paid"], d["covid"] = n("Award Amount"), n("Total Outlays"), n("COVID-19 Obligations"); d["blank"] = d["Total Outlays"].isna()
    x = d["Award ID"].str.replace(r"[^A-Z0-9]", "", regex=True).str.extract(r"^([BM])(\d\d)([A-Z])([A-Z])(\d{6})$")
    d["year"] = pd.to_numeric(x[1]) + 2000; d["kind"] = x[2] + x[3]; d["place"] = x[2] + x[4]; d["st"] = d["Recipient Location"].map(lambda v: (v or {}).get("state_code")); d["name"] = d["Recipient Name"]; return d



def gaps():
    """promised minus paid by programme and year, and by place for the years that have just stopped or stop next"""
    pd.set_option("display.width", 230, "display.max_colwidth", 44); R = []
    for prog in ("14.218", "14.228", "14.239"):
        try: d = load(prog)
        except FileNotFoundError: print("no file", prog); continue
        print(prog, len(d), "kinds", d.kind.value_counts(dropna=False).head(14).to_dict(), "not read", d[d.year.isna()]["Award ID"].str[:6].value_counts().head(8).to_dict())
        plain = {"14.218": ["MC", "UC", "MF", "UF"], "14.228": ["DC", "DF"], "14.239": ["MC", "UC", "DC", "SG", "ST", "MF", "UF"]}[prog]
        d = d[d.kind.isin(plain) & (d.covid <= 0) & (d.money > 0) & (d.year >= 2016)].copy(); d["left"] = d.money - d.paid; print("repeats of grant number", int(d.duplicated("Award ID").sum()), "blank payments", int(d.blank.sum()))
        g = d.groupby("year").agg(grants=("money", "size"), promised=("money", "sum"), left=("left", "sum"), nothing=("paid", lambda v: int((v <= 0).sum()))); g["share"] = g.left / g.promised; print(g.round(4).to_string())
        d["prog"] = prog; R.append(d)
    a = pd.concat(R); a.drop(columns=["Recipient Location"]).to_parquet(D + "all.parquet"); return a


def top():
    a = pd.read_parquet(D + "all.parquet")
    for prog, y in (("14.218", 2019), ("14.239", 2018), ("14.218", 2020), ("14.239", 2019)):
        x = a[(a.prog == prog) & (a.year == y)].sort_values("left", ascending=False); x["sh"] = x.left / x.money; print("==", prog, y, "over $1,000 left:", int((x.left > 1000).sum())); print(x[["name", "st", "Award ID", "money", "left", "sh"]].head(25).to_string(index=False)); c = x[(x.st == "CT") & (x.left > 1)]; print("CT"); print(c[["name", "Award ID", "money", "left", "sh"]].to_string(index=False))



def post(path, body):
    for k in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.usaspending.gov/api/v2/" + path, json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "ResearchClient/1.0"}), timeout=120))
        except Exception as e: err = e; time.sleep(5 * (k + 1))
    raise err


def years(gid):
    """payments of one grant per fiscal year (the last month reported is the year's sum) and what was taken off in fiscal 2026"""
    R, p = [], 1
    while True:
        j = post("awards/funding/", dict(award_id=gid, limit=100, page=p, sort="reporting_fiscal_date", order="desc")); R += j["results"]
        if not j["page_metadata"].get("hasNext"): break
        p += 1
    f = pd.DataFrame(R); out = {}
    for y, g in f.groupby("reporting_fiscal_year"):
        h = g[g.gross_outlay_amount.notna()]
        if len(h): out[str(int(y))] = round(float(h[h.reporting_fiscal_month == h.reporting_fiscal_month.max()].gross_outlay_amount.sum()), 2)
    t = f[(f.transaction_obligated_amount < 0) & (f.reporting_fiscal_year == 2026)]; return dict(paid=out, off2026=round(float(t.transaction_obligated_amount.sum()), 2))


def pace():
    """payment history of every grant that stopped on September 30, 2026, and of those that stop a year later with more than $1,000 left"""
    a = pd.read_parquet(D + "all.parquet"); a = a[a.kind != "DF"]
    k = ((a.prog != "14.239") & (a.year == 2019)) | ((a.prog == "14.239") & (a.year == 2018)); n = (((a.prog != "14.239") & (a.year == 2020)) | ((a.prog == "14.239") & (a.year == 2019))) & (a.left > 1000)
    f = Path(D + "pace.jsonl"); done = {json.loads(l)["id"] for l in open(f)} if f.exists() else set(); todo = [i for i in pd.concat([a[n], a[k & (a.st == 'CT')], a[k & (a.st != 'CT')].sample(frac=1, random_state=7)]).generated_internal_id if i not in done]; print(len(done), "there,", len(todo), "to go", flush=True)
    with open(f, "a") as h, ThreadPoolExecutor(2) as T:
        for m, (i, r) in enumerate(zip(todo, T.map(years, todo))):
            h.write(json.dumps(dict(id=i, **r)) + "\n"); h.flush()
            if m % 200 == 0: print(m, time.strftime("%H:%M:%S"), flush=True)


def table():
    """every grant that stopped on September 30, 2026 or stops a year later, with its yearly payments"""
    import numpy as np
    a = pd.read_parquet(D + "all.parquet"); a = a[a.kind != "DF"].set_index("generated_internal_id"); R = {}
    for l in open(D + "pace.jsonl"): r = json.loads(l); R[r["id"]] = dict(off=r["off2026"], y25=r["paid"].get("2025", 0), y26=r["paid"].get("2026", 0))
    a["kind_of"] = a["prog"].map({"14.218": "city block grant", "14.228": "state block grant", "14.239": "HOME housing grant"}); a["stop"] = np.where(a["prog"] == "14.239", a.year + 8, a.year + 7); a = a[a.stop.isin([2026, 2027])]
    d = a.join(pd.DataFrame(R).T, how="left"); assert not d[(d.stop == 2026)].off.isna().any(); d["share"] = d.left / d.money
    d["lost"] = np.where(d.stop != 2026, np.nan, -d.off)  # only what was really taken off; "promised minus paid" of old grants also holds early payments that are missing in the record
    return d[d["Award ID"] != "B-20-MC-25-0002"]  # Boston: two sums on its own page differ by $1,919,100


def count():
    d = table(); o = Path("research/hudclock"); s = d[d.stop == 2026].copy(); n = d[d.stop == 2027]; m = n[n.left > 1000]; h = n[n["prog"] == "14.239"].sort_values("share", ascending=False).reset_index(); r2 = lambda v: round(float(v), 2)
    s["open"] = s.y26 + s.lost; T = lambda g: dict(grants=len(g), promised=r2(g.money.sum()), open_a_year_before=r2(g.open.sum()), lost=r2(g.lost.sum()), lost_over_1000=int((g.lost > 1000).sum())); N = lambda g: dict(grants=len(g), promised=r2(g.money.sum()), left=r2(g.left.sum()), share=round(float(g.left.sum() / g.money.sum()), 4), over_1000=int((g.left > 1000).sum()))
    b = s[(s["prog"] == "14.239") & (s.open > .4 * s.money) & (s.open > 1000)]; z = m[(m.y26 <= 0) & (m.left > 1e5)]; i = h.index[(h.st == "CT") & h.name.str.contains("STAMFORD")][0]
    J = dict(stopped_2026={k: T(g) for k, g in s.groupby("kind_of")}, stopped_2026_all=T(s), stops_2027={k: N(g) for k, g in n.groupby("kind_of")}, stops_2027_left_over_1000=dict(grants=len(m), left=r2(m.left.sum())), home_2018_with_40_percent_open=dict(grants=len(b), lost_something=int((b.lost > 1000).sum()), open=r2(b.open.sum()), lost=r2(b.lost.sum())), no_payment_in_fiscal_2026_over_100000=dict(grants=len(z), left=r2(z.left.sum())), stamford_rank_home_2019=int(i) + 1, places_home_2019=len(h))
    c = lambda x: x.drop(columns="place").rename(columns={"Award ID": "grant", "name": "place", "money": "promised", "y25": "paid_fiscal_2025", "y26": "paid_fiscal_2026"})
    c(m).sort_values("left", ascending=False)[["place", "st", "kind_of", "grant", "promised", "left", "share", "paid_fiscal_2025", "paid_fiscal_2026"]].round(4).to_csv(o / "stops_2027.csv", index=False); c(s[s.lost > 1000]).sort_values("lost", ascending=False)[["place", "st", "kind_of", "grant", "promised", "lost"]].round(2).to_csv(o / "lost_2026.csv", index=False)
    (o / "summary.json").write_text(json.dumps(J, indent=1)); print(json.dumps(J, indent=0)); print(c(s[s.lost > 1000]).sort_values("lost", ascending=False)[["place", "st", "kind_of", "promised", "lost"]].head(22).to_string()); print(c(s[(s.st == "CT") & (s.lost > 1)])[["place", "kind_of", "promised", "lost"]].to_string()); print(n[(n.st == "CT")].groupby("kind_of").left.sum(), m[m.st == "CT"].left.sum(), h.head(5)[["name", "st", "money", "left", "share"]].to_string()); return J


def picture():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    J = json.loads(Path("research/hudclock/summary.json").read_text()); m = pd.read_csv("research/hudclock/stops_2027.csv"); K = [("HOME housing grant", "HOME housing grants", "#0f766e"), ("state block grant", "Block grants, states", "#1d4ed8"), ("city block grant", "Block grants, cities", "#93c5fd")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.2), dpi=160, gridspec_kw=dict(width_ratios=[1, 1.5])); x = [[J["stopped_2026"][k]["lost"] / 1e6 for k, _, _ in K], [J["stops_2027"][k]["left"] / 1e6 for k, _, _ in K]]; o = [0, 0]
    for i, (_, n, c) in enumerate(K):
        h = [x[0][i], x[1][i]]; a.bar([0, 1], h, bottom=o, color=c, label=n, width=.6); o = [o[0] + h[0], o[1] + h[1]]
    for i in (0, 1): a.text(i, o[i] + 5, f"\\${o[i]:,.0f} million", ha="center", fontsize=12, weight="bold")
    a.set_xticks([0, 1], ["Taken back at the stop of\nSeptember 30, 2026", "Not yet paid out, stops on\nSeptember 30, 2027"]); a.set_yticks([]); a.set_ylim(0, 340); a.legend(frameon=False, loc="upper left", fontsize=9); a.set_title("Whole country", loc="left", fontsize=12, weight="bold")
    t = m[(m.st == "CT") & (m.left > 4e4)].copy(); N = lambda v: v.replace("CITY OF ", "").replace(", CITY OF", "").replace("TOWN OF ", "").replace(" TOWN", "").split(",")[0].title(); t["n"] = [("State of Connecticut" if k == "state block grant" else N(p)) + (", HOME" if k.startswith("HOME") else ", block grant") for p, k in zip(t.place, t.kind_of)]; t = t.sort_values("left"); b.barh(t.n, t.left / 1e3, color=[{k: c for k, _, c in K}[k] for k in t.kind_of], height=.65)
    for i, r in enumerate(t.itertuples()): b.text(r.left / 1e3 + 12, i, f"\\${r.left:,.0f}  ({r.share:.0%} of the grant)", va="center", fontsize=9)
    b.set_xlim(0, 1420); b.set_xticks([]); b.set_title("Connecticut: what has to be used by September 30, 2027", loc="left", fontsize=12, weight="bold")
    for c in (a, b): c.spines[["top", "right", "bottom" if c is b else "left"]].set_visible(False)
    fig.text(.01, .01, "USAspending, payments up to September 30, 2026. Money not yet paid out can already be promised to a project. Connecticut: grants with more than \\$40,000 left.", fontsize=8, color="#475569"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig("public_repo/findings/img/city-money-stop.png"); print(t[["n", "left", "share"]].to_string())


if __name__ == "__main__":
    dict(get=get, gaps=gaps, top=top, pace=pace, count=count, picture=picture)[sys.argv[1]]()
