"""F699: how fast California's school bond money is spent, and which district spends next. Plan: research/bondspend/PLAN.md
python -m augur.bondspend practice | exam | curve | seal"""
import sys, json, hashlib, datetime
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from augur import oldbonds as O
X = ["age", "lbal", "done", "lastshare", "lsize", "others", "first"]; OUT = O.D + "bondspend/"


def panel():
    a, g = O.table(); a = a[a["Issuer Group"].isin(["K-12 School Districts", "Community College Districts"]) & (a["Debt Type"] == "General Obligation Bond") & (a.pstart > 0)]
    s = g[~g.hold].groupby(["CDIACNumber", "ADTRReportingYearEnd"]).agg(spent=("spent", "sum"), prior=("prior", "sum")).reset_index(); a = a.merge(s, on=["CDIACNumber", "ADTRReportingYearEnd"]).rename(columns={"ADTRReportingYearEnd": "y", "CDIACNumber": "id"})
    a["d"] = a.Issuer.str.replace(r"\s*\(.*", "", regex=True).str.replace(r"\s+", " ", regex=True).str.strip(); a = a[["id", "y", "d", "Issuer Group", "close", "age", "project", "pstart", "spent", "prior"]].copy()
    a["open"] = a.project + a.spent; n = a[["id", "y", "spent", "project"]].assign(y=a.y - 1).rename(columns={"spent": "next", "project": "nextleft"}); a = a.merge(n, on=["id", "y"], how="left")
    a["lbal"] = np.log10(a.project.clip(lower=1)); a["done"] = (1 - a.project / a.pstart).clip(0, 1); a["lastshare"] = (a.spent / a.open.where(a.open > 0)).clip(0, 1).fillna(0); a["lsize"] = np.log10(a.pstart); a["first"] = (a.age < 1).astype(int)
    a["others"] = np.log10((a.groupby(["d", "y"]).project.transform("sum") - a.project).clip(lower=1)); a["share"] = (a.next / a.project.where(a.project > 0)).clip(0, 1); return a[a.project > 1e5]


def fit(tr, te):
    m = HistGradientBoostingRegressor(max_iter=200, max_depth=3, learning_rate=.05, random_state=0).fit(tr[X], tr.share, sample_weight=np.sqrt(tr.project)); te = te.copy(); te["model"] = m.predict(te[X]).clip(0, 1) * te.project
    b = tr.assign(b=tr.age.clip(0, 7).astype(int)); w = b.groupby("b").next.sum() / b.groupby("b").project.sum(); te["byage"] = te.age.clip(0, 7).astype(int).map(w) * te.project
    te["again"] = np.where(te["first"] == 1, te.byage, np.minimum(te.spent, te.project)); return te, w


def judge(t, lo=None, hi=None):
    q = t.groupby("d")[["project", "next", "model", "byage", "again"]].sum(); T = q.next.sum(); print("loans", len(t), "districts", len(q), f"on hand ${q.project.sum() / 1e9:.2f} billion, spent ${T / 1e9:.2f} billion")
    for c in ["model", "byage", "again"]: print(c, "total", f"${q[c].sum() / 1e9:.2f} billion ({q[c].sum() / T - 1:+.1%})", "miss per district", f"${(q[c] - q.next).abs().mean() / 1e6:.2f} million", "top 50 right", len(set(q[c].nlargest(50).index) & set(q.next.nlargest(50).index)))
    return q


def bands(q):
    """80% range for a district: what the truth was as a share of the money on hand, minus the forecast share, by size of the balance."""
    e = (q.next - q.model) / q.project; b = pd.cut(q.project, [0, 5e6, 2e7, 6e7, 1e12], labels=False); return {int(k): (float(v.quantile(.1)), float(v.quantile(.9))) for k, v in e.groupby(b)}


def use(q, B):
    b = pd.cut(q.project, [0, 5e6, 2e7, 6e7, 1e12], labels=False).astype(int); q["lo"] = (q.model + b.map(lambda k: B[k][0]) * q.project).clip(lower=0); q["hi"] = np.minimum(q.model + b.map(lambda k: B[k][1]) * q.project, q.project); return q


def split(p, year):
    k = p[p.share.notna()]; return fit(k[k.y < year - 1], k[k.y == year - 1])


def practice():
    p = panel(); p = p[p.y < 2024]; print("reports missing a year later, 2023 to 2024:", round(p[p.y == 2023].next.isna().mean(), 3)); t, w = split(p, 2024); print("share spent in the next year by age", w.round(2).to_dict()); q = judge(t); print(bands(q))
    for y in (2021, 2022, 2023): print("--", y); judge(split(p, y)[0])


def exam():
    p = panel(); B = bands(judge(split(p[p.y < 2024], 2024)[0])); print("== exam"); print("reports missing a year later:", round(p[p.y == 2024].next.isna().mean(), 3)); t, w = split(p, 2025); q = use(judge(t), B); print("range holds", round(q.next.between(q.lo, q.hi).mean(), 3)); return q


def seal():
    """Forecast for report year 2025-26 (July 2025 to June 2026), due January 31, 2027. Written once."""
    import os; p = panel(); k = p[p.share.notna()]; t, _ = fit(k, p[p.y == 2025]); B = bands(pd.concat([t2.groupby("d")[["project", "next", "model"]].sum() for t2 in (split(p, 2024)[0], split(p, 2025)[0])])); q = use(t.groupby("d")[["project", "model"]].sum(), B)
    q["loans"] = t.groupby("d").size(); q["group"] = t.groupby("d")["Issuer Group"].first(); q = q.sort_values("model", ascending=False).round(0); err = []
    for y in (2021, 2022, 2023, 2024, 2025): u = split(p, y)[0]; err.append(float(u.next.sum() / u.model.sum()))
    T = float(q.model.sum()); d = dict(study="F699", sealed=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), what="project money of general obligation bonds of California K-12 and community college districts spent July 2025 to June 2026, out of the balance reported for June 30, 2025", total=T, total_low=T * min(err), total_high=T * max(err), past_truth_over_forecast=[round(e, 3) for e in err], on_hand=float(q.project.sum()), districts=q.reset_index().to_dict("records"))
    os.makedirs(OUT, exist_ok=True); f = OUT + "sealed_F699_2026.json"; assert not os.path.exists(f), "already sealed"; x = json.dumps(d, indent=0); open(f, "w", encoding="utf8", newline="\n").write(x); os.makedirs("public_repo/live/bondspend", exist_ok=True); open("public_repo/live/bondspend/2026.json", "w", encoding="utf8", newline="\n").write(x)
    print("sha256", hashlib.sha256(x.encode()).hexdigest()); print(f"on hand ${d['on_hand'] / 1e9:.2f} billion, forecast ${T / 1e9:.2f} billion ({d['total_low'] / 1e9:.1f} to {d['total_high'] / 1e9:.1f})", len(q), "districts"); print((q.head(25)[["project", "model", "lo", "hi"]] / 1e6).round(0).to_string())


if __name__ == "__main__": {"practice": practice, "exam": exam, "seal": seal}[sys.argv[1]]()
