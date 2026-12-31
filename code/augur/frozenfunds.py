"""Oklahoma's revolving funds: which balances haven't moved by a cent, and since when.
Data: data.ok.gov, "State of Oklahoma Revolving Funds" (one file a month). Usage: python frozenfunds.py <folder with the CSV files> <result.json>
Months laid out as a full list count. Files by accounting period (fiscal 2021 and 2022) list only changes in most periods, so they are used for the periods with a full list."""
import json, re, sys
from pathlib import Path
import pandas as pd

NAMES = {"agencynumber": "agency", "businessunit": "agency", "agencyname": "agency_name", "agnecyname": "agency_name", "ocpagncyname": "agency_name", "classfundnumber": "fund", "classfield": "fund", "classfld": "fund", "substraclassfld": "fund",
         "classfunddescription": "fund_name", "classdescription": "fund_name", "ocpclassdescr": "fund_name", "calendaryear": "year", "calendarmonth": "month", "month": "month", "balance": "balance", "totalamount": "balance", "postedtotalamount": "balance", "sumapostedtotalamt": "balance", "fiscalyear": "fy", "accountingperiod": "period"}
FULL = 1000  # a month with fewer funds than this is a list of changes, not a list of balances


def load(folder):
    out = []
    for f in sorted(Path(folder).glob("*.csv")):
        d = pd.read_csv(f, dtype=str, encoding_errors="replace"); d.columns = [NAMES.get(re.sub("[^a-z]", "", c.lower()), c) for c in d.columns]
        if not {"agency", "fund", "balance"} <= set(d.columns): continue
        if "year" in d: d["t"] = pd.to_numeric(d.year, errors="coerce") * 12 + pd.to_numeric(d.month, errors="coerce") - 1
        elif "fy" in d: p = pd.to_numeric(d.period, errors="coerce"); d["t"] = (pd.to_numeric(d.fy, errors="coerce") * 12 - 1 + p).where(p > 0)  # the two full lists (periods 11 and 12 of 2022) fit November and December 2022, right before the list of January 2023; the other periods are changes and drop out below
        else: continue
        d["balance"] = pd.to_numeric(d.balance.str.replace(r"[$,\s]", "", regex=True), errors="coerce"); d["key"] = d.agency.str.strip().str.lstrip("0") + "/" + d.fund.str.strip()
        d["file"] = f.stem; out.append(d.dropna(subset=["t", "balance", "key"])[["key", "t", "balance", "agency_name", "fund_name", "file"]])
    d = pd.concat(out); n = d.groupby("t").key.nunique(); return d[d.t.isin(n[n >= FULL].index)].drop_duplicates(["key", "t", "balance"])


def day(t): return f"{int(t // 12)}-{int(t % 12) + 1:02d}"


def main(folder, out):
    d = load(folder); g = d.pivot_table(index="key", columns="t", values="balance", aggfunc="sum", min_count=1); m = list(g.columns); last = m[-1]; now = g[g[last] > 0]; rows = []
    name = d[d.t == last].drop_duplicates("key").set_index("key")
    for k, r in now.iterrows():
        i = len(m) - 1
        while i > 0 and pd.notna(r[m[i - 1]]) and abs(r[m[i - 1]] - r[last]) < .005: i -= 1
        rows.append(dict(key=k, agency=name.agency_name[k].strip(), fund=name.fund_name[k].strip(), balance=round(float(r[last]), 2), since=day(m[i]), months=int(last - m[i])))
    z = pd.DataFrame(rows).sort_values("balance", ascending=False); res = dict(newest=day(last), full_months=len(m), missing_since_2021=[day(t) for t in range(2021 * 12, int(last)) if t not in m], funds_now=int(g[last].notna().sum()))
    for lim in (24, 60): q = z[z.months >= lim]; res[f"unchanged_{lim}_months"] = dict(funds=len(q), dollars=round(q.balance.sum(), 2), largest=q.head(10).to_dict("records"))
    k = res["unchanged_24_months"]["largest"][0]["key"]; s = g.loc[k].dropna(); res["largest_fund"] = dict(key=k, first=day(s.index[0]), months_shown=len(s), different_balances=int(s.round(2).nunique()))
    a = name[name.fund_name.str.contains("Opioid Abatement")].index[0]; res["main_opioid_fund"] = {day(t): round(float(v), 2) for t, v in g.loc[a].dropna().items() if t >= 2023 * 12}
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf8"); print(json.dumps({x: y for x, y in res.items() if x != "main_opioid_fund"}, indent=0)[:2600])


if __name__ == "__main__": main(*sys.argv[1:3])
