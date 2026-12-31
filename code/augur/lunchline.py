"""F644: crowding just above the lunch share where the internet subsidy jumps.  python -m augur.lunchline 2017 2019   Rules: research/lunchline/PLAN.md"""
import sys, json, numpy as np, pandas as pd
D = "AUGUR_DATA/erateprice/"
def load(y0, y1):
    a = pd.concat([pd.read_csv(D + f"a{y}.csv", dtype=str) for y in range(y0, y1 + 1)]); a["y"] = a.funding_year.astype(int)
    for c in ("full_time_students", "total_eligible_nslp_students", "nslp_percentage", "c1_discount", "pre_discount_eligible_amount"): a[c] = pd.to_numeric(a[c], errors="coerce")
    a = a.sort_values("certified_datetime").drop_duplicates(["epc_organization_id", "y"], keep="last"); a = a[a.full_time_students > 0]; a["share"] = a.total_eligible_nslp_students / a.full_time_students; a["b"] = np.floor(a.share * 100 + .5 + 1e-9); a["t"] = a.organization_entity_type_name; return a
def line(h, cut):
    ks = [k for k in range(cut - 10, cut + 10) if k not in (cut - 2, cut - 1, cut, cut + 1)]; ks = [k for k in ks if 2 <= k <= 97]; c = np.polyfit(np.array(ks) - cut, h.reindex(ks).fillna(0), 2); e = np.polyval(c, [-2, -1, 0, 1]); lo, hi = h.reindex([cut - 2, cut - 1]).fillna(0).sum(), h.reindex([cut, cut + 1]).fillna(0).sum(); return lo, e[:2].sum(), hi, e[2:].sum()
def boot(q, cut, n=200):
    rng = np.random.RandomState(1); ids = q.epc_organization_id.unique(); g = q.groupby("epc_organization_id").b.apply(list); v = g.reindex(ids).values; o = []
    for _ in range(n):
        s = rng.randint(0, len(ids), len(ids)); h = pd.Series(np.concatenate([v[i] for i in s])).value_counts(); a, b, c, d = line(h, cut); o.append((a / b - 1, c / d - 1))
    return np.percentile(np.array(o), [2.5, 97.5], axis=0)
def report(a, cuts=(20, 35, 50, 75), bs=True):
    r = {}
    for t, q0 in (("district", a[(a.t == "School District") & (a.full_time_students >= 200)]), ("school", a[(a.t == "School") & (a.full_time_students >= 200)])):
        for u in ("Urban", "Rural", "both"):
            q = q0 if u == "both" else q0[q0.is_urban == u]; h = q.b.value_counts()
            for c in cuts:
                lo, el, hi, eh = line(h, c); ci = boot(q, c) if bs and u != "both" else None; r[f"{t} {u} {c}"] = dict(below=int(lo), below_exp=round(el), above=int(hi), above_exp=round(eh)); print(f"{t:8s} {u:5s} {c}: two points below {lo:.0f} against {el:.0f} ({100*(lo/el-1):+.0f}%), two points above {hi:.0f} against {eh:.0f} ({100*(hi/eh-1):+.0f}%)", "" if ci is None else f"  range below {100*ci[0][0]:+.0f} to {100*ci[1][0]:+.0f}, above {100*ci[0][1]:+.0f} to {100*ci[1][1]:+.0f}")
    return r
if __name__ == "__main__":
    a = load(int(sys.argv[1]), int(sys.argv[2])); print(len(a), "applicant-years"); r = report(a); print("lines where nothing changes"); report(a, (25, 30, 42, 60, 65, 85), False); json.dump(r, open(f"research/lunchline/count_{sys.argv[1]}_{sys.argv[2]}.json", "w"), indent=1)
