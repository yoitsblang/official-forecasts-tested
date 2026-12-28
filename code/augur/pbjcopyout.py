"""F410: public totals and a list without the homes' names. The numbers of the homes stay in a private file and go to the agency only."""
import json, re
import numpy as np, pandas as pd
from . import pbjstaff as S

O = S.O; J = json.load(open("research/pbjcopy/private_homes.json"))


def stars(h, PI):
    r = {}
    for t in sorted(PI):
        if t >= 202507 and h in PI[t].index:
            z = PI[t].loc[h]; v = z.get("Reported Total Nurse Staffing Hours per Resident per Day"); r[str(t)] = dict(staffing=z.get("Staffing Rating"), overall=z.get("Overall Rating"), hours=None if v != v else round(float(v), 2))
    return r


def main():
    o = pd.concat([pd.read_csv(O + f, dtype=dict(a=str, b=str)) for f in ("pairs.csv", "pairs_2026Q2.csv")]).drop_duplicates(["q", "a", "b"]); A = o[o.odd_same >= 20]; B = o[(o.odd_same >= 5) & (o.same >= .8 * o.days)]
    au = dict(quarters_looked_at=38, rule="8 nurse columns the same on the same date; odd day = two of RN, LPN, aide hours not a multiple of 0.25", pairs_20_odd_days=len(A), of_these_every_day=int((A.same == A.days).sum()), pairs_80_percent_of_days=len(B), every_day=int((B.same == B.days).sum()), homes=len(set(B.a) | set(B.b)), quarters_with_one=int(B.q.nunique()), by_year=B.groupby(B.q.str[:4]).size().to_dict(), more_than_10_residents_apart=int(((B.cen_a - B.cen_b).abs() > 10).sum()))
    L = B[["q", "sa", "sb", "days", "same", "cen_a", "cen_b", "hrs", "hrs_b"]].rename(columns=dict(q="quarter", sa="state_1", sb="state_2", same="days_identical", cen_a="residents_1", cen_b="residents_2", hrs="nurse_hours_a_day_1", hrs_b="nurse_hours_a_day_2")).round(1); L.to_csv("research/pbjcopy/pairs_public.csv", index=False)
    PI = pd.read_pickle(O + "pi.pkl"); Q = sorted(S.U); rec = {}
    for st, q in J["quarter"].items():
        a, b = J[st]; x, y = S.get(q, a), S.get(q, b); K = ["date", "job", "hrs"]; i = Q.index(q); r = dict(quarter=q, rows=[len(x), len(y)], rows_same_day_job_hours=int(pd.concat([x.groupby(K).size(), y.groupby(K).size()], axis=1).fillna(0).min(axis=1).sum()), workers=[x.id.nunique(), y.id.nunique()], known={})
        for n, h, w in (("first", a, x), ("second", b, y)):
            for j in (i - 1, i + 1):
                f = f"{O}w_{Q[j]}_{h}.parquet" if 0 <= j < len(Q) else None
                try: v = pd.read_parquet(f)
                except Exception: continue
                r["known"][f"{n} home, hours by workers also there in {Q[j]}"] = round(float(w[w.id.isin(set(v.id))].hrs.sum() / w.hrs.sum()), 3)
        r["stars_second_home"] = stars(b, PI); rec[st] = r
    au["five_latest"] = rec; json.dump(au, open("research/pbjcopy/audit.json", "w"), indent=1); print(json.dumps(au, indent=1))


if __name__ == "__main__": main()
