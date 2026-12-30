"""F610: New York's facade deadline of February 21, 2027. Plan: research/facades/PLAN.md
python -m augur.facades practice | exam"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "facades"; OUT = Path(__file__).resolve().parents[1] / "research/facades"; SUB = dict(A="4569", B="078", C="123"); END = {"8A": 2017, "8B": 2018, "8C": 2019, "9A": 2022, "9B": 2023, "9C": 2024, "10A": 2027}


def load():
    d = pd.read_csv(D / "fisp_2026-12-30.csv", dtype=str, usecols=["tr6_no", "control_no", "filing_type", "cycle", "bin", "borough", "block", "submitted_on", "filing_date", "filing_status", "qewi_nys_lic_no", "exterior_wall_type_s_"]).dropna(subset=["cycle", "block"]); d["cycle"] = d.cycle.astype(int); d["sent"] = pd.to_datetime(d.submitted_on.fillna(d.filing_date)); d["control_no"] = d.control_no.str[-5:]; d["digit"] = d.block.str.strip().str[-1]; d["sub"] = d.digit.map({x: k for k, v in SUB.items() for x in v}); return d


def group(d, r):
    """buildings of the previous round in the blocks of window r; day = the December 30 before the deadline, dl = the deadline"""
    c, k = int(r[:-1]), r[-1]; dl = pd.Timestamp(END[r], 2, 21); day = pd.Timestamp(END[r] - 1, 12, 30); a = d[(d.cycle == c - 1) & (d["sub"] == k)]; g = a.groupby("control_no").agg(boro=("borough", "first"), bin=("bin", "first")); real = a[a.filing_type.ne("Auto-Generated")]; now = d[d.cycle == c]; f = now[now.filing_type.eq("Initial")].groupby("control_no").sent.min(); g["filed"] = f.reindex(g.index); g["nrf"] = g.index.isin(now[now.filing_type.eq("Auto-Generated")].control_no)
    prev = real[real.sent < day]; g["last"] = prev.groupby("control_no").sent.min().reindex(g.index); pdl = pd.Timestamp(dl.year - 5, 2, 21); g["latebefore"] = np.where(g["last"].isna(), 9999, (g["last"] - pdl).dt.days); p = prev[prev.filing_type.isin(["Initial", "Amended", "Subsequent"])].sort_values("sent").groupby("control_no").last(); g["result"] = p.filing_status.reindex(g.index).fillna("none"); g["eng"] = p.qewi_nys_lic_no.reindex(g.index); g["wall"] = p.exterior_wall_type_s_.reindex(g.index).fillna("?").str[:25]
    return g, day, dl


def counts(d, r):
    g, day, dl = group(d, r); left = g[~(g.filed <= day)]; ok = left.filed <= dl; J = dict(buildings=len(g), filed_by_dec30=int((g.filed <= day).sum()), share=round(100 * (g.filed <= day).mean(), 1), left=len(left))
    if dl < pd.Timestamp("2026-12-30"): J.update(in_time_after=int(ok.sum()), missed=int((~ok).sum()), missed_share_of_left=round(100 * (~ok).mean(), 1), missed_share_of_all=round(100 * (~ok).sum() / len(g), 1), later_within_year=int(((left.filed > dl) & (left.filed <= dl + pd.Timedelta(days=365))).sum()), no_trace=int((left.filed.isna() & ~left.nrf).sum())); m = left.latebefore > 0; J["missed again / first time"] = [round(100 * (~ok)[m].mean(), 1), int(m.sum()), round(100 * (~ok)[~m].mean(), 1), int((~m).sum())]
    return J


FEAT = ["late", "gap", "result", "boro", "nrfbefore", "prevlate2", "share", "wall"]


def table(d, r):
    """what was known on December 30 about each building that had not filed, and y = it missed the deadline"""
    g, day, dl = group(d, r); share = (g.filed <= day).mean(); x = g[~(g.filed <= day)].copy(); x["late"] = np.where(x.latebefore == 9999, "never", np.where(x.latebefore > 0, "late", "in time")); x["gap"] = x.latebefore.clip(-730, 1500).where(x.latebefore != 9999, 1600); x["share"] = share
    c = int(r[:-1]); a = d[(d.cycle == c - 2) & d.filing_type.eq("Initial")].groupby("control_no").sent.min().reindex(x.index); lim = pd.Timestamp(dl.year - 10, 2, 21); x["prevlate2"] = np.where(a.isna(), "none", np.where(a > lim, "late", "in time")); x["nrfbefore"] = x.index.isin(d[(d.cycle == c - 1) & d.filing_type.eq("Auto-Generated") & ~(d.sent >= day)].control_no).astype(int)
    if dl < pd.Timestamp("2026-12-30"): x["y"] = (~(x.filed <= dl)).astype(int)
    return x


def fit(X):
    from sklearn.pipeline import make_pipeline; from sklearn.compose import make_column_transformer; from sklearn.preprocessing import OneHotEncoder; from sklearn.ensemble import HistGradientBoostingClassifier as H
    cat = ["late", "result", "boro", "prevlate2", "wall"]; m = make_pipeline(make_column_transformer((OneHotEncoder(handle_unknown="ignore", min_frequency=40, sparse_output=False), cat), remainder="passthrough"), H(max_depth=4, learning_rate=.05, max_iter=120, min_samples_leaf=60, random_state=0)); F = [f for f in FEAT if f != "share"]; m.fit(X[F], X.y); return lambda Z: m.predict_proba(Z[F])[:, 1]


def judge(p, x, hand):
    from sklearn.metrics import roc_auc_score as A; o = np.argsort(-p, kind="stable"); n = len(x) // 5; y = x.y.values; return dict(n=len(x), said=int(p.sum()), missed=int(y.sum()), auc=round(A(y, p), 3), hand_auc=round(A(y, hand), 3), top_fifth=round(100 * y[o[:n]].mean(), 1), low_fifth=round(100 * y[o[-n:]].mean(), 1), average=round(100 * y.mean(), 1), top_fifth_hand=round(100 * y[np.argsort(-hand, kind="stable")[:n]].mean(), 1))


HAND = {"in time": 0, "late": 1, "never": 2}


def model(d, train, test):
    X = pd.concat([table(d, r) for r in train]); f = fit(X); return {r: judge(f(t), t, t.late.map(HAND).values + 0.0) for r in test for t in [table(d, r)]}


if __name__ == "__main__":
    d = load(); print("window letter agrees with the report number:", round((d.tr6_no.str.extract(r"-\d+([ABC])-")[0] == d["sub"])[d.tr6_no.str.contains(r"-\d+[ABC]-", na=False)].mean(), 4))
    if sys.argv[1] == "practice": P = ["8A", "8B", "8C", "9A"]; [print("without", r, model(d, [q for q in P if q != r], [r])) for r in P]; f = fit(pd.concat([table(d, r) for r in P])); [print("SAID for", r, "not filed", len(t), "will miss", int(f(t).sum())) for r in ("9B", "9C", "10A") for t in [table(d, r)]]
    else: M = model(d, ["8A", "8B", "8C", "9A"], ["9B", "9C"]); print(json.dumps(M)); (OUT / "exam.json").write_text(json.dumps({"exam": M, "rounds": {r: counts(d, r) for r in END}, "sealed for February 21, 2027": {"will miss": 2292, "range": [1900, 2680], "not filed by December 30, 2026": 4381}}, indent=1, default=float))
    for r in (["8A", "8B", "8C", "9A"] if sys.argv[1] == "practice" else ["9B", "9C"]): print(r, json.dumps(counts(d, r)))
