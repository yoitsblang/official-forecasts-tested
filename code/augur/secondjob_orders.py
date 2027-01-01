"""F706, after the second count: is the later payment a NEW order or the same one going on? Newcomers July 2021 to December 2024 (order numbers are on file until June 2026)."""
import glob
import numpy as np, pandas as pd
from .firstjob import NAMES
from .secondjob import BUY, FIRM, T
R = pd.read_parquet(T); R = R[R.t0 < "2025-01-01"].set_index("vendor_id"); L = []
for f in sorted(glob.glob(BUY + "y202[2-6]_*.parquet")):
    d = pd.read_parquet(f, columns=["vendor_id", "vendor_type", "account", "payment_date", "payment_status", "amount", "contract_number", "purchase_order_number"]); L.append(d[d.vendor_id.isin(R.index) & d.vendor_type.isin(FIRM) & d.account.astype(str).isin(NAMES) & (d.amount != 0) & ~d.payment_status.fillna("").str.contains("ancel|oid|top", regex=True)])
D = pd.concat(L); D["k"] = (pd.to_datetime(D.payment_date).dt.normalize() - D.vendor_id.map(R.t0)).dt.days; D["po"] = D.purchase_order_number.fillna("").str.strip(); D["con"] = D.contract_number.fillna("").str.strip()
j, l = D[D.k.between(0, 59)], D[D.k.between(183, 547)]; old = set(zip(j.vendor_id, j.po)); l = l.assign(same=[bool(p) and (v, p) in old for v, p in zip(l.vendor_id, l.po)]); print("later lines without an order number", round((l.po == "").mean(), 3), "first", round((j.po == "").mean(), 3))
new = l[~l.same].groupby("vendor_id").amount.sum(); R["newjob"] = new.reindex(R.index).fillna(0) > 0; oc = j[j.con != ""].groupby("vendor_id").con.agg(set); l = l.assign(samecon=[c != "" and c in oc.get(v, set()) for v, c in zip(l.vendor_id, l.con)])
other = l[~l.same & ~l.samecon].groupby("vendor_id").amount.sum(); R["newcon"] = other.reindex(R.index).fillna(0) > 0
b = pd.cut(R.amt, [0, 1000, 5000, 25000, 100000, 1e12], labels=["<1k", "1-5k", "5-25k", "25-100k", ">100k"])
def adj(c, by): m = R.groupby(by + [R.contract], observed=True)[c].agg(["mean", "size"]).unstack().dropna(); w = m["size"][True]; return round(float((m["mean"][False] * w).sum() / w.sum()), 3), round(float((m["mean"][True] * w).sum() / w.sum()), 3)
print("newcomers", len(R), "with contract", int(R.contract.sum()))
for c in ("reg", "newjob", "newcon"): print(c, "all", round(R[c].mean(), 3), "| no contract, contract", R.groupby("contract")[c].mean().round(3).tolist(), "| same size", adj(c, [b]), "| same size and payment days", adj(c, [b, R.days > 1]))
print("two payment days", R.groupby(R.days > 1)[["reg", "newjob"]].mean().round(3).to_dict()); print(R.groupby([b, "contract"], observed=True).newjob.agg(["size", "mean"]).unstack().round(2))
k = R.groupby("kind").newjob.agg(["size", "mean"]); print(k[k["size"] >= 40].sort_values("mean").round(2)); i = np.random.default_rng(1).integers(0, len(R), (2000, len(R))); v, c = R.newjob.values, R.contract.values; q = [v[x][c[x]].mean() - v[x][~c[x]].mean() for x in i]; print("difference range", np.round(np.quantile(q, [.025, .975]), 3))
print("half years", R.groupby(R.t0.dt.to_period("Q").map(lambda p: f"{p.year}H{1 + (p.quarter > 2)}")).newjob.mean().round(3).to_dict())
R.reset_index()[["vendor_id", "t0", "kind", "contract", "reg", "newjob"]].to_parquet("AUGUR_DATA/secondjob_orders.parquet")
