"""Federal cleaning, trash, guard, grounds and snow contracts that run out: does the work come up again, and who gets it? (F442, second test)
python -m augur.siteagain table | practice | exam      rules: research/rebid/PLAN.md, "Practice result and a new, narrower test" """
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from augur.rebid import D, SITE, firm
T = pd.Timedelta


def table():
    R = {}
    for f in Path(D + "site").glob("*.json"):
        for x in json.loads(f.read_text()):
            w = x["Primary Place of Performance"] or {}
            R[x["generated_internal_id"]] = dict(gid=x["generated_internal_id"], piid=x["Award ID"], name=x["Recipient Name"], firm=firm(x["Recipient Name"]), start=x["Start Date"], end=x["End Date"], money=x["Award Amount"], what=x["Description"], agency=x["Awarding Agency"], sub=x["Awarding Sub Agency"], psc=(x["PSC"] or {}).get("code"), st=w.get("state_code"), county=w.get("county_name"), city=w.get("city_name"), zip=w.get("zip5"), kind=x["Contract Award Type"])
    d = pd.DataFrame(list(R.values())); d["start"], d["end"] = pd.to_datetime(d.start, errors="coerce"), pd.to_datetime(d.end, errors="coerce"); d["money"] = pd.to_numeric(d.money, errors="coerce")
    d.to_parquet(D + "site.parquet"); print(len(d), d.psc.value_counts().to_dict(), "no zip", d.zip.isna().mean().round(3)); return d


def jobs(lo, hi):
    d = pd.read_parquet(D + "site.parquet"); d = d[d.start.notna() & d.end.notna() & (d.end > d.start) & (d.money > 10000) & d.psc.isin(SITE)].copy()
    d["key"] = d.psc + "|" + d["sub"].fillna("") + "|" + d.zip.fillna(d.st.fillna("") + d.city.fillna("")); d["yr"] = d.money / np.maximum((d.end - d.start).dt.days / 365.25, .25)
    by = {k: list(zip(g.start, g.firm, g.piid, g.yr)) for k, g in d.groupby("key")}; last = d.start.max()
    j = d[((d.end - d.start).dt.days >= 270) & (d.end >= lo) & (d.end < hi)].copy()
    def look(r, c): e = r.end + T(days=c); return [f == r.firm for s, f, p, y in by[r.key] if p != r.piid and e - T(days=60) <= s <= e + T(days=120) and r.yr / 4 <= y <= r.yr * 4]
    L = [look(r, 0) for r in j.itertuples()]; j["again"] = [len(x) > 0 for x in L]; j["kept"] = [any(x) for x in L]
    j["c0"] = [len(look(r, -365)) > 0 for r in j.itertuples()]; j["c1"] = [float(len(look(r, 365)) > 0) if r.end + T(days=365) <= pd.Timestamp("2025-12-31") else np.nan for r in j.itertuples()]; j["control"] = j[["c0", "c1"]].astype(float).mean(axis=1)
    j["before"] = [sum(f == r.firm and s < r.start for s, f, p, y in by[r.key]) for r in j.itertuples()]; return j


def cells(d):
    return pd.DataFrame(dict(kind=d.psc, size=pd.cut(d.yr, [0, 25e3, 1e5, 5e5, 1e13], labels=["under 25k", "25-100k", "100-500k", "over 500k"]).astype(str), old=pd.cut(d.before, [-1, 0, 1, 1e6], labels=["none", "one", "two or more"]).astype(str), term=pd.cut((d.end - d.start).dt.days / 365.25, [0, 1.2, 3.2, 99], labels=["to 1.2 years", "to 3.2", "longer"]).astype(str)), index=d.index)


def fit(tr, te, y, k=40):
    lo = lambda p: np.log(p / (1 - p)); m = tr[y].mean(); A, B = cells(tr), cells(te); W = {c: {} for c in A}; base = pd.Series(lo(m), tr.index)
    for _ in range(30):   # additive on the logit scale, fitted cell by cell, small cells pulled to the mean
        for c in A:
            s = base + sum(A[q].map(W[q]).fillna(0).astype(float) for q in A if q != c)
            for v, i in A.groupby(c).groups.items():
                w = W[c].get(v, 0.0); p = 1 / (1 + np.exp(-(s[i] + w))); g = (tr[y][i] - p).sum() - w * k * m * (1 - m); h = (p * (1 - p)).sum() + k * m * (1 - m); W[c][v] = w + g / h
    return 1 / (1 + np.exp(-(pd.Series(lo(m), te.index) + sum(B[c].map(W[c]).fillna(0).astype(float) for c in B)))), m, W


def report(tr, te, name):
    out = dict(name=name, jobs=len(te), again=float(te.again.mean()), control=float(te.control.mean())); rng = np.random.default_rng(5)
    u = te.assign(x=te.again - te.control).groupby("key").x.agg(["sum", "size"]).values; bs = [(lambda i: u[i, 0].sum() / u[i, 1].sum())(rng.integers(0, len(u), len(u))) for _ in range(1000)]; out["lift_interval"] = [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))]
    print(f"\n== {name}: {len(te)} jobs; again {out['again']:.3f}, control {out['control']:.3f}, lift {out['again'] - out['control']:+.3f} ({out['lift_interval'][0]:+.3f} to {out['lift_interval'][1]:+.3f}); old firm kept {te[te.again].kept.mean():.3f}")
    C = cells(te); K = te.again
    for c in C:
        t = pd.DataFrame(dict(n=te.groupby(C[c]).size(), again=te.groupby(C[c]).again.mean(), control=te.groupby(C[c]).control.mean(), n_again=te[K].groupby(C[c][K]).size(), kept=te[K].groupby(C[c][K]).kept.mean())).round(3); print(t.to_string()); out[c] = t.to_dict("index")
    for y, a, b in (("again", tr, te), ("kept", tr[tr.again], te[te.again])):
        p, m, W = fit(a, b, y); br, b0 = ((p - b[y]) ** 2).mean(), ((m - b[y]) ** 2).mean(); u = b[["key"]].assign(d=(m - b[y]) ** 2 - (p - b[y]) ** 2).groupby("key").d.agg(["sum", "size"]).values
        bs = [(lambda i: u[i, 0].sum() / u[i, 1].sum())(rng.integers(0, len(u), len(u))) for _ in range(1000)]; out[y + "_brier"] = dict(table=float(br), one=float(b0), gain=float(1 - br / b0), interval=[float(np.quantile(bs, .025) / b0), float(np.quantile(bs, .975) / b0)])
        print(f"   {y}: Brier table {br:.4f}, one number {b0:.4f}, gain {1 - br / b0:+.1%} ({np.quantile(bs, .025) / b0:+.1%} to {np.quantile(bs, .975) / b0:+.1%})"); q = pd.qcut(p, 5, duplicates="drop"); print(pd.DataFrame(dict(said=p, was=b[y])).groupby(q, observed=True).agg(said=("said", "mean"), was=("was", "mean"), n=("was", "size")).round(3).to_string())
    return out


def practice(): a = jobs("2018-10-01", "2022-10-01"); m = pd.Timestamp("2021-01-01"); return report(a[a.end < m], a[a.end >= m], "practice, ends 2021-01 to 2022-09")


def exam():
    f = Path("research/rebid/site_exam.json"); assert not f.exists(), "the exam was opened already"
    f.write_text(json.dumps(report(jobs("2018-10-01", "2022-10-01"), jobs("2022-10-01", "2026-04-01"), "EXAM, ends 2022-10 to 2026-03"), indent=1, default=str))


if __name__ == "__main__": dict(table=table, practice=practice, exam=exam)[sys.argv[1]]()
