"""F408 part C: reports received before their month was over. python -m augur.dmrearly <year>"""
import sys
import numpy as np, pandas as pd
from .dmrcopy import D

K = ["PERM_FEATURE_NMBR", "PARAMETER_CODE", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE", "VALUE_TYPE_CODE", "DMR_UNIT_CODE"]


def run(y):
    A, V = [], []
    for c in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, usecols=K + ["EXTERNAL_PERMIT_NMBR", "MONITORING_PERIOD_END_DATE", "VALUE_RECEIVED_DATE", "DMR_VALUE_NMBR"], chunksize=400_000):
        c = c[c.VALUE_RECEIVED_DATE != ""]; u = {s: pd.Timestamp(year=int(s[6:]), month=int(s[:2]), day=int(s[3:5])).toordinal() for s in set(c.MONITORING_PERIOD_END_DATE) | set(c.VALUE_RECEIVED_DATE)}
        e = c.MONITORING_PERIOD_END_DATE.map(u).astype(np.int32); g = c.VALUE_RECEIVED_DATE.map(u).astype(np.int32); f = (c.PARAMETER_CODE == "50050") & c.STATISTICAL_BASE_CODE.isin(["MK", "DB", "AB", "3K"])
        A.append(pd.DataFrame(dict(permit=c.EXTERNAL_PERMIT_NMBR, end=e, late=g - e, flow=f)).groupby(["permit", "end"]).agg(n=("late", "size"), latest=("late", "max"), first=("late", "min"), flow=("flow", "max")).reset_index())
    t = pd.concat(A).groupby(["permit", "end"]).agg(n=("n", "sum"), latest=("latest", "max"), first=("first", "min"), flow=("flow", "max")).reset_index(); t = t[t.n >= 5]; t["early"] = t.latest <= -2
    E = t[t.early]; P = set(E.permit); R = pd.concat([c[c.EXTERNAL_PERMIT_NMBR.isin(P)] for c in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, usecols=K + ["EXTERNAL_PERMIT_NMBR", "MONITORING_PERIOD_END_DATE", "DMR_VALUE_NMBR"], chunksize=400_000)]); R["end"] = R.MONITORING_PERIOD_END_DATE.map({s: pd.Timestamp(year=int(s[6:]), month=int(s[:2]), day=int(s[3:5])).toordinal() for s in R.MONITORING_PERIOD_END_DATE.unique()}); G = {k: g.drop_duplicates(K).set_index(K).DMR_VALUE_NMBR.astype(float) for k, g in R.groupby(["EXTERNAL_PERMIT_NMBR", "end"])}
    def eq(p, e, d):
        k = pd.Timestamp.fromordinal(int(e)) + pd.offsets.MonthEnd(d); a, b = G.get((p, e)), G.get((p, k.toordinal()))
        if a is None or b is None: return np.nan
        j = pd.concat([a, b], axis=1, join="inner"); j = j[(j.iloc[:, 0] != 0) | (j.iloc[:, 1] != 0)]; return (j.iloc[:, 0] == j.iloc[:, 1]).mean() if len(j) >= 5 else np.nan
    t = t[t.permit.isin(P)].copy(); t["prev"] = [eq(p, e, -1) for p, e in zip(t.permit, t.end)]; t["next"] = [eq(p, e, 1) for p, e in zip(t.permit, t.end)]; return t, len(set(pd.concat(A).permit)), sum(len(x) for x in A)


if __name__ == "__main__":
    y = sys.argv[1]; t, np_, nr = run(y); t.to_csv(D + f"early_{y}.csv", index=False); E, O = t[t.early], t[~t.early]
    print(y, "permits", np_, "permit-months about", nr, "| early", len(E), "permits", E.permit.nunique(), "| with average flow", E.flow.sum(), E[E.flow].permit.nunique()); print("days early", pd.cut(-E.latest, [1, 3, 7, 14, 21, 31, 62, 200, 370, 4000]).value_counts().sort_index().to_dict()); print("by state", E.permit.str[:2].value_counts().head(20).to_dict())
    for n, d in (("early", E), ("early with flow", E[E.flow]), ("same permits, on time", O)): print(n, len(d), "same as the month before (0.9+):", (d.prev >= .9).sum(), "of", d.prev.notna().sum(), "| same as the month after:", (d.next >= .9).sum(), "of", d.next.notna().sum())
    print(E[E.flow].sample(min(20, E.flow.sum()), random_state=3).assign(end=lambda d: d.end.map(lambda v: pd.Timestamp.fromordinal(int(v)).date())).to_string())
