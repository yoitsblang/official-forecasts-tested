"""Lead pipe money of the infrastructure law, by state (F446).  python -m augur.leadmoney get | funding | count | picture"""
import json, sys
from pathlib import Path
import pandas as pd
from augur import january25 as J
from augur.homeidle import TYPES
D = "AUGUR_DATA/leadmoney/"
LEAD, MASS = "LEAD SERVICE LINE|LEAD PIPE|LSLR|LEAD SERVICE|LEAD LINE", ["99191L22", "99191L23", "99191L24"]
F = ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Total Outlays", "Description", "Base Obligation Date", "Infrastructure Obligations", "Infrastructure Outlays", "Recipient Location", "Awarding Agency"]


def get():
    R, p = [], 1
    while True:
        j = J.ask(dict(filters=dict(award_type_codes=TYPES, program_numbers=["66.468"], time_period=[dict(start_date="2022-01-01", end_date="2026-12-31", date_type="new_awards_only")]), fields=F, limit=100, page=p, sort="Award Amount", order="desc", subawards=False)); R += j["results"]
        if not j["page_metadata"]["hasNext"]: break
        p += 1
    json.dump(R, open(D + "aw.json", "w")); print(len(R)); print(json.dumps(R[0], indent=0)[:1500])


def funding():
    """monthly payments of every grant with infrastructure money -> funding.json; within a fiscal year they are running totals"""
    import concurrent.futures as cf, requests, time
    f = Path(D + "funding.json"); K = json.loads(f.read_text()) if f.exists() else {}
    def one(r):
        if r["Award ID"] in K: return
        R, p = [], 1
        while True:
            for k in range(5):
                try:
                    x = requests.post("https://api.usaspending.gov/api/v2/awards/funding/", json=dict(award_id=r["generated_internal_id"], limit=100, page=p, sort="reporting_fiscal_date", order="asc"), headers={"User-Agent": "ResearchClient/1.0"}, timeout=90)
                    if x.ok: break
                except requests.RequestException: pass
                time.sleep(5 * (k + 1))
            j = x.json(); R += j["results"]
            if not j["page_metadata"]["hasNext"]: break
            p += 1
        K[r["Award ID"]] = [(q["reporting_fiscal_year"], q["reporting_fiscal_month"], q["disaster_emergency_fund_code"], q["transaction_obligated_amount"], q["gross_outlay_amount"]) for q in R]
    with cf.ThreadPoolExecutor(2) as ex: list(ex.map(one, [r for r in json.load(open(D + "aw.json")) if float(r["Infrastructure Obligations"] or 0) > 0 or float(r["Infrastructure Outlays"] or 0) > 0]))
    f.write_text(json.dumps(K)); print(len(K))


def table():
    d = pd.DataFrame(json.load(open(D + "aw.json"))).rename(columns={"Infrastructure Obligations": "promised", "Infrastructure Outlays": "paid", "Award ID": "id"})
    for c in ("promised", "paid"): d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d = d[(d.promised > 0) | (d.paid > 0)].copy(); t = d.Description.fillna("").str.upper(); lead = t.str.contains(LEAD); d["kind"] = "general"
    d.loc[t.str.contains("EMERGING CONTAM|PFAS|PERFLUO"), "kind"] = "pollutants"; d.loc[lead, "kind"] = "lead"
    d["st"] = d["Recipient Location"].map(lambda v: (v or {}).get("state_code")); d["signed"] = pd.to_datetime(d["Base Obligation Date"]); return d[["id", "st", "kind", "signed", "promised", "paid"]]


def paid_by(rows, fy, month):
    """dollars paid by the end of that fiscal month (month 12 = September)"""
    g = {}
    for y, m, _, _, o in rows:
        if o is not None and (y, m) <= (fy, month): g.setdefault(y, {}).setdefault(m, []).append(o)
    return sum(sum(v[max(v)]) for v in g.values())


def count():
    d = table(); K = json.load(open(D + "funding.json")); d["then"] = [paid_by(K[i], 2025, 12) for i in d.id]; d["check"] = [paid_by(K[i], 2099, 12) for i in d.id]; L = d[d.kind == "lead"]; print("month-by-month sum differs from the total paid:", d[(d.check - d.paid).abs() > 1][["id", "kind", "paid", "check"]].to_string())
    share = lambda x: dict(grants=len(x), promised=round(x.promised.sum(), 2), paid=round(x.paid.sum(), 2), percent=round(100 * x.paid.sum() / x.promised.sum(), 2)); old = d[d.signed.dt.year <= 2024]; T = L[L.signed <= "2025-09-30"]
    s = T.groupby("st").agg(grants=("id", "size"), promised=("promised", "sum"), paid_by_sep_2025=("then", "sum"), paid_now=("paid", "sum")).round(2); s["percent_by_sep_2025"] = (100 * s.paid_by_sep_2025 / s.promised).round(2)
    a, b = (old[old.kind == k].groupby("st")[["promised", "paid"]].sum() for k in ("lead", "general")); j = a.join(b, rsuffix="_g", how="inner"); slower = int((j.paid / j.promised < j.paid_g / j.promised_g).sum())
    MA = {g: dict(signed=str(L[L.id == g].signed.iloc[0].date()), promised=float(L[L.id == g].promised.iloc[0]), **{k: round(paid_by(K[g], *w), 2) for k, w in dict(by_june_30_2025=(2025, 9), by_sept_30_2025=(2025, 12), by_nov_30_2025=(2026, 2), now=(2099, 12)).items()}) for g in MASS}
    months = [(y, m) for y in range(2022, 2027) for m in range(1, 13)]; J = dict(lead_all=share(L), lead_signed_2022_24=share(old[old.kind == "lead"]), general_signed_2022_24=share(old[old.kind == "general"]), states_compared=len(j), states_where_lead_is_slower=slower, lead_signed_by_sept_30_2025=dict(grants=len(T), promised=round(T.promised.sum(), 2), paid_by_then=round(T.then.sum(), 2)), at_zero_on_sept_30_2025=list(s[s.paid_by_sep_2025 == 0].index), massachusetts=MA, massachusetts_rank_by_percent=int(s.percent_by_sep_2025.rank(ascending=False)["MA"]), massachusetts_monthly={g: [round(paid_by(K[g], y, m), 2) for y, m in months] for g in MASS})
    J["massachusetts_total"] = {k: round(sum(v[k] for v in MA.values()), 2) for k in ("promised", "by_june_30_2025", "by_sept_30_2025", "by_nov_30_2025", "now")}
    Path("research/leadmoney/summary.json").write_text(json.dumps(J, indent=1)); s.to_csv("research/leadmoney/states.csv", lineterminator="\n"); print(json.dumps({k: v for k, v in J.items() if k != "massachusetts_monthly"}, indent=1))


def picture():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    M = json.loads(Path("research/leadmoney/summary.json").read_text())["massachusetts_monthly"]; f, l = (2023, 1), (2026, 12); g = [(y, m) for y in range(2022, 2027) for m in range(1, 13)]; i = [k for k, w in enumerate(g) if w >= f]; x = list(range(len(i)))  # point k = end of that fiscal month; 0 = October 31, 2022
    fig, a = plt.subplots(figsize=(11, 5.6), dpi=160); Y = [[M[k][n] / 1e6 for n in i] for k in MASS]; a.stackplot(x, Y, colors=["#1e3a5f", "#5b8db8", "#b9cfe0"], labels=[f"{k}, signed {w}" for k, w in zip(MASS, ("August 2022", "April 2024", "March 2025"))])
    p = 36 + 25 / 30; tot = [sum(v) for v in zip(*Y)]; a.axvline(p, color="#b91c1c", lw=2); a.text(p - .5, 74, "November 25, 2025\nthe head of EPA writes: \"ZERO\"", color="#b91c1c", ha="right", va="top", fontsize=11.5, weight="bold")
    s = x[-1] - 12; a.plot([s], [tot[s]], "o", color="black", ms=6); a.annotate(f"\\${tot[s]:.1f} million paid\nby September 30, 2025", (s, tot[s]), (s - 3, tot[s] + 1), ha="right", va="center", fontsize=11, arrowprops=dict(arrowstyle="-", color="#555"))
    a.set_xticks([2 + 12 * k for k in range(4)], [f"January {y}" for y in (2023, 2024, 2025, 2026)]); a.set_xlim(0, len(x) - 1); a.set_ylim(0, 82); a.set_ylabel("Million dollars, running total"); a.spines[["top", "right"]].set_visible(False); a.legend(loc="upper left", frameon=False, title="Federal grant", alignment="left")
    a.set_title("Lead pipe money paid by EPA to Massachusetts", loc="left", fontsize=14, weight="bold"); fig.text(.01, .01, "USAspending.gov, payments by month on the three lead pipe grants (\\$155.3 million together), through September 2026.", fontsize=8.5, color="#555"); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig("public_repo/findings/img/lead-pipe-money.png")


if __name__ == "__main__": dict(get=get, funding=funding, count=count, picture=picture)[sys.argv[1]]()
