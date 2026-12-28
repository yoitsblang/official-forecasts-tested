"""F416: lead pipe inventories (due October 16, 2024) in EPA's drinking water file: open violations against the hand-in dates in the same file. Plan: research/ctinventory/PLAN.md. python -m augur.ctinventory count | chart
W/ct holds three cuts of EPA's SDWA_latest_downloads.zip: 2e.csv (violations with code 2E) 5200.csv (violations of the revised lead rule) and lsli.csv (events with milestone LSLI), plus SDWA_PUB_WATER_SYSTEMS.csv."""
import json, sys
import pandas as pd

W = "AUGUR_DATA/water/x/"; DUE = "2024-10-16"; T = lambda x: pd.to_datetime(x, errors="coerce")


def table():
    s = pd.read_csv(W + "SDWA_PUB_WATER_SYSTEMS.csv", dtype=str, usecols=["PWSID", "PRIMACY_AGENCY_CODE", "PWS_ACTIVITY_CODE", "PWS_TYPE_CODE", "IS_SCHOOL_OR_DAYCARE_IND", "POPULATION_SERVED_COUNT"]); s = s[(s.PWS_ACTIVITY_CODE == "A") & s.PWS_TYPE_CODE.isin(["CWS", "NTNCWS"])].set_index("PWSID")
    v = pd.read_csv(W + "ct/2e.csv", dtype=str); v = v[(v.VIOLATION_CODE == "2E") & (v.CONTAMINANT_CODE == "5200") & v.PWSID.isin(s.index)].drop_duplicates(["PWSID", "VIOLATION_ID"]); v["open"] = v.VIOLATION_STATUS.isin(["Unaddressed", "Addressed"]); v["closed_on"] = T(v.CALCULATED_RTC_DATE)
    e = pd.read_csv(W + "ct/lsli.csv", dtype=str); e = e[(e.EVENT_MILESTONE_CODE == "LSLI") & (e.EVENT_REASON_CODE == "INIT")]; e["handed_in"] = T(e.EVENT_END_DATE); h = e.groupby("PWSID").handed_in.min()
    v["handed_in"] = v.PWSID.map(h); s["handed_in"] = h.reindex(s.index); s["open"] = s.index.isin(v[v.open].PWSID); s["ever"] = s.index.isin(v.PWSID); s["pop"] = pd.to_numeric(s.POPULATION_SERVED_COUNT); return s, v


def count():
    s, v = table(); g = s.groupby("PRIMACY_AGENCY_CODE"); t = pd.DataFrame(dict(systems=g.size(), open=g.open.sum())); t["percent"] = (t.open / t.systems * 100).round(1); o = s[s.open]; t["open_with_date"] = o[o.handed_in.notna()].groupby("PRIMACY_AGENCY_CODE").size(); t = t.fillna(0).sort_values("percent", ascending=False)
    c = o[o.PRIMACY_AGENCY_CODE == "CT"]; z = v[~v.open & v.handed_in.notna()]; z = z.merge(s[["PRIMACY_AGENCY_CODE"]], left_on="PWSID", right_index=True); m = z.assign(same=z.closed_on == z.handed_in).groupby("PRIMACY_AGENCY_CODE").same.agg(["size", "mean"]); d = c.handed_in.dropna()
    r = dict(systems=int(t.loc["CT", "systems"]), open=len(c), percent=float(t.loc["CT", "percent"]), with_date=len(d), on_time=int((d <= DUE).sum()), late=int((d > DUE).sum()), median=str(d.median().date()), by_mid_2025=int((d <= "2025-06-30").sum()), people=int(c["pop"].sum()), schools=int((c.IS_SCHOOL_OR_DAYCARE_IND == "Y").sum()), closed=int((s.ever & ~s.open & (s.PRIMACY_AGENCY_CODE == "CT")).sum()),
             by_month={str(k): int(n) for k, n in d.dt.to_period("M").value_counts().sort_index().items()}, top={k: dict(systems=int(x.systems), open=int(x.open), percent=float(x.percent), open_with_date=int(x.open_with_date)) for k, x in t.head(8).iterrows()},
             closing_date_equals_hand_in_date={k: dict(closed=int(x["size"]), share=round(float(x["mean"]), 2)) for k, x in m[m["size"] >= 100].iterrows()})
    q = pd.read_csv(W + "ct/5200.csv", dtype=str, usecols=["PWSID", "VIOLATION_CODE", "CONTAMINANT_CODE", "VIOLATION_STATUS"]); q = q[(q.VIOLATION_CODE == "4G") & (q.CONTAMINANT_CODE == "5200") & q.VIOLATION_STATUS.isin(["Unaddressed", "Addressed"])]; q = s[s.index.isin(q.PWSID) & (s.PRIMACY_AGENCY_CODE == "CT")]; r["reporting_violation"] = dict(open=len(q), with_date=int(q.handed_in.notna().sum()))
    b = o[~o.PRIMACY_AGENCY_CODE.isin(["CT", "CA"])]; r["rest_of_country"] = dict(open=len(b), with_date=int(b.handed_in.notna().sum()))
    json.dump(r, open("research/ctinventory/audit.json", "w"), indent=1); print(json.dumps(r, indent=1))


def chart(out="public_repo/findings/img/lead-inventories.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    s, v = table(); c = s[s.open & (s.PRIMACY_AGENCY_CODE == "CT")]; d = c.handed_in.dropna(); X = pd.period_range("2024-10", "2026-09", freq="M"); y = [int((d.dt.to_period("M") <= k).sum()) for k in X]
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, ax = plt.subplots(figsize=(11, 5)); ax.axhline(len(c), color="#D9541E", lw=3); ax.fill_between(range(len(X)), y, color="#9DB4CC", step="mid"); ax.step(range(len(X)), y, where="mid", color="#3E6A93", lw=2.5)
    ax.text(23.4, len(c) + 7, f"{len(c)} systems still listed as \"inventory missing\"", color="#D9541E", fontweight="bold", fontsize=14, ha="right"); ax.text(12, len(c) * .45, "Of these, the ones whose inventory\nhas a hand-in date in the same file", color="#1F3F5C", fontweight="bold", fontsize=14, ha="center")
    k = [i for i in range(len(X)) if X[i].month in (1, 4, 7, 10)]; ax.set_xticks(k, [X[i].strftime("%b\n%Y") if X[i].month == 1 or i == 0 else X[i].strftime("%b") for i in k]); ax.set_xlim(0, len(X) - 1); ax.set_ylim(0, len(c) * 1.14); ax.tick_params(length=0)
    for q in ("top", "right"): ax.spines[q].set_visible(False)
    ax.set_title("Connecticut's lead pipe inventories: handed in, but the case is still open", loc="left", fontweight="bold", fontsize=15, pad=12); fig.text(.012, .015, "Water systems with an open violation for the inventory due October 16, 2024. Source: EPA drinking water file, state reports up to September 29, 2026.", color="#777", fontsize=9.5)
    fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(out, dpi=140)


if __name__ == "__main__": dict(count=count, chart=chart)[sys.argv[1]]()
