"""F678: rows in thousands of dollars in California's table of pension plans.
Table: https://bythenumbers.sco.ca.gov/resource/yp57-bgvx.csv?$limit=50000 (fiscal 2017 to 2025). Rules: plans/pensionunits.md"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
L, A, U = "actuarial_accrued_liability", "actuarial_value_of_assets", "unfunded_actuarial_accrued"
def mark(d):
    d = d.copy()
    for c in (L, A, U): d[c] = pd.to_numeric(d[c], errors="coerce")
    d["thousands"] = False; d["why"] = ""
    for n, g in d.groupby("entity_name"):
        v = g[L]; v = v[v > 0]
        if len(v) < 2: continue
        big = v[v >= v.max() / 60]; small = v.drop(big.index)
        for i in small.index:
            t = g.fiscal_year[i]; near = big.loc[(g.fiscal_year[big.index] - t).abs().sort_values().index[:2]]
            if any(abs(v[i] * 1000 / x - 1) <= .4 for x in near): d.loc[i, ["thousands", "why"]] = [True, "own other years"]
    return d
def count(d):
    d = mark(d); out = dict(rows=len(d), plans=int(d.entity_name.nunique()), rows_thousands=int(d.thousands.sum()), plans_thousands=int(d.entity_name[d.thousands].nunique()), years={})
    for y, g in d.groupby("fiscal_year"):
        k = np.where(g.thousands, 1000, 1); s, f = g[L].sum(), (g[L] * k).sum(); su, fu = g[U].sum(), (g[U] * k).sum(); out["years"][int(y)] = dict(plans=len(g), wrong=int(g.thousands.sum()), liability_shown=round(s / 1e9, 2), liability_right=round(f / 1e9, 2), gap_shown=round(su / 1e9, 2), gap_right=round(fu / 1e9, 2))
    return out, d
def two_levels(d, cols, key="entity_name"):
    """any of the office's pension tables: a row counts when all its filled amounts lie 1,000 times under the same plan's nearest full-size year (within 40%)"""
    d = d.copy(); d["thousands"] = False
    for c in cols: d[c] = pd.to_numeric(d[c], errors="coerce")
    for n, g in d.groupby(key):
        v = g[cols[0]]; v = v[v > 0]
        if len(v) < 2: continue
        big = v[v >= v.max() / 60]
        for i in v.drop(big.index).index:
            near = big.loc[(g.fiscal_year[big.index] - g.fiscal_year[i]).abs().sort_values().index[:2]]; o = [c for c in cols[1:] if g[c][i] > 0]
            if any(abs(v[i] * 1000 / x - 1) <= .4 for x in near) and all(any(.3 < g[c][i] * 1000 / g[c][j] < 3 for j in near.index if g[c][j] > 0) for c in o): d.loc[i, "thousands"] = True
    return d
def trend(d, t):
    """the office's own yearly total (table ph46-hvim) beside the sum of its plan table"""
    a = t.assign(y=t.fiscal_year.astype(str).str[4:].astype(int)).set_index("y")[U]; b = pd.to_numeric(d[U], errors="coerce").groupby(d.fiscal_year).sum(); return {int(y): dict(trend=int(a[y]), table=int(b[y]), short=int(b[y] - a[y])) for y in b.index}
if __name__ == "__main__":
    B = "https://bythenumbers.sco.ca.gov/resource/"; d0 = pd.read_csv(B + "yp57-bgvx.csv?$limit=50000", low_memory=False); o, d = count(d0); w = d[d.thousands].sort_values(["entity_name", "fiscal_year"]); o["trend"] = trend(d0, pd.read_csv(B + "ph46-hvim.csv"))
    o["years"] = {k: {a: float(b) for a, b in v.items()} for k, v in o["years"].items()}; o["rows in thousands"] = [dict(plan=r.entity_name, fiscal_year=int(r.fiscal_year), liability=float(r[L])) for _, r in w.iterrows()]
    Path("research/pensionunits").mkdir(exist_ok=True, parents=True); json.dump(o, open("research/pensionunits/count.json", "w"), indent=1); print(json.dumps(o["trend"])); print(o["years"][2017], o["rows_thousands"], o["plans_thousands"])
