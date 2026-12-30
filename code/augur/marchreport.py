"""F611: which Connecticut LLCs miss the yearly report on March 31? Plan: research/marchreport/PLAN.md
python -m augur.marchreport practice | exam"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
W = "AUGUR_DATA/closingsigns/"; D = DATA / "marchreport"; OUT = Path(__file__).resolve().parents[1] / "research/marchreport"; T = pd.Timestamp
ENDS = {"Certificate of Dissolution", "Certificate of Dissolution/Revocation", "Certificate of Cancellation", "Cancellation of Registration", "Statement of Withdrawal Registration", "Certificate of Withdrawal", "Certificate of Merger", "Statement of Dissolution"}; BACK = {"Certificate of Reinstatement"}


KEEP = ENDS | BACK | {"Annual Report", "Notice of Intent to Dissolve/Revoke"}


def load():
    """small: companies as numbers, only the filings needed"""
    import pyarrow.dataset as ds; L = pd.read_parquet(W + "reg.parquet", columns=["id", "status", "business_type", "date_registration", "billingstate", "business_name_in_state_country"]); L = L[L.business_type.eq("LLC")].set_index("id"); L["reg"] = pd.to_datetime(L.date_registration.str[:10], errors="coerce")
    F = ds.dataset(W + "llc.parquet").to_table(columns=["account", "filing_type", "d"]).to_pandas(); F = F[F.filing_type.isin(KEEP)]; F["account"] = L.index.get_indexer(F.account).astype("int32"); F = F[F.account >= 0]; F["ft"] = F.filing_type.cat.remove_unused_categories(); L = L.reset_index(); return F[["account", "ft", "d"]], L


def cached(Y):
    f = D / f"t{Y}.parquet"
    if not f.exists(): F, L = load(); [table(F, L, y).drop(columns=["date_registration", "business_type"]).to_parquet(D / f"t{y}.parquet") for y in range(2022, 2028)]
    return pd.read_parquet(f)


def table(F, L, Y):
    """one row per LLC open on December 31 of Y-1; miss = no yearly report from January 1 to March 31 of Y"""
    day = T(Y, 1, 1); ev = F[F.ft.isin(ENDS | BACK)]; past = ev[ev.d < day].sort_values("d").groupby("account").ft.last(); closed = set(past.index[past.isin(ENDS)]); ever = set(ev.account); dead = set(L.index[L.status.ne("Active")]) - ever
    x = L[(L.reg < day)].copy(); x = x[~x.index.isin(closed) & ~x.index.isin(dead)]; R = F[F.ft.eq("Annual Report")]
    for k in (1, 2, 3): r = R[(R.d >= T(Y - k, 1, 1)) & (R.d < T(Y - k, 4, 1))]; a = r.groupby("account").d.min().dt.dayofyear; x[f"m{k}"] = a.reindex(x.index).fillna(0); r = R[(R.d >= T(Y - k, 4, 1)) & (R.d < T(Y - k + 1, 1, 1))]; x[f"l{k}"] = x.index.isin(r.account).astype(int)
    p = R[R.d < day].groupby("account").d; x["n"] = p.size().reindex(x.index).fillna(0); x["since"] = (day - p.max().reindex(x.index)).dt.days.fillna(9999); x["age"] = (day - x.reg).dt.days / 365.25; x["foreign"] = x.business_name_in_state_country.notna().astype(int); x["ct"] = x.billingstate.fillna("CT").eq("CT").astype(int); x["warned"] = x.index.isin(F[F.ft.eq("Notice of Intent to Dissolve/Revoke") & (F.d < day) & (F.d >= T(Y - 1, 1, 1))].account).astype(int)
    if day < T(2026, 12, 30): x["miss"] = (~x.index.isin(R[(R.d >= day) & (R.d < T(Y, 4, 1))].account)).astype(int); x["late"] = x.index.isin(R[(R.d >= T(Y, 4, 1)) & (R.d < T(Y + 1, 1, 1))].account).astype(int)
    return x


def counts(x):
    new = x.age < 1; k = ~new & (x.m1 > 0); m = ~new & (x.m1 == 0); q = lambda z: [int(z.sum()), round(100 * x.miss[z].mean(), 1)]
    return {"open": len(x), "missed": int(x.miss.sum()), "share": round(100 * x.miss.mean(), 1), "first March": q(new), "older": q(~new), "kept last March": q(k), "missed last March": q(m), "filed later that year": int((x.miss.eq(1) & x.late.eq(1)).sum()), "nothing for 2 years or never": q(x.since > 730), "without these": q(x.since <= 730), "Connecticut's own": q(x.foreign.eq(0))}


FEAT = ["m1", "m2", "m3", "l1", "l2", "l3", "n", "since", "age", "foreign", "ct", "warned"]


def fit(X):
    from sklearn.ensemble import HistGradientBoostingClassifier as H; m = H(max_iter=200, learning_rate=.06, max_leaf_nodes=24, min_samples_leaf=300, random_state=0, early_stopping=False); m.fit(X[FEAT], X.miss); return lambda Z: m.predict_proba(Z[FEAT])[:, 1]


def judge(p, x):
    """live companies only (a report in the last two years, or new): where a list is worth something"""
    from sklearn.metrics import roc_auc_score as A; J = {}
    for n, z in (("all", x.miss.notna()), ("live", (x.since <= 730) | (x.age < 1)), ("kept last March", x.m1 > 0), ("first March", x.age < 1)):
        q, y, h = p[z.values], x.miss[z].values, np.where(x.m1[z] > 0, x.m1[z] / 1000, 1); k = len(y) // 10; o = np.argsort(-q, kind="stable"); r = np.argsort(-h, kind="stable"); J[n] = dict(n=len(y), said=int(q.sum()), missed=int(y.sum()), auc=round(A(y, q), 3), hand_auc=round(A(y, h), 3), top_tenth=round(100 * y[o[:k]].mean(), 1), hand_top_tenth=round(100 * y[r[:k]].mean(), 1), low_tenth=round(100 * y[o[-k:]].mean(), 1), average=round(100 * y.mean(), 1))
    return J


if __name__ == "__main__":
    if sys.argv[1] == "model":
        X = {Y: cached(Y) for Y in (2023, 2024, 2025)}; print("practice 2024 from 2023", json.dumps(judge(fit(X[2023])(X[2024]), X[2024]))); print("practice 2025 from 2023, 2024", json.dumps(judge(fit(pd.concat([X[2023], X[2024]]))(X[2025]), X[2025]))); sys.exit()
    if sys.argv[1] == "exam": X = pd.concat([cached(Y) for Y in (2023, 2024, 2025)]); x = cached(2026); J = {"who": judge(fit(X)(x), x), "counts": counts(x)}; print(json.dumps(J)); (OUT / "exam.json").write_text(json.dumps(J, indent=1)); sys.exit()
    for Y in ((2022, 2023, 2024, 2025) if sys.argv[1] == "practice" else (2026,)): print(Y, json.dumps(counts(cached(Y))), flush=True)
