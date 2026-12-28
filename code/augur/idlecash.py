"""F427: how much interest do New York's local governments leave on the table?
python -m augur.idlecash get       the Comptroller's account-level files (2023-2025) and the 3-month Treasury bill rate
python -m augur.idlecash count     yields, "asleep" governments, money left on the table -> research/idlecash/audit.json"""
import json, sys, urllib.parse, urllib.request, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "govcash/ny"; R = Path(__file__).parents[1] / "research/idlecash"
CASH, INT = {"200", "201", "230", "231", "450", "451", "452", "453"}, {"2401", "2402"}
KINDS = {"County": "Counties", "City": "Cities", "Town": "Towns", "Village": "Villages", "SchoolDistrict": "School districts", "FireDistrict": "Fire districts"}


def get(years=range(2019, 2026)):
    U = {"User-Agent": "ResearchClient/1.0"}; D.mkdir(parents=True, exist_ok=True); L = []
    for y in years:
        z = D / f"{y}.zip"
        if not z.exists(): z.write_bytes(urllib.request.urlopen(urllib.request.Request("https://wwe1.osc.state.ny.us/localgov/findata/detailedzip.cfm", urllib.parse.urlencode(dict(radRebDebt="reb", radSingleAllYear="acsy", selSingYear=y)).encode(), U), timeout=300).read())
        with zipfile.ZipFile(z) as q:
            for n in q.namelist():
                x = pd.read_csv(q.open(n), dtype=str, encoding="latin1", usecols=["CALENDAR_YEAR", "MUNICIPAL_CODE", "ENTITY_NAME", "COUNTY", "PERIOD_START", "PERIOD_END", "ACCOUNT_CODE", "ACCOUNT_CODE_SECTION", "AMOUNT"]); k = x.ACCOUNT_CODE.str.extract(r"^([A-Z]+)(\d+)"); x["fund"], x["num"] = k[0], k[1]; x["cls"] = n.split("_")[-1][:-4]
                L.append(x[(x.ACCOUNT_CODE_SECTION == "GL") & x.num.isin(CASH) | (x.ACCOUNT_CODE_SECTION == "REVENUE") & x.num.isin(INT)])
    d = pd.concat(L, ignore_index=True); d["AMOUNT"] = pd.to_numeric(d.AMOUNT); d.to_parquet(D / "cash.parquet"); print(len(d))
    b = pd.read_csv(urllib.request.urlopen(urllib.request.Request("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2018-01-01", headers=U), timeout=60), na_values="."); b.columns = ["d", "r"]; b.to_csv(D / "bill.csv", index=False); print(len(b))


def panel():
    """one row per government and year: opening and closing cash, interest, bill rate over its fiscal year"""
    d = pd.read_parquet(D / "cash.parquet"); d = d[~d.fund.str.startswith("T") & ~d.fund.isin(["K", "W"])]; d["y"] = d.CALENDAR_YEAR.astype(int); i = ["MUNICIPAL_CODE", "y"]
    c = d[d.ACCOUNT_CODE_SECTION == "GL"].groupby(i).AMOUNT.sum().rename("close"); n = d[d.ACCOUNT_CODE_SECTION == "REVENUE"].groupby(i).AMOUNT.sum().rename("interest"); m = d.groupby(i)[["ENTITY_NAME", "COUNTY", "cls", "PERIOD_START", "PERIOD_END"]].first()
    p = m.join(c).join(n).reset_index(); p["interest"] = p.interest.fillna(0); o = c.reset_index(); o["y"] += 1; p = p.merge(o.rename(columns={"close": "open"}), on=i, how="left")
    b = pd.read_csv(D / "bill.csv", parse_dates=["d"]).set_index("d").r.dropna(); s, e = pd.to_datetime(p.PERIOD_START), pd.to_datetime(p.PERIOD_END); p["months"] = (e - s).dt.days / 30.44; k = {(a, z): b[a:z].mean() / 100 for a, z in set(zip(s, e))}; p["bill"] = [k[x] for x in zip(s, e)]
    p["low"] = p[["open", "close"]].min(axis=1); p["avg"] = p[["open", "close"]].mean(axis=1); p["yield"] = p.interest / p.avg; p["rel"] = p["yield"] / p.bill; return p[~(p.cls.eq("SchoolDistrict") & p.ENTITY_NAME.str.contains("Yonkers|Buffalo|Rochester City|Syracuse", case=False))]  # these four belong to their city, which can hold their cash


def count(show=True):
    p = panel(); J = {"date": "2026-12-28", "years": {}}
    for y in range(2020, 2026):
        q = p[(p.y == y) & p.open.notna() & p.months.between(11.5, 12.5) & (p.low >= 1e6)].copy(); hi = q.rel > 3; zero = q.interest <= 0; g = q[~hi & ~zero]; a = g[g.rel < .1]; half = (.5 * g.bill * g.low - g.interest * g.low / g.avg).clip(lower=0)
        J["years"][y] = dict(governments=len(q), cash_billion=round(q.avg.sum() / 1e9, 2), bill=round(q.bill.mean() * 100, 2), zero=int(zero.sum()), zero_cash_million=round(q[zero].avg.sum() / 1e6), over_three_times=int(hi.sum()), middle_yield_pct=round(g["yield"].median() * 100, 2), middle_rel=round(g.rel.median(), 3), quarter_below_rel=round(g.rel.quantile(.25), 3), asleep=len(a), asleep_cash_million=round(a.avg.sum() / 1e6), left_million=round(half.sum() / 1e6, 1), left_asleep_million=round(half[a.index].sum() / 1e6, 1),
            by_kind={KINDS[k]: dict(n=len(x), middle_rel=round(x.rel.median(), 3), asleep=int((x.rel < .1).sum()), left_million=round(half[x.index].sum() / 1e6, 1)) for k, x in g.groupby("cls")}, by_size={k: dict(n=len(x), middle_rel=round(x.rel.median(), 3), asleep_share=round((x.rel < .1).mean(), 3)) for k, x in g.groupby(pd.cut(g.avg, [1e6, 3e6, 1e7, 3e7, 1e8, 1e12], labels=["1-3M", "3-10M", "10-30M", "30-100M", "over 100M"]), observed=True)})
        J["years"][y].update(asleep_would_have_earned_million=round((a.bill * a.low).sum() / 1e6, 1), asleep_earned_million=round(a.interest.sum() / 1e6, 2), asleep_list=[[r.ENTITY_NAME, r.COUNTY, r.PERIOD_END, round(r.open), round(r.close), round(r.interest), round(r.bill * 100, 2), round(r.bill * r.low)] for r in a.sort_values("low", ascending=False).itertuples()] if y >= 2024 else None, asleep_counties=a.COUNTY.value_counts().head(5).to_dict())
    z = p[p.y.between(2022, 2025) & p.months.between(11.5, 12.5) & (p.low >= 1e6) & (p.interest > 0) & (p.rel < .1)].groupby("MUNICIPAL_CODE").y.agg(set); J["asleep_every_year_2022_to_2025"] = int((z.map(len) == 4).sum())
    g = {y: p[(p.y == y) & p.months.between(11.5, 12.5) & (p.low >= 1e6) & (p.interest > 0) & (p.rel < 3)].set_index("MUNICIPAL_CODE").rel for y in range(2022, 2026)}; J["still_asleep"] = {f"{y} to {y + 1}": dict(asleep=int(((k := g[y][g[y] < .1].index).size)), seen_next=int(k.isin(g[y + 1].index).sum()), still=int((g[y + 1].reindex(k) < .1).sum()), under_quarter=int((g[y + 1].reindex(k) < .25).sum())) for y in range(2022, 2025)}
    w = p[(p.months.between(11.5, 12.5)) & (p.low >= 1e6) & (p.interest > 0) & (p.rel < 3)].pivot(index="MUNICIPAL_CODE", columns="y", values="rel"); J["persistence"] = {f"{a} to {a + 1}": dict(n=int(w[[a, a + 1]].dropna().shape[0]), rank_corr=round(w[a].corr(w[a + 1], method="spearman"), 3)) for a in range(2020, 2025) if a in w and a + 1 in w}
    if show: print(json.dumps(J, indent=1))
    return p, J


def final():
    """the public numbers: without fire districts (their interest line often holds gains on service-award money outside our cash accounts) and without one city whose 2025 report looks unfinished; totals only, no names"""
    p = panel(); p = p[~p.cls.eq("FireDistrict") & ~(p.ENTITY_NAME.str.contains("City of Johnstown", case=False) & p.y.eq(2025))]; J = {"date": "2026-12-28", "source": "New York State Comptroller, account-level data of local governments", "years": {}}; S = {}
    for y in range(2022, 2026):
        q = p[(p.y == y) & p.open.notna() & p.months.between(11.5, 12.5) & (p.low >= 1e6)].copy(); g = q[(q.interest > 0) & (q.rel <= 3)]; a = g[g.rel < .1]; S[y] = (set(a.MUNICIPAL_CODE), g.set_index("MUNICIPAL_CODE").rel); half = (.5 * g.bill * g.low - g.interest * g.low / g.avg).clip(lower=0)
        J["years"][y] = dict(governments=len(q), counted=len(g), reported_no_interest=int((q.interest <= 0).sum()), over_three_times=int((q.rel > 3).sum()), bill_pct=round(g.bill.mean() * 100, 2), middle_rel=round(g.rel.median(), 3), middle_yield_pct=round(g["yield"].median() * 100, 2), under_half=int((g.rel < .5).sum()), asleep=len(a), asleep_low_cash_million=round(a.low.sum() / 1e6, 1), asleep_earned_million=round(a.interest.sum() / 1e6, 2), asleep_yield_pct=round(a.interest.sum() / a.avg.sum() * 100, 2), asleep_at_bill_million=round((a.bill * a.low).sum() / 1e6, 2), asleep_at_half_bill_million=round(half[a.index].sum() / 1e6, 2), all_at_half_bill_million=round(half.sum() / 1e6, 1), asleep_by_kind={KINDS[k]: [int((x.rel < .1).sum()), len(x)] for k, x in g.groupby("cls")}, top_counties=a.COUNTY.value_counts().head(3).to_dict())
    J["asleep_all_four_years"] = len(set.intersection(*[S[y][0] for y in S])); r = S[2025][1].reindex(list(S[2024][0])).dropna(); J["asleep_2024_seen_2025"] = [len(S[2024][0]), len(r), int((r < .1).sum()), round(float(r[r >= .1].median()), 2)]
    (R / "summary.json").write_text(json.dumps(J, indent=1, default=int), encoding="utf8"); print(json.dumps(J, indent=1, default=int)); return p, J


def picture(img):
    """one town that moved its cash (its own announcement is linked in the finding)"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "Segoe UI"; p = panel(); q = p[p.ENTITY_NAME.eq("Town of Coeymans") & p.y.between(2022, 2025)].sort_values("y"); fig, ax = plt.subplots(figsize=(11, 6.4), dpi=150); ax.bar(q.y.astype(str), q.interest, color=["#c9d6e2", "#c9d6e2", "#7fa3bf", "#2f6690"], width=.62)
    for i, r in enumerate(q.itertuples()): ax.text(i, r.interest + 4500, f"\\${r.interest:,.0f}", ha="center", fontsize=16, weight="bold", color="#222")
    ax.set_ylim(0, q.interest.max() * 1.12); ax.set_xticks(range(len(q)), [f"{r.y}\n\\${r.avg / 1e6:.1f} million in cash" for r in q.itertuples()]); ax.yaxis.set_visible(False); ax.tick_params(axis="x", length=0, labelsize=13); [ax.spines[z].set_visible(False) for z in ("top", "right", "left")]
    fig.text(.03, .945, "Same town, about the same cash. Look at the interest.", fontsize=19, weight="bold"); fig.text(.03, .895, "Interest the Town of Coeymans, New York, reported for each year", fontsize=13, color="#555")
    fig.text(.03, .02, "Source: New York State Comptroller. Cash is the average of the first and last day of the year.", fontsize=10.5, color="#777"); fig.subplots_adjust(left=.03, right=.97, top=.86, bottom=.17); fig.savefig(img)


if __name__ == "__main__":
    if sys.argv[1:2] == ["get"]: get()
    if sys.argv[1:2] == ["count"]: (R / "audit.json").write_text(json.dumps(count()[1], indent=1), encoding="utf8")
    if sys.argv[1:2] == ["final"]: final()
    if sys.argv[1:2] == ["picture"]: picture(sys.argv[2])
