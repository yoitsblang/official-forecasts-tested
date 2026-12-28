"""F409: the public list, the totals and the picture. python -m augur.flowmaxout"""
import contextlib, io, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from .dmrcopy import D
from .flowmax import plants
O = "research/flowmax/"
NOT_SURE = {"NE0137481", "NE0114901", "NE0112950", "NE0137529"}   # home owners' groups and small districts: counted, not named
OWN = {"2023-05": (.403, .707), "2023-06": (.269, .585), "2023-07": (.582, 1.272), "2023-08": (.482, 1.346), "2023-09": (.606, 1.385), "2023-10": (.375, .575), "2023-11": (.417, .926), "2023-12": (.523, 1.290), "2024-01": (.685, 1.334), "2024-02": (.661, 1.256), "2024-03": (.607, 1.109), "2024-04": (.551, 1.285)}   # Marmet, engineer's report of July 10, 2024, table 2 (from the plant's own forms)


def marmet():
    R = pd.concat([c[(c.EXTERNAL_PERMIT_NMBR == "WV0021750") & (c.PARAMETER_CODE == "50050") & (c.PERM_FEATURE_NMBR == "001")] for y in (2023, 2024) for c in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, chunksize=500000)]); R["m"] = pd.to_datetime(R.MONITORING_PERIOD_END_DATE).dt.strftime("%Y-%m"); R["v"] = R.DMR_VALUE_NMBR.astype(float)
    t = R.pivot_table(index="m", columns="STATISTICAL_BASE_CODE", values="v", aggfunc=["min", "max"]); assert (t["min"] == t["max"]).all().all(); t = t["max"].loc[list(OWN)]; assert (t.MK == t.DD).all(); t["own_average"] = [OWN[i][0] for i in t.index]; t["own_highest_day"] = [OWN[i][1] for i in t.index]; return t.rename(columns={"MK": "federal_average", "DD": "federal_highest_day"})


def three(s, k=.45):      # first month in which three in a row were at or above the mark
    r = 0
    for i, v in s.items():
        r = r + 1 if v >= k else 0
        if r == 3: return i


if __name__ == "__main__":
    a, b = plants(2025), plants(2026); j = a.join(b, lsuffix="_2025", rsuffix="_2026", how="outer"); s = j[(j.strong_2025 == True) | (j.strong_2026 == True)]; n = s[~s.index.isin(NOT_SURE)].copy(); n["name"] = n.name_2025.fillna(n.name_2026).str.split().str.join(" "); n["state"] = n.index.str[:2]; n["fiscal_2025"] = n.strong_2025.eq(True).map({True: "yes", False: "no"}); n["fiscal_2026"] = n.strong_2026.eq(True).map({True: "yes", False: "no"})
    n.rename_axis("permit").reset_index().rename(columns=dict(months_2025="months_seen_2025", months_2026="months_seen_2026", med_2025="middle_flow_2025", med_2026="middle_flow_2026"))[["state", "permit", "name", "fiscal_2025", "fiscal_2026", "months_seen_2025", "months_seen_2026", "middle_flow_2025", "middle_flow_2026"]].sort_values(["state", "permit"]).round(4).to_csv(O + "equal_public.csv", float_format="%.10g", index=False, lineterminator="\n")
    t = marmet(); t.round(3).to_csv(O + "marmet.csv", lineterminator="\n"); A = dict(source="EPA ECHO, npdes_dmrs_fy2025 and fy2026, flow (50050), public sewage plants, flow listed as measured without a stop or daily, 6 or more months", rule="monthly average exactly equal to the highest day in 90% or more of the months, and at least half as many different values as months")
    for y, p in ((2025, a), (2026, b)): i = p[p.st == "IL"]; q = p[p.strong]; A[str(y)] = dict(plants=len(p), equal=len(q), never_equal=int(p.never.sum()), by_state={k: int(v) for k, v in q.st.value_counts().items()}, illinois_plants=len(i), illinois_under_100000_gallons=[int(i[i.med < .1].strong.sum()), int((i.med < .1).sum())], illinois_1_million_or_more=[int(i[i.med >= 1].strong.sum()), int((i.med >= 1).sum())], lagoon_permit_ILG580=[int(q.index.str.startswith("ILG580").sum()), int(p.index.str.startswith("ILG580").sum())])
    A["again"] = [int((j.strong_2025.eq(True) & j.strong_2026.eq(True)).sum()), int((j.strong_2025.eq(True) & j.months_2026.notna()).sum())]; A["either_year"] = len(s); A["named"] = len(n); A["marmet"] = dict(own_average_three_months_at_450000_from=three(t.own_average), federal_average_three_months_at_450000_from=three(t.federal_average), months_own_highest_day_above_federal=int((t.own_highest_day > t.federal_highest_day).sum()), own_highest=float(t.own_highest_day.max()), federal_highest=float(t.federal_highest_day.max()))
    json.dump(A, open(O + "audit.json", "w", newline="\n"), indent=1); print(json.dumps(A, indent=1)); print(t.to_string())
    f, x = plt.subplots(figsize=(10, 5.8), dpi=160); k = range(len(t)); x.plot(k, t.own_highest_day, color="#1f4e8c", lw=2.6, marker="o"); x.plot(k, t.own_average, color="#6f9fd0", lw=2.6, marker="o"); x.plot(k, t.federal_highest_day, color="#c8102e", lw=2.6, marker="s")
    x.text(len(t) - .8, t.own_highest_day.iloc[-1], "Highest day,\nplant's own forms", color="#1f4e8c", va="center", fontsize=11, weight="bold"); x.text(len(t) - .8, t.own_average.iloc[-1] + .055, "Average,\nplant's own forms", color="#4a7fb5", va="center", fontsize=11, weight="bold"); x.text(len(t) - .8, t.federal_highest_day.iloc[-1] - .12, "Federal file: one\nnumber, used for\nboth", color="#c8102e", va="center", fontsize=11, weight="bold")
    x.set_xticks(list(k)); x.set_xticklabels([pd.Timestamp(i + "-01").strftime("%b" + ("\n%Y" if i in ("2023-05", "2024-01") else "")) for i in t.index], fontsize=11); x.set_ylim(0, 1.5); x.set_xlim(-.3, len(t) + 1.9); x.tick_params(length=0); x.grid(axis="y", color="#e5e5e5"); x.set_axisbelow(True); [x.spines[i].set_visible(False) for i in ("top", "right", "left")]
    f.suptitle("One plant, two sets of numbers", x=.05, ha="left", fontsize=17, weight="bold"); f.text(.05, .885, "Water through the sewage plant of Marmet, West Virginia, million gallons a day", fontsize=11.5, color="#333"); f.text(.05, .02, "Plant's own forms: table 2 of the engineer's report of July 10, 2024, on EPA's website. Federal file: EPA discharge monitoring data, permit WV0021750.", fontsize=8.5, color="#555"); f.subplots_adjust(left=.07, right=.98, top=.85, bottom=.15); f.savefig("public_repo/findings/img/flow-average-is-highest.png")
