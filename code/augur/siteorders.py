"""F442 corrected after the second count: orders under one umbrella contract at one place are one contract; the placeholder firm name is dropped.
python -m augur.siteorders test | near"""
import json, sys
import numpy as np, pandas as pd
from augur import siteagain as S
from augur.rebid import D
SITE = S.SITE


def merged():
    d = pd.read_parquet(D + "site.parquet"); d = d[d.start.notna() & d.end.notna() & (d.end > d.start) & (d.money > 10000) & d.psc.isin(SITE) & ~d.name.str.contains("UNDISCLOSED", na=False)].copy()
    p = d.gid.str.split("_"); d["parent"] = p.str[4]; d["pag"] = p.str[5]; none = d.parent.isna() | d.parent.eq("-NONE-"); d["place"] = d.psc + "|" + d["sub"].fillna("") + "|" + d.zip.fillna(d.st.fillna("") + d.city.fillna(""))
    d["one"] = np.where(none, d.gid, d.pag.fillna("") + "/" + d.parent.fillna("") + "/" + d.firm + "/" + d.place); print("orders under a parent", round(1 - none.mean(), 3))
    m = d.sort_values("start").groupby("one").agg(gid=("gid", "last"), firm=("firm", "first"), start=("start", "min"), end=("end", "max"), money=("money", "sum"), psc=("psc", "first"), key=("place", "first"), n=("gid", "size")).reset_index(); m["yr"] = m.money / np.maximum((m.end - m.start).dt.days / 365.25, .25)
    return d, m


def look(m, lo, hi):
    T = pd.Timedelta; by = {k: list(zip(g.start, g.firm, g.one, g.yr)) for k, g in m.groupby("key")}; j = m[((m.end - m.start).dt.days >= 270) & (m.end >= lo) & (m.end < hi)].copy()
    def f(r, c): e = r.end + T(days=c); return [a == r.firm for s, a, o, y in by[r.key] if o != r.one and e - T(days=60) <= s <= e + T(days=120) and r.yr / 4 <= y <= r.yr * 4]
    L = [f(r, 0) for r in j.itertuples()]; j["again"] = [len(x) > 0 for x in L]; j["kept"] = [any(x) for x in L]; j["c0"] = [len(f(r, -365)) > 0 for r in j.itertuples()]
    j["c1"] = [float(len(f(r, 365)) > 0) if r.end + T(days=365) <= pd.Timestamp("2025-12-31") else np.nan for r in j.itertuples()]; j["control"] = j[["c0", "c1"]].astype(float).mean(axis=1); j["before"] = [sum(a == r.firm and s < r.start for s, a, o, y in by[r.key]) for r in j.itertuples()]; return j


def test():
    d, m = merged(); a = look(m, "2018-10-01", "2026-04-01"); c = pd.Timestamp("2022-10-01"); out = S.report(a[a.end < c], a[a.end >= c], "umbrella orders as one contract, ends 2022-10 to 2026-03"); json.dump(out, open("research/rebid/site_orders.json", "w"), indent=1, default=float)


def near():
    d, m = merged(); a = look(m, "2018-10-01", "2026-04-01"); n = pd.read_parquet(D + "near.parquet"); of = d.set_index("gid").one; assert of.index.is_unique
    n["one"] = n.gid.map(of); x = m.set_index("one"); q = x.loc[n.one.dropna().unique()].reset_index(); by = {k: list(zip(g.start, g.firm)) for k, g in m.groupby("key")}; q["before"] = [sum(f == r.firm and s < r.start for s, f in by[r.key]) for r in q.itertuples()]
    q["p_again"], _, _ = S.fit(a, q, "again"); q["p_kept"], _, _ = S.fit(a[a.again], q, "kept"); n = n.drop(columns=["p_again", "p_kept", "before"]).merge(q[["one", "before", "p_again", "p_kept", "n"]].rename(columns=dict(n="orders")), on="one", how="left")
    print(len(n), n.p_again.isna().sum(), n.before.clip(upper=2).value_counts().to_dict(), n[["p_again", "p_kept"]].describe().round(2)); n.to_parquet(D + "near2.parquet")


if __name__ == "__main__": dict(test=test, near=near)[sys.argv[1]]()
