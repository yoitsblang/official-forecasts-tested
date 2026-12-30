"""F567: what New York's IDA projects should have paid under their PILOT deals, and what they paid. Rules: research/pilotdue/PLAN.md
python -m augur.pilotdue rules | short [practice|exam]"""
import sys
import numpy as np, pandas as pd

D = "AUGUR_DATA/filedoctor/data_ny_gov/csv/"
R = ("county", "local", "school")


def load(part=None):
    d = pd.read_csv(D + "9rtk-3fkw.csv", dtype=str).rename(columns={"amt_pilot_school_due": "school_due", "school_district_pilot_made": "school_made", "county_pilot_due": "county_due", "county_pilot_made": "county_made", "local_pilot_due": "local_due", "local_pilot_made": "local_made", "total_pilot_payments_due": "due", "total_pilot_made": "made"})
    for c in [c for c in d if c.endswith(("_due", "_made", "_amount", "exemptions")) or c in ("due", "made")]: d[c] = pd.to_numeric(d[c], errors="coerce")
    d["y"] = pd.to_datetime(d.fiscal_year_end_date).dt.year
    return d if part is None else d[d.y <= 2020] if part == "practice" else d[d.y >= 2021]


def rules(d):
    z = d.fillna({c: 0 for c in d if d[c].dtype != object}); t = {"due": sum(z[r + "_due"] for r in R), "made": sum(z[r + "_made"] for r in R)}
    ex = [c for c in d if c.endswith("exemption_amount")]; t["total_exemptions"] = z[ex].sum(axis=1); t["net_exemptions"] = z.total_exemptions - z.made
    return {k: (z[k] - v).round(2) for k, v in t.items()}


def short(d):
    s = (d.due - d.made.fillna(0)); return (s > 1000) & (s > .05 * d.due)


def debt():
    for i in ("f7ju-wpvk", "vfju-zm9q", "dtk8-znku", "utc6-v4cn"):
        x = pd.read_csv(D + i + ".csv", dtype=str); a, n, o, e = ("begin_amount_total", "new_debt_issuance", "amount_retired", "end_amount_total")
        for c in (a, n, o, e): x[c] = pd.to_numeric(x[c], errors="coerce")
        x = x[x[[a, e]].notna().any(axis=1)].fillna({c: 0 for c in (a, n, o, e)}); g = (x[a] + x[n] - x[o] - x[e]).round(2); x["y"] = pd.to_datetime(x.fiscal_year_end_date).dt.year; k = ["authority_name", "type_of_debt", "debt_program"]; x["debt_program"] = x.debt_program.fillna("")
        p = x.groupby(k + ["y"], as_index=False).agg(b=(a, "sum"), e=(e, "sum")); q = p.merge(p.assign(y=p.y + 1), on=k + ["y"], suffixes=("", "_old")); f = (q.b - q.e_old).round(2); yield i, x, g, q, f


if __name__ == "__main__":
    if sys.argv[1] == "rules":
        for p in sys.argv[2:]:
            d = load(p); print(p, len(d)); [print("  ", k, "off", int((v.abs() > 1).sum()), f"{(v.abs() <= 1).mean() * 100:.2f}% agree", "biggest", v.abs().max()) for k, v in rules(d).items()]
    if sys.argv[1] == "short":
        d = load(sys.argv[2]); d["s"] = short(d); w = d[d.due > 0]; print(w.groupby("y").apply(lambda x: pd.Series(dict(rows=len(x), due=x.due.sum() / 1e6, made=x.made.sum() / 1e6, short=x.s.sum(), short_m=(x.due - x.made.fillna(0))[x.s].sum() / 1e6, over_m=(x.made.fillna(0) - x.due).clip(lower=0).sum() / 1e6))).round(2).to_string())
    if sys.argv[1] == "debt":
        for i, x, g, q, f in debt(): print(i, len(x), "end formula off", int((g.abs() > 1).sum()), "chain pairs", len(q), "agree", round((f.abs() <= 1).mean() * 100, 1))
