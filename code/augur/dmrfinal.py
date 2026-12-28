"""F408: last filter after the second count: at least five different matching numbers. python -m augur.dmrfinal"""
import pandas as pd
from .dmrcopy import D
from .dmrraw import K


def sig(s): return len(s.replace(".", "").replace("-", "").lstrip("0"))


def final():
    c = pd.read_csv(D + "copies2.csv"); R = pd.read_pickle(D + "raw_all.pkl"); G = dict(tuple(R.groupby(["year", "EXTERNAL_PERMIT_NMBR"]))); o = []
    for r in c.itertuples():
        x = G[(r.year, r.permit)]; f = {m: x[x.MONITORING_PERIOD_END_DATE == m].drop_duplicates(K).set_index(K) for m in (r.a, r.b)}; j = f[r.a][["DMR_VALUE_NMBR"]].join(f[r.b][["DMR_VALUE_NMBR", "VALUE_RECEIVED_DATE"]], how="inner", rsuffix="2"); j["hit"] = j.DMR_VALUE_NMBR.astype(float) == j.DMR_VALUE_NMBR2.astype(float)
        t = x.drop_duplicates(K + ["MONITORING_PERIOD_END_DATE"]); months = t.groupby(K).MONITORING_PERIOD_END_DATE.nunique(); same = t.assign(v=t.DMR_VALUE_NMBR.astype(float)).groupby(K).v.agg(lambda s: s.value_counts().iloc[0]); const = (same / months.clip(lower=1)) > .34
        m = j[j.hit & (j.DMR_VALUE_NMBR.map(sig) >= 3)]; free = m[[not (const.get(i, False) and months.get(i, 0) >= 6) for i in m.index]]; w = j[j.index.get_level_values("PARAMETER_CODE") == "50050"]
        late = max(pd.to_datetime(r.a), pd.to_datetime(r.b)); q = f[late.strftime("%m/%d/%Y")].VALUE_RECEIVED_DATE; q = pd.to_datetime(q[q != ""]); o.append((free.DMR_VALUE_NMBR.astype(float).nunique(), len(w), int(w.hit.sum()), bool(len(q) and q.max() <= late)))
    c[["different", "flowlines", "flowsame", "before_end"]] = o; c["keep"] = c.different >= 5; c.to_csv(D + "copies3.csv", index=False); return c


if __name__ == "__main__":
    c = final(); print("different values", c.different.describe().to_dict()); print("dropped", (~c.keep).sum(), c[~c.keep].permit.nunique()); print(c[~c.keep][["permit", "a", "b", "n", "all", "allsame", "different", "flowlines", "flowsame"]].to_string()); k = c[c.keep]; print("kept", len(k), "permits", k.permit.nunique(), "| every number", (k["all"] == k.allsame).sum(), "| neighbours", (k.gap == 1).mean().round(3), (k.gap == 1).sum(), "| flow lines there and different", ((k.flowlines > 0) & (k.flowsame == 0)).sum(), "| no flow", (k.flowlines == 0).sum(), "| later month in on or before its last day", k.before_end.sum()); print(k.groupby("year").agg(pairs=("permit", "size"), permits=("permit", "nunique"), before=("before_end", "sum")).to_string())
