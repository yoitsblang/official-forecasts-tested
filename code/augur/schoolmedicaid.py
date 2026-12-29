"""F459: which Connecticut school boards show no Medicaid money for care given at school?

Plan and results: research/schoolmedicaid/PLAN.md.
Data: the federal file of Medicaid payments per provider (2018 to 2024, rows under 12 claims left out)
and the state's student groups by district, 2022-23 (data.ct.gov he4h-bgqh).
Amounts in the federal file are WHOLE claims. A board keeps about a quarter.

    python -m augur.schoolmedicaid
"""
import re

import pandas as pd

M = "AUGUR_DATA/medicaid/"
D = "AUGUR_DATA/schoolmedicaid/"
YEARS = [str(y) for y in range(2018, 2025)]
LAST3 = ["2022", "2023", "2024"]
SCHOOLISH = (r"BOARD OF ED|BD OF ED|PUBLIC SCHOOL|SCHOOL DIST|REGIONAL SCHOOL|BOE\b|REGIONAL DISTRICT|SCHOOLS\b|EDUCATIONAL SERV")
# not one of the boards named in the law
OTHER = r"Charter|Council|Unified|Technical|Academy|Regional Educational|Goodwin|Cooperative"
WEST_HARTFORD = "1194805309"   # bills as "Town of West Hartford", so the name search misses it
SHARE = 0.25


def key(name):
    """One short name for a board, whatever way it is written. Region 9 becomes R9."""
    x = name.upper()
    m = re.search(r"(?:REGION(?:AL)?(?: SCHOOL)?(?: HS)?(?: DIST(?:RICT)?)?|DIST(?:RICT)?)\s*(?:NO\.?|#)?\s*0?(\d+)", x)
    if m:
        return "R" + str(int(m[1]))
    if "NORWICH BOARD" in x:
        return "NORWICH"
    if x == "JOEL BARLOW HIGH SCHOOL":
        return "R9"
    if "HARTFORD HARTFORD" in x:
        return "HARTFORD"
    x = re.sub(r"TOWN OF |CITY OF |BOARD OF EDUCATION|BOARD OF ED|BD OF ED|PUBLIC SCHOOLS?|SCHOOL DISTRICTS?|SCHOOL SYSTEM|"
               r"PUBLIC|COMMUNITY SCHOOLS|CENTRAL SCHOOL|DEPARTMENT OF EDUCATION|SCHOOLS?|DISTRICT|,.*", "", x)
    x = re.sub(r"\s+", " ", x).strip(" -")
    return {"BELIN": "BERLIN"}.get(x, x)


def paid():
    """Whole claims per board and year, and how many school numbers were paid each year."""
    r = pd.read_parquet(M + "register.parquet")
    r = r[r.state == "CT"].drop_duplicates("npi")
    r["npi"] = r.npi.astype(str)
    name = r.org.fillna("").str.upper()
    r = r[r.tax.eq("251300000X") | name.str.contains(SCHOOLISH)]
    d = pd.read_parquet(M + "ct_spend.parquet")
    d.columns = ["bill", "serv", "code", "month", "pat", "lines", "paid"]
    d["bill"] = d.bill.astype(str)
    d["year"] = d.month.str[:4]
    x = d[d.bill.isin(r.npi)]
    p = x.pivot_table(index="bill", columns="year", values="paid", aggfunc="sum", fill_value=0)[YEARS]
    count = (p > 0).sum()
    r = r.set_index("npi")
    p["k"] = [key(r.org[n]) for n in p.index]
    t = p.groupby("k")[YEARS].sum()
    w = d[(d.bill == WEST_HARTFORD) & d.code.isin(x.code.unique())].groupby("year").paid.sum()
    t.loc["WEST HARTFORD"] = w.reindex(YEARS).fillna(0)
    return t, count


def boards():
    s = pd.read_parquet(D + "groups.parquet")
    s["n"] = pd.to_numeric(s.studentcount_current)
    w = s.pivot_table(index="reportingdistrictname", columns="studentgroup", values="n", aggfunc="first").drop("Connecticut")
    b = pd.DataFrame(dict(students=w["All Students"], disabled=w["Students With Disabilities"],
                          low=w["Free/Reduced Price Meal Eligible"]))
    b["k"] = b.index.map(key)
    t, count = paid()
    b = b.join(t, on="k").fillna({y: 0 for y in YEARS})
    b["year"] = b[LAST3].mean(axis=1)
    return b[(b.students >= 1000) & ~b.index.str.contains(OTHER, case=False)], count


def main():
    b, count = boards()
    print("school numbers paid per year (the state says 117 districts):", count.to_dict())
    none, some = b[b.year == 0].sort_values("low", ascending=False), b[b.year > 0].copy()
    print(f"boards with 1,000 students or more: {len(b)}, without a payment 2022-2024: {len(none)}")
    print("median whole claims per student with a disability:", round((some.year / some.disabled).median()))
    some["per"] = some.year / some.low
    like = some[some.low / some.students < .35].per
    lo, mid, hi = like.quantile([.25, .5, .75])
    print(f"similar towns, whole claims per low-income student: {lo:.0f} / {mid:.0f} / {hi:.0f}")
    out = none[["students", "disabled", "low"]].assign(keep_low=none.low * lo * SHARE, keep_high=none.low * hi * SHARE)
    print(out.round(0).to_string())
    print("together a year:", out[["keep_low", "keep_high"]].sum().round(-3).to_dict())
    print("boards under a third of similar towns:", (some.per < mid / 3).sum())


if __name__ == "__main__":
    main()
