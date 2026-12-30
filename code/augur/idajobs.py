"""F569: jobs promised and jobs reported in New York's local tax-break projects. Rules: research/idajobs/PLAN.md
python -m augur.idajobs practice|exam"""
import sys
import numpy as np, pandas as pd
from augur.pilotdue import load as raw

N = dict(b="of_ftes_before_ida_status", c="original_estimate_of_jobs_to_be_created", r="original_estimate_of_jobs_to_be_retained", f="current_of_ftes", net="net_employment_change")
K = ["authority_name", "project_code"]


def load():
    d = raw().rename(columns={"current_year_is_last_year_of_project": "last"})
    for k, v in N.items(): d[k] = pd.to_numeric(d[v], errors="coerce")
    return d


def finished(d, a, b):
    w = d[(d["last"] == "Yes") & d.y.between(a, b) & (d.c >= 10)].copy(); w["met"] = w.net >= w.c; w["zero"] = w.f == 0
    o = d[K + ["y", "net"]].assign(y=d.y + 2).rename(columns={"net": "early"}).drop_duplicates(K + ["y"]); return w.merge(o, on=K + ["y"], how="left")


def jumps(d, years):
    p = d.drop_duplicates(K + ["y"]).pivot_table(index=K, columns="y", values="f"); out = []
    for y in years:
        a, b, c = p[y - 1], p[y], p[y + 1]; hi, lo = np.maximum(a, c), np.minimum(a, c)
        s = (b >= 5 * hi.clip(lower=1)) & (b - hi >= 50); t = (lo >= 5 * b.clip(lower=1)) & (lo - b >= 50)
        for k, m, v in (("spike", s, b - hi), ("hole", t, b - lo)): out.append(pd.DataFrame(dict(y=y, kind=k, before=a[m], here=b[m], after=c[m], move=v[m])))
    return pd.concat(out).reset_index()


if __name__ == "__main__":
    d = load(); a, b = (2017, 2020) if sys.argv[1] == "practice" else (2021, 2024); w = finished(d, a, b)
    print("finished", len(w), "reached", round(w.met.mean() * 100, 1), "zero", round(w.zero.mean() * 100, 1), "no net gain", round((w.net <= 0).mean() * 100, 1), "reached where jobs > 0", round(w[~w.zero].met.mean() * 100, 1))
    print("promised", w.c.sum(), "reported net", w.net.sum(), "biggest agency's share", round(w.authority_name.value_counts(normalize=True).iloc[0], 2))
    print(w.groupby(pd.cut(w.c, [9, 49, 99, 1e9], labels=["10-49", "50-99", "100+"])).agg(n=("met", "count"), met=("met", "mean"), zero=("zero", "mean")).round(3).to_string()); print(w.groupby("y").agg(n=("met", "count"), met=("met", "mean"), zero=("zero", "mean")).round(3).to_string())
    e = w[w.early.notna()]; h = e.early >= .5 * e.c; print("early half reached", h.sum(), round(e[h].met.mean() * 100, 1), "others", (~h).sum(), round(e[~h].met.mean() * 100, 1))
    k = w[(w.r > 0) | (w.b > 0)]; print("reached incl. jobs to keep (f >= c + r)", round((w.f >= w.c + w.r).mean() * 100, 1))
    j = jumps(d, [y for y in range(a, b + 1) if y - 1 >= 2017 and y + 1 <= 2024 and (y <= 2019 or a > 2020)]); t = d.groupby("y").net.sum()
    g = j.groupby(["y", "kind"]).move.agg(["count", "sum"]).unstack(fill_value=0); print(g.round(0).to_string()); print((j.groupby("y").move.sum() / t * 100).dropna().round(2).to_dict(), t.round(0).to_dict())
    j.to_csv(f"AUGUR_DATA/idajobs/jumps_{sys.argv[1]}.csv", index=False)
    if sys.argv[1] == "exam":  # added after the exam: how much of the yearly total hangs on zeros and on one project
        u = d.drop_duplicates(K + ["y"]); v = u.merge(u[K + ["y", "f"]].assign(y=u.y + 1).rename(columns={"f": "f1"}), on=K + ["y"], how="left"); z = (v.f == 0) & (v.f1 > 0); e = v["last"] == "Yes"; one = v.groupby(K).f.transform("max").eq(0) if len(sys.argv) < 4 else v.authority_name.str.startswith(sys.argv[2]) & (v.project_code == sys.argv[3])
        T = pd.DataFrame({"as reported": v.groupby("y").net.sum(), "last-year zeros": (v.f1 * (z & e)).groupby(v.y).sum(), "n last": (z & e).groupby(v.y).sum(), "other zeros": (v.f1 * (z & ~e)).groupby(v.y).sum(), "one project": (v.net * one).groupby(v.y).sum()})
        T["ended kept"] = T["as reported"] + T["last-year zeros"]; T["and without the one"] = T["ended kept"] - T["one project"]; print(T.round(0).to_string()); print((T[["as reported", "ended kept", "and without the one"]].pct_change() * 100).round(1).to_string())
        x = w.merge(u[K + ["y", "f", "net"]].assign(y=u.y + 1).rename(columns={"f": "f1", "net": "net1"}), on=K + ["y"], how="left"); q = x.zero & (x.f1 > 0); print("zeros in the last year", int(x.zero.sum()), "with jobs the year before", int(q.sum()), "reached if the year before is used", round(np.where(q, x.net1 >= x.c, x.met).mean() * 100, 1))
