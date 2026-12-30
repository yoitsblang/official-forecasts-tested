"""F575: which trades renew their license late. Counts only, no names. python -m augur.laterenew get|count"""
import sys, os
import pandas as pd
from augur import stateland as S
D = "AUGUR_DATA/laterenew"; os.makedirs(D, exist_ok=True)
SKIP = {"MMBR"}  # patient cards, not a trade


def kinds():
    r = pd.read_csv("AUGUR_DATA/laterenew_types.csv"); r = r[~r.credentialtype.isin(SKIP)]
    g = r.groupby(["credentialtype", "e"]).n.sum().reset_index().sort_values("n", ascending=False)
    top = g.drop_duplicates("credentialtype").set_index("credentialtype"); tot = r.groupby("credentialtype").n.sum()
    top["tot"] = tot; return top[(top.tot >= 300) & (top.n / top.tot >= .7)]


def get():
    out = []
    for k, x in kinds().iterrows():
        d = pd.DataFrame(S.get("ngch-56tr", select="date_trunc_ym(issuedate) as iss,date_trunc_ymd(effectivedate) as eff,count(*) as n",
                               where=f"credentialtype='{k}' AND active='1' AND date_trunc_ymd(expirationdate)='{str(x.e)[:10]}'",
                               group="iss,eff", order="n DESC", limit=100000))
        d["kind"] = k; d["end"] = str(x.e)[:10]; out.append(d); print(k, len(d), pd.to_numeric(d.n).sum(), flush=True)
    pd.concat(out).to_csv(D + "/eff.csv", index=False)


def count():
    d = pd.read_csv(D + "/eff.csv"); t = pd.read_csv("AUGUR_DATA/homecare/types.csv").set_index("credentialtype").credential
    for c in ("iss", "eff"): d[c] = pd.to_datetime(d[c], errors="coerce")
    d = d.dropna(); rows = []
    for k, x in d.groupby("kind"):
        s = x.groupby("eff").n.sum(); start = s.idxmax(); old = x[x.iss < start - pd.Timedelta(days=61)]
        w = old.n.sum()
        if w < 200: continue
        late = old[old.eff > start + pd.Timedelta(days=30)]; young = old.iss >= start - pd.Timedelta(days=3 * 365)
        f = lambda m: old[m & (old.eff > start + pd.Timedelta(days=30))].n.sum() / max(1, old[m].n.sum())
        rows.append(dict(kind=k, name=t.get(k), start=start.date(), end=x.end.iloc[0], n=w, onday=old[old.eff == start].n.sum() / w, before=old[old.eff < start].n.sum() / w,
                         late=late.n.sum() / w, young=f(young), older=f(~young), ny=old[young].n.sum()))
    r = pd.DataFrame(rows).sort_values("late", ascending=False); r.to_csv(D + "/late.csv", index=False); return r


if __name__ == "__main__":
    if sys.argv[1] == "get": get()
    else:
        pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 55, "display.max_rows", 300)
        print(count().round(3).to_string())
