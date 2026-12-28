"""F408: raw rows of the copied pairs. python -m augur.dmrraw"""
import pandas as pd
from .dmrcopy import D, COL

K = ["PERM_FEATURE_NMBR", "PARAMETER_CODE", "PARAMETER_DESC", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE", "VALUE_TYPE_CODE", "DMR_UNIT_CODE"]


def raw():
    c = pd.read_csv(D + "copies.csv"); o = []
    for y, d in c.groupby("year"):
        w = set(d.permit); x = pd.concat([t[t.EXTERNAL_PERMIT_NMBR.isin(w)] for t in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, chunksize=400_000)]); x["year"] = y; o.append(x)
    pd.concat(o).to_pickle(D + "raw_all.pkl")


def allshare():
    """Per copied pair: how many of ALL its number lines (also short ones) are the same, and when each report came in."""
    c = pd.read_csv(D + "copies.csv"); R = pd.read_pickle(D + "raw_all.pkl"); G = dict(tuple(R.groupby(["year", "EXTERNAL_PERMIT_NMBR"]))); o = []
    for r in c.itertuples():
        x = G[(r.year, r.permit)]; f = {m: x[x.MONITORING_PERIOD_END_DATE == m].drop_duplicates(K).set_index(K) for m in (r.a, r.b)}; j = f[r.a][["DMR_VALUE_NMBR"]].join(f[r.b][["DMR_VALUE_NMBR"]], how="inner", rsuffix="2"); v = j.DMR_VALUE_NMBR.astype(float) == j.DMR_VALUE_NMBR2.astype(float); g = [f[m].VALUE_RECEIVED_DATE.mode() for m in (r.a, r.b)]
        o.append((len(j), int(v.sum()), *[(q[0] if len(q) else "") for q in g], sum(pd.to_numeric(f[r.a].EXCEEDENCE_PCT, errors="coerce") > 0), sum(pd.to_numeric(f[r.b].EXCEEDENCE_PCT, errors="coerce") > 0)))
    c[["all", "allsame", "gotA", "gotB", "overA", "overB"]] = o; c["allshare"] = c.allsame / c["all"]; c.to_csv(D + "copies2.csv", index=False); return c


if __name__ == "__main__":
    raw(); c = allshare(); z = c[c.flow >= 1]
    for n, d in (("all", c), ("with flow", z)): print(n, len(d), "| share of ALL lines the same: middle", d.allshare.median(), "90%+", (d.allshare >= .9).mean().round(3), "every one", (d.allshare == 1).mean().round(3), "| lines, middle", d["all"].median(), "| both sent the same day", (d.gotA == d.gotB).mean().round(3), "| a limit broken in either", ((d.overA + d.overB) > 0).mean().round(3))
    print(z.sample(20, random_state=5)[["permit", "a", "b", "n", "same", "all", "allsame", "gotA", "gotB"]].to_string()); print(c[c.permit.isin(["AL0022641", "FL0620564", "GA0050172"])].to_string())
