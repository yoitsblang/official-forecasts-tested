"""A firm's first job for the State of Connecticut: does a second one follow? (F706)  table | practice | exam"""
import glob, sys
import numpy as np, pandas as pd
from .firstjob import NAMES
BUY = "AUGUR_DATA/ctbuy/"; T = "AUGUR_DATA/secondjob.parquet"; FIRM = {"Corporation", "LLC - Partnership", "LLC - Corporation", "LLC - Single Member", "Partnership"}; DAY = pd.Timedelta(days=1)


def table():
    """one row per newcomer: first job (60 days) and what came in months 7 to 18"""
    c = ["vendor_id", "vendor_type", "account", "payment_date", "payment_status", "amount", "contract_number", "department", "payment_id"]; L = [pd.read_parquet(f, columns=c) for f in sorted(glob.glob(BUY + "y20*_*.parquet"))]
    w = pd.read_parquet("AUGUR_DATA/ctppp/pay1827.parquet"); w = w[w.payment_date >= "2026-07-01"]; code = pd.read_parquet(sorted(glob.glob(BUY + "y2026_*.parquet"))[-1], columns=["account", "expense_category"]).drop_duplicates("expense_category").set_index("expense_category").account      # July to December 2026
    w = w.assign(account=w.expense_category.map(code), payment_status="Paid"); print("no account for", round(100 * w.account.isna().mean(), 1), "% of the newest rows"); L.append(w[c]); D = pd.concat(L, ignore_index=True); D = D[~D.payment_status.fillna("").str.contains("ancel|oid|top", regex=True)]
    D["t"] = pd.to_datetime(D.payment_date).dt.normalize(); D = D.dropna(subset=["t"]); D["account"] = D.account.astype(str); print(len(D), D.t.min().date(), D.t.max().date(), D.vendor_id.nunique())
    first = D.groupby("vendor_id").t.min(); ok = D[D.vendor_type.isin(FIRM) & D.account.isin(NAMES) & (D.amount != 0)]; a = ok.groupby("vendor_id").t.min(); new = a[(a >= "2021-07-01") & (a == first.reindex(a.index))]      # the very first payment of any kind is one of these
    x = ok[ok.vendor_id.isin(new.index)].copy(); x["k"] = (x.t - x.vendor_id.map(new)).dt.days; j = x[x.k < 60]; late = x[(x.k >= 183) & (x.k < 548)]; g = j.groupby("vendor_id")
    R = pd.DataFrame(dict(t0=new)).join(pd.DataFrame(dict(amt=g.amount.sum(), days=g.t.nunique(), deps=g.department.nunique(), contract=g.contract_number.apply(lambda v: v.fillna("").str.strip().ne("").any()))))
    top = j.groupby(["vendor_id", "account"]).amount.sum().reset_index().sort_values("amount").drop_duplicates("vendor_id", keep="last").set_index("vendor_id").account; td = j.groupby(["vendor_id", "department"]).amount.sum().reset_index().sort_values("amount").drop_duplicates("vendor_id", keep="last").set_index("vendor_id").department
    R["account"], R["dep"] = top, td; R["type"] = ok.drop_duplicates("vendor_id").set_index("vendor_id").vendor_type; R["later"] = late.groupby("vendor_id").amount.sum(); R["later"] = R.later.fillna(0); R["reg"] = R.later > 0; R["big"] = R.later >= 25000
    R = R[R.amt > 0]; R["kind"] = R.account.map(lambda k: NAMES[k][0]); R["group"] = R.account.map(lambda k: NAMES[k][1]); R.reset_index().to_parquet(T); print("newcomers", len(R), R.groupby(R.t0.dt.to_period("Q")).size().to_dict())


def show(R):
    r = R.reg; print(f"n {len(R)}  regular {r.mean():.3f}  big {R.big.mean():.3f}"); rate = lambda k: (int(k.sum()), round(float(r[k].mean()), 3), round(float(R.big[k].mean()), 3))
    print("contract", rate(R.contract), "none", rate(~R.contract)); print("2nd payment day within 60", rate(R.days > 1), "one", rate(R.days == 1))
    print("amount", {str(b): rate(k == b) for k in [pd.cut(R.amt, [0, 1000, 5000, 25000, 100000, 1e12])] for b in k.cat.categories})


def kinds(R, n=30): g = R.groupby("kind").agg(n=("reg", "size"), reg=("reg", "mean"), big=("big", "mean"), typical=("amt", "median")); return g[g.n >= n].sort_values("reg", ascending=False)


def X(R, P):
    """facts known 60 days after the first payment; kinds by their pulled-in share in practice"""
    m = P.reg.mean(); g = P.groupby("kind").reg.agg(["sum", "size"]); k = R.kind.map((g["sum"] + 20 * m) / (g["size"] + 20)).fillna(m)
    return np.c_[np.log10(R.amt.clip(10)), R.days > 1, np.log(R.days), R.contract, R.deps > 1, k * 10, R.type == "Corporation"].astype(float)


def rule(P, E):
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    p = make_pipeline(StandardScaler(), LogisticRegression(C=.3)).fit(X(P, P), P.reg).predict_proba(X(E, P))[:, 1]; q = pd.qcut(p, 5, labels=False); print("sorting", round(roc_auc_score(E.reg, p), 3), "fifths said", np.round(pd.Series(p).groupby(q).mean().values, 2), "came", np.round(E.reg.reset_index(drop=True).groupby(q).mean().values, 2)); return p


if __name__ == "__main__":
    if sys.argv[1] == "table": table()
    else:
        R = pd.read_parquet(T); P = R[R.t0 < "2024-01-01"]
        if sys.argv[1] == "practice": show(P); print(kinds(P).round(2).to_string()); rule(P[P.t0 < "2023-01-01"], P[P.t0 >= "2023-01-01"])
        if sys.argv[1] == "exam":
            E = R[(R.t0 >= "2025-01-01") & (R.t0 < "2025-07-01")]; show(E); k, e = kinds(P), E.groupby("kind").reg.agg(["size", "mean"]); j = k.join(e, rsuffix="_exam"); print(j.round(2).to_string()); n = max(1, round(len(k) / 4))
            sh = lambda names: E[E.kind.isin(names)].reg.mean(); print("best and worst quarter in practice, exam share:", round(sh(k.index[:n]), 3), round(sh(k.index[-n:]), 3), "order", round(j.reg.corr(j["mean"], method="spearman"), 2)); rule(P, E)
