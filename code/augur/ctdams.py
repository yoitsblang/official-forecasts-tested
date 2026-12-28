"""F415: Connecticut's high hazard dams, when each was last looked at, and which notice lists they are on. Plan: research/ctdams/PLAN.md. python -m augur.ctdams get | count | chart"""
import json, sys
import pandas as pd, requests

R = "AUGUR_DATA/dams/"; H = {"User-Agent": "ResearchClient/1.0"}
NID = "https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/NID_v1/FeatureServer/0/query"
LIST = {2025: ("2025-noris-list-for-website.xlsx", "CT Dam#"), 2026: ("2026-noris-list-for-website.xlsx", "CT Dam#")}
D = ["LAST_INSPECTION_DATE", "CONDITION_ASSESS_DATE", "EAP_LAST_REV_DATE"]


def get():
    O = []
    while True:
        z = requests.get(NID, params=dict(where="STATE='Connecticut'", outFields="*", f="json", resultOffset=len(O), resultRecordCount=1000, returnGeometry="false", orderByFields="OBJECTID"), headers=H, timeout=90).json().get("features", []); O += [x["attributes"] for x in z]
        if len(z) < 1000: break
    pd.DataFrame(O).to_pickle(R + "esri.pkl")
    for f, _ in LIST.values(): open(R + f, "wb").write(requests.get("https://portal.ct.gov/-/media/deep/water/dams/" + f, headers=H, timeout=60).content)


def table():
    a = pd.read_pickle(R + "esri.pkl"); a = a[(a.PRIMARY_SOURCE_AGENCY == "CT") & (a.HAZARD_POTENTIAL == "High")].copy()
    for c in D: a[c] = pd.to_datetime(a[c], unit="ms", errors="coerce")
    a["no"] = pd.to_numeric(a.STATE_FED_AGENCY); a["seen"] = a[D[:2]].max(axis=1); a["year"] = a.seen.dt.year
    for y, (f, c) in LIST.items(): a[f"n{y}"] = a.no.isin(pd.to_numeric(pd.read_excel(R + f)[c], errors="coerce").dropna())
    a["overdue"] = a.year <= 2022; return a


def count():
    a = table(); o = a[a.overdue]; e = a.EAP_LAST_REV_DATE
    r = dict(high=len(a), no_date=int(a.year.isna().sum()), overdue=len(o), before_2020=int((o.year < 2020).sum()), owner=o.PRIMARY_OWNER_TYPE.value_counts().to_dict(), condition=o.CONDITION_ASSESSMENT.fillna("not given").value_counts().to_dict(), on_2026_list=int(o.n2026.sum()), on_2025_list=int(o.n2025.sum()), on_neither=int((~o.n2026 & ~o.n2025).sum()),
             plan_date=dict(none=int(e.isna().sum()), before_2020=int((e < "2020").sum()), before_2024=int((e < "2024").sum())), by_year={int(k): int(v) for k, v in a.year.value_counts().sort_index().items()})
    u = pd.read_parquet(R + "us_high.parquet"); u["y"] = u[["LAST_INSPECTION_DATE", "CONDITION_ASSESS_DATE"]].max(axis=1).dt.year
    r["neighbors"] = {s: dict(high=int(len(x)), overdue=int((x.y <= 2022).sum())) for s, x in u.groupby("PRIMARY_SOURCE_AGENCY") if s in ("CT", "MA", "NY", "NJ")}
    json.dump(r, open("research/ctdams/audit.json", "w"), indent=1); print(json.dumps(r, indent=1)); print(o[o.PRIMARY_OWNER_TYPE.isin(["State", "Local Government"])].sort_values("seen")[["no", "NAME", "PRIMARY_OWNER_TYPE", "seen", "CONDITION_ASSESSMENT", "n2025"]].to_string())


def chart(out="public_repo/findings/img/overdue-dams.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    a = table(); y = a.year.dropna().clip(lower=2014).astype(int).value_counts().sort_index(); X = list(range(2014, 2027)); v = [int(y.get(k, 0)) for k in X]
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, ax = plt.subplots(figsize=(11, 5)); ax.bar(X, v, color=["#D9541E" if k <= 2022 else "#9DB4CC" for k in X], width=.78)
    for k, n in zip(X, v):
        if n: ax.text(k, n + 1.2, n, ha="center", fontweight="bold", color="#D9541E" if k <= 2022 else "#4A6076")
    n = int(a.overdue.sum()); ax.set_xticks(X, ["2014 or\nearlier"] + [str(k) for k in X[1:]]); ax.set_yticks([]); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(2017.6, max(v) * .5, f"{n} dams:\nno inspection on record\nafter 2022", color="#D9541E", fontsize=17, fontweight="bold", ha="center"); ax.set_title("Connecticut's high hazard dams, by the last inspection on record", loc="left", fontweight="bold", fontsize=15, pad=14)
    fig.text(.012, .015, f"State rule: every two years. {int(a.year.isna().sum())} of the {len(a)} dams have no date and aren't shown. The newest date in the file is January 13, 2026, so 2025 may not be complete.\nSource: National Inventory of Dams, copy of November 29, 2026, rows sent in by the state.", color="#777", fontsize=9.5)
    fig.tight_layout(rect=(0, .09, 1, 1)); fig.savefig(out, dpi=140)


if __name__ == "__main__": dict(get=get, count=count, chart=chart)[sys.argv[1]]()
