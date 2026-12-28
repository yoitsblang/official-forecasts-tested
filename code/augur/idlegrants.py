"""F425: federal grants to public bodies: promised against paid out, by end date (USAspending).
python -m augur.idlegrants get CT 0            all grants of a state, new since October 2020
python -m augur.idlegrants get ALL 250000      every state, grants of $250,000 and more
python -m augur.idlegrants program 81.128       every award of one federal program (also 21.029)
python -m augur.idlegrants public               the earmark part and its picture
python -m augur.idlegrants report               counts everything into research/idlegrants/audit.json
Amounts as USAspending gives them; a missing outlay stays missing."""
import json, sys, time, urllib.request
from pathlib import Path
from .paths import DATA
import pandas as pd

D = DATA / "idlegrants"; API = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
F = ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Total Outlays", "Awarding Agency", "Awarding Sub Agency", "CFDA Number", "Description", "Last Modified Date", "Base Obligation Date"]
ST = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()


def ask(body, tries=5):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(API, json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "ResearchClient/1.0"}), timeout=90))
        except Exception as e: err = e; time.sleep(5 * (k + 1))
    raise err


def get(st, low):
    f = D / f"aw_{st}_{low}.parquet"
    if f.exists(): return pd.read_parquet(f)
    flt = {"award_type_codes": ["02", "03", "04", "05"], "recipient_locations": [{"country": "USA", "state": st}], "recipient_type_names": ["government"], "time_period": [{"start_date": "2020-10-01", "end_date": "2026-12-28", "date_type": "new_awards_only"}]}
    if low: flt["award_amounts"] = [{"lower_bound": low}]
    R, p, u, v = [], 1, None, None
    while True:
        b = {"filters": flt, "fields": F, "limit": 100, "page": p, "sort": "Award Amount", "order": "desc", "subawards": False}
        if p > 1 and u: b.update(last_record_unique_id=u, last_record_sort_value=v)
        j = ask(b); R += j["results"]; m = j["page_metadata"]; u, v = m.get("last_record_unique_id"), m.get("last_record_sort_value")
        if not m["hasNext"]: break
        p += 1; time.sleep(.3)
    d = pd.DataFrame(R); d["st"] = st; d.to_parquet(f); print(st, len(d), d.generated_internal_id.nunique(), time.strftime("%H:%M:%S"), flush=True); return d


def program(n):
    f = D / f"cfda_{n}.parquet"
    if f.exists(): return pd.read_parquet(f)
    R, p, u, v = [], 1, None, None
    while True:
        b = {"filters": {"award_type_codes": ["02", "03", "04", "05"], "program_numbers": [n], "time_period": [{"start_date": "2020-10-01", "end_date": "2026-12-28"}]}, "fields": F + ["Place of Performance State Code"], "limit": 100, "page": p, "sort": "Award Amount", "order": "desc", "subawards": False}
        if u: b.update(last_record_unique_id=u, last_record_sort_value=v)
        j = ask(b); R += j["results"]; m = j["page_metadata"]; u, v = m.get("last_record_unique_id"), m.get("last_record_sort_value")
        if not m["hasNext"]: break
        p += 1; time.sleep(.3)
    d = pd.DataFrame(R); d.to_parquet(f); return d


def earmarks(y):
    """FHWA lists of old earmarks with money never committed: state, demo ID, text, given, left."""
    O = []
    if y == 2015:
        for k, d in pd.read_excel(D / "ear15.xlsx", sheet_name=None, header=None).items():
            x = d.iloc[6:, [0, 1, 2, 3, 5] if "Demo" in k else [0, 2, 1, 7, 8]].copy(); x.columns = ["st", "demo", "desc", "amt", "left"]; O.append(x)
    else:
        ren = {"State or Territory": "st", "Demo ID": "demo", "Demo Description": "desc", "Earmark Description": "desc", "Allocated Amount*": "amt", "Original Available Amount (after reductions)": "amt", "Unobligated Balance": "left", "Unallocated balance": "left"}
        for k, d in pd.read_excel(D / {2021: "ear21.xlsx", 2024: "ear25.xlsx"}[y], sheet_name=None, header=None).items():
            h = next(i for i in range(12) if "State or Territory" in d.iloc[i].astype(str).tolist()); c = [str(x).strip() for x in d.iloc[h]]; d = d.iloc[h + 1:].copy(); d.columns = c; O.append(d.rename(columns=ren)[["st", "demo", "desc", "amt", "left"]])
    a = pd.concat(O, ignore_index=True); a["st"] = a.st.astype(str).str.title(); a = a[~a.st.str.contains("Total") & (a.st != "Nan")]
    for c in ("amt", "left"): a[c] = pd.to_numeric(a[c], errors="coerce")
    a = a[a.left.notna()].copy(); a["share"] = a.left / a.amt; return a


def report():
    T, J = pd.Timestamp("2026-12-28"), {"earmarks": {}}
    for y in (2015, 2021, 2024):
        a = earmarks(y); c = a[a.st == "Connecticut"]; s = a.groupby("st").left.sum().sort_values(ascending=False); z = a[a.share > .9]; zc = z[z.st == "Connecticut"]
        J["earmarks"][y] = {"us_lines": len(a), "us_left": round(a.left.sum()), "ct_lines": len(c), "ct_left": round(c.left.sum(), 2), "ct_rank": list(s.index).index("Connecticut") + 1, "of": len(s), "ct_nearly_untouched": zc[["demo", "desc", "amt", "left"]].astype(str).values.tolist() if y == 2024 else len(zc), "ct_nearly_untouched_left": round(zc.left.sum(), 2)}
        if y == 2024: k = c[(c.share - .1014).abs() < .0002]; J["earmarks"][y].update(ct_leftover_lines=len(k), ct_leftover=round(k.left.sum(), 2))
    d = pd.read_parquet(D / "aw_CT_0.parquet").drop_duplicates("generated_internal_id"); d["end"] = pd.to_datetime(d["End Date"], errors="coerce"); d["start"] = pd.to_datetime(d["Start Date"], errors="coerce"); d["un"] = 1 - d["Total Outlays"] / d["Award Amount"]; mo = (T - d.end).dt.days / 30.44
    e = d[mo.between(12, 36) & (d["Award Amount"] >= 10000) & d["Total Outlays"].notna()]; fe = e["Awarding Sub Agency"].str.contains("Emergency Management")
    J["test_ended_12_36_months"] = {"grants": len(e), "quarter_or_more_unpaid": int((e.un >= .25).sum()), "without_fema": len(e[~fe]), "quarter_or_more_unpaid_without_fema": int((e[~fe].un >= .25).sum()), "fema": int(fe.sum()), "fema_quarter_unpaid": int((e[fe].un >= .25).sum()), "no_outlay_figure_all": int(d["Total Outlays"].isna().sum()), "all": len(d), "no_end_date": int(d.end.isna().sum())}
    big = d[(d["Award Amount"] >= 250000) & (d.un >= .5)]; el = (T - d.start) / (d.end - d.start)
    n = big[(big.end >= T) & (big.end <= "2027-12-28")]; J["ends_within_a_year"] = {"grants": len(n), "promised": round(n["Award Amount"].sum()), "unpaid": round((n["Award Amount"] - n["Total Outlays"]).sum())}
    n = n[(el.loc[n.index] >= .7) & (n.un >= .75)].sort_values("Award Amount", ascending=False); J["ends_within_a_year"]["70pct_of_time_gone_75pct_unpaid"] = [[r["Award ID"], r["Recipient Name"], str(r.start)[:10], str(r.end)[:10], r["Award Amount"], r["Total Outlays"], r["CFDA Number"], r["Description"][:90]] for _, r in n.iterrows()]
    for p in ("81.128", "21.029"):
        g = program(p).copy(); g["end"] = pd.to_datetime(g["End Date"]); g["sh"] = g["Total Outlays"] / g["Award Amount"]; c = g[g["Place of Performance State Code"] == "CT"]; o = g[g.end < "2025-12-28"]; w = g[g.end.between("2026-12-28", "2026-12-31")]
        J[p] = {"awards": len(g), "promised": round(g["Award Amount"].sum()), "paid": round(g["Total Outlays"].sum()), "nothing_paid": int((g["Total Outlays"] == 0).sum()), "ended_over_a_year_ago": len(o), "of_these_quarter_unpaid": int((o.sh <= .75).sum()), "end_dec_28_31": len(w), "of_these_nothing_paid": int((w["Total Outlays"] == 0).sum()), "their_amount": round(w.loc[w["Total Outlays"] == 0, "Award Amount"].sum()), "ct": c[["Award ID", "Recipient Name", "End Date", "Award Amount", "Total Outlays"]].values.tolist()}
    P = Path(__file__).parents[1] / "research/idlegrants/audit.json"; P.write_text(json.dumps(J, indent=1, default=str), encoding="utf8"); print(P.read_text(encoding="utf8"))


def public():
    """the earmark part alone, with Connecticut's lines on all three dates, and the picture"""
    P = Path(__file__).parents[1] / "research/idlegrants"; J = json.loads((P / "audit.json").read_text(encoding="utf8"))["earmarks"]; E = {y: earmarks(y) for y in (2015, 2021, 2024)}; c = E[2024]; c = c[c.st == "Connecticut"].sort_values("left", ascending=False)
    z = E[2024]; z = z[z.share > .9].sort_values("left", ascending=False)
    J = {"as_of": {"2015": "December 18, 2015", "2021": "October 1, 2021", "2024": "October 1, 2024"}, "totals": J, "over_90_percent_unused": {"lines": len(z), "left": round(z.left.sum(), 2), "top5": z.head(5)[["st", "demo", "desc", "left"]].values.tolist()}, "connecticut": [dict(id=str(r.demo), text=r.desc, given=round(float(r.amt), 2), left_2024=round(float(r.left), 2), **{f"left_{y}": (round(float(q), 2) if (q := E[y][(E[y].demo == r.demo) & (E[y].st == "Connecticut")].left.max()) == q else None) for y in (2015, 2021)}) for r in c.itertuples()]}
    (P / "earmarks.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, default=str), encoding="utf8")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    N = {"CT125": "Middletown: parking garage", "CT073": "Enfield: rail crossing to paths", "CT018": "Groton, Stonington: street", "CT004": "Hartford: way to the river", "CT119": "Stamford: walking bridge and trail", "CT070": "New Britain: Broad Street", "CT072": "Bridgeport: road to Lake Success", "CT103": "Madison: shoreline trail"}
    x = [r for r in J["connecticut"] if r["id"] in N][:8][::-1]; plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, a = plt.subplots(figsize=(12, 6))
    for i, r in enumerate(x): h = r["id"] in ("CT125", "CT119"); a.barh(i, r["given"] / 1e6, color="#E9EDF1", height=.62); a.barh(i, r["left_2024"] / 1e6, color="#D9541E" if h else "#3E6A93", height=.62); a.text(r["given"] / 1e6 + .1, i, f"\\${r['left_2024'] / 1e6:.1f} of \\${r['given'] / 1e6:.1f} million", va="center", color="#333", fontweight="bold" if h else "normal")
    a.set_yticks(range(8), [N[r["id"]] for r in x]); a.set_xticks([]); a.set_xlim(0, 10); a.tick_params(length=0); a.set_title("Old federal earmarks in Connecticut: unused on October 1, 2024, out of the amount given", loc="left", fontweight="bold", fontsize=14, x=-.34)
    for s in a.spines.values(): s.set_visible(False)
    fig.text(.012, .015, "Source: Federal Highway Administration. About a tenth of each amount can't be used without other spending permission.", color="#777", fontsize=9.5); fig.subplots_adjust(left=.26, right=.985, top=.9, bottom=.08); fig.savefig("public_repo/findings/img/old-earmarks.png", dpi=140); return J


if __name__ == "__main__" and sys.argv[1:2] == ["get"]:
    for s in (ST if sys.argv[2] == "ALL" else sys.argv[2].split(",")): get(s, int(sys.argv[3]))
if __name__ == "__main__" and sys.argv[1:2] == ["program"]: print(len(program(sys.argv[2])))
if __name__ == "__main__" and sys.argv[1:2] == ["report"]: report()
if __name__ == "__main__" and sys.argv[1:2] == ["public"]: J = public(); print(json.dumps({k: J[k] for k in ("over_90_percent_unused",)}, indent=1, default=str), len(J["connecticut"]))
