"""F457: late 401(k) deposits and what follows. python -m augur.latedeposit get | practice | exam"""
import sys, zipfile, io
import numpy as np, pandas as pd
from pathlib import Path
from .paths import DATA
D = DATA / "form5500"; O = DATA / "latedeposit"
SF = dict(SF_SPONS_EIN="ein", SF_PLAN_NUM="pn", SF_PLAN_YEAR_BEGIN_DATE="b", SF_TAX_PRD="e", SF_PLAN_ENTITY_CD="ent",
  SF_FINAL_FILING_IND="final", SF_SPONS_US_STATE="st", SF_BUSINESS_CODE="naics", SF_TOT_ACT_PARTCP_BOY_CNT="a0",
  SF_TOT_ACT_PARTCP_EOY_CNT="a1", SF_NET_ASSETS_EOY_AMT="assets", SF_PARTICIP_CONTRIB_INCOME_AMT="own",
  SF_TYPE_PENSION_BNFT_CODE="codes", SF_FAIL_TRANSMIT_CONTRIB_IND="lateq", SF_FAIL_TRANSMIT_CONTRIB_AMT="late",
  SF_RES_TERM_PLAN_ADPT_IND="term", DATE_RECEIVED="got", ACK_ID="ack")
BIG = dict(SPONS_DFE_EIN="ein", SPONS_DFE_PN="pn", FORM_PLAN_YEAR_BEGIN_DATE="b", FORM_TAX_PRD="e", FINAL_FILING_IND="final",
  TOT_ACTIVE_PARTCP_CNT="a1", TYPE_PENSION_BNFT_CODE="codes", DATE_RECEIVED="got", ACK_ID="ack")

def read(name, cols):
    z = zipfile.ZipFile(D / f"{name}.zip"); n = [i for i in z.namelist() if i.lower().endswith(".csv")][0]
    out = []
    for c in pd.read_csv(z.open(n), usecols=lambda k: k in cols, dtype=str, encoding="latin-1", chunksize=100000):
        c = c.rename(columns=cols); c = c[c.codes.fillna("").str.contains("2J")]; out.append(c)
    d = pd.concat(out, ignore_index=True)
    miss = set(cols.values()) - set(d.columns)
    assert not miss, miss
    return d

def get():
    O.mkdir(exist_ok=True); s = []; b = []
    for y in range(2021, 2026):
        x = read(f"F_5500_SF_{y}", SF); x["big"] = 0; s.append(x)
        w = read(f"F_5500_{y}", BIG); w["big"] = 1; b.append(w); print(y, len(x), len(w), flush=True)
    d = pd.concat(s + b, ignore_index=True)
    for c in ("a0", "a1", "assets", "own", "late"): d[c] = pd.to_numeric(d[c], errors="coerce")
    d["e"] = pd.to_datetime(d.e, errors="coerce"); d["b"] = pd.to_datetime(d.b, errors="coerce"); d["got"] = pd.to_datetime(d.got, errors="coerce")
    d["y"] = d.b.dt.year                                   # plan year = the year the period begins
    d["id"] = d.ein.str.zfill(9) + "-" + d.pn.str.zfill(3)
    d = d[d.id.notna() & d.y.between(2021, 2025)].sort_values(["id", "y", "e", "got", "ack"]).drop_duplicates(["id", "y"], keep="last")
    d.to_parquet(O / "plans.parquet"); print(len(d), d.groupby(["y", "big"]).size().to_dict())

def table(t):
    d = pd.read_parquet(O / "plans.parquet"); k = d[d.y == t].set_index("id")
    q = k[(k.big == 0) & (k.a1 >= 10) & (k.own > 0) & (k.final != "1") & (k.ent == "1")].copy()
    q["is_late"] = (q.lateq == "1") & (q.late > 0); q["heavy"] = q.is_late & (q.late >= .25 * q.own)
    n1, n2 = (d[d.y == t + i].set_index("id") for i in (1, 2))
    end = pd.Series(False, index=q.index); 
    for n in (n1, n2):
        r = n.reindex(q.index); end |= (r.final == "1") | (r.term == "1") | (r.a1 == 0)
    a2 = n2.a1.reindex(q.index); seen = pd.Series(q.index.isin(n2.index), index=q.index)
    q["ended"] = end; q["halved"] = ~end & (a2 <= .5 * q.a1); q["gone"] = ~end & ~seen
    q["bad"] = q.ended | q.halved
    q["again"] = ((n1.lateq == "1") & (n1.late > 0)).reindex(q.index)
    ch = q.a1 / q.a0.where(q.a0 > 0) - 1
    q["ch"] = pd.cut(ch, [-9, -.2, -.05, .05, 1e9], labels=["down20", "down5", "same", "up"]).astype(str)
    q["size"] = pd.cut(q.a1, [9, 19, 49, 1e9], labels=["10", "20", "50"]).astype(str)
    q["ind"] = q.naics.fillna("00").str[:2]; q["ph"] = pd.qcut(q.assets / q.a1, 3, labels=False)
    return q

def compare(q, flag="is_late", y="bad", boot=1000, seed=1):
    keys = ["size", "ind", "ch", "ph"]; q = q[~q.gone]; q = q.assign(cell=q.groupby(keys).ngroup())
    q = q[q.cell >= 0]; c0 = q[~q.is_late].groupby("cell")[y].agg(["sum", "count"]); l = q[q[flag]]
    l = l[l.cell.map(c0["count"]).fillna(0) >= 5]
    a = l[y].astype(float).values; e = l.cell.map(c0["sum"] / c0["count"]).values
    rng = np.random.default_rng(seed); i = rng.integers(0, len(a), (boot, len(a))); r = a[i].mean(1) / e[i].mean(1)
    return dict(n=len(a), late=round(100 * a.mean(), 2), equals=round(100 * e.mean(), 2), ratio=round(a.mean() / e.mean(), 2), lo=round(np.quantile(r, .025), 2), hi=round(np.quantile(r, .975), 2))

def report(t):
    q = table(t); print(f"== {t} -> {t+2}: {len(q)} plans, late {q.is_late.sum()} ({100*q.is_late.mean():.2f}%), heavy {q.heavy.sum()}, late money ${q.late[q.is_late].sum():,.0f}")
    print("raw: late", q[q.is_late][["ended", "halved", "gone", "again"]].mean().round(4).to_dict(), "\n     on time", q[~q.is_late][["ended", "halved", "gone", "again"]].mean().round(4).to_dict())
    for n, x, f, y in (("main", q, "is_late", "bad"), ("heavy", q, "heavy", "bad"), ("not shrinking", q[q.ch.isin(["same", "up"])], "is_late", "bad"),
                       ("ended only", q, "is_late", "ended"), ("halved only", q, "is_late", "halved")): print(n, compare(x, f, y))
    g = q.assign(bad=q.gone, gone=False); print("gone", compare(g))
    for k in ("size", "ch"): 
        for v in sorted(q[k].dropna().unique()): 
            try: print("  ", k, v, compare(q[q[k] == v]))
            except Exception as x: print("  ", k, v, "too few")
    return q
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "get": get()
    if a == "practice": report(2021); report(2022)
    if a == "exam": report(2023)
    if a == "claims":
        for t in (2022, 2023):
            q = table(t); d = pd.read_parquet(O / "plans.parquet"); p = d[d.y == t - 1].set_index("id").reindex(q.index)
            pl = (p.lateq == "1") & (p.late > 0); same = q.is_late & pl & (p.late == q.late); has = p.a1.notna()
            for n, m in (("new late money", q.is_late & has & ~same), ("same amount", same), ("heavy", q.heavy), ("all late", q.is_late)):
                r = compare(q.assign(flag=m), "flag"); print(t, n, {k: float(v) for k, v in r.items()})
            print(t, "late again", round(100 * q.again[q.is_late].mean(), 1), "of on time", round(100 * q.again[~q.is_late].mean(), 1))
    if a == "placebo":
        d = pd.read_parquet(O / "plans.parquet"); q = table(2023); k = {y: d[d.y == y].set_index("id").reindex(q.index) for y in (2021, 2022)}
        w = [((k[y].lateq == "1") & (k[y].late > 0)) for y in (2021, 2022)]
        ok = k[2021].a1.ge(10) & k[2022].a1.notna() & ~w[0] & ~w[1]; r = k[2022].a1 / k[2021].a1
        for n, m in (("late 2023", ok & q.is_late), ("on time", ok & ~q.is_late)): print(n, int(m.sum()), "halved or worse 2021-22: %.2f%%" % (100 * (r[m] <= .5).mean()), "fell over 20%%: %.2f%%" % (100 * (r[m] < .8).mean()), "median change %.1f%%" % (100 * (r[m].median() - 1)))
    if a == "same":
        d = pd.read_parquet(O / "plans.parquet"); d = d[(d.big == 0) & (d.ent == "1")]
        for c in ("late", "own", "assets", "a1"): d[c] = d[c].fillna(0)
        pv = {c: d.pivot(index="id", columns="y", values=c) for c in ("late", "own", "assets", "a1")}; yes = d.assign(v=(d.lateq == "1")).pivot(index="id", columns="y", values="v").fillna(False).astype(bool)
        st = d.sort_values("y").groupby("id").st.last(); L = pv["late"]
        for end in (2024, 2025):
            for n in (3, 4, 5):
                ys = [y for y in range(end - n + 1, end + 1)]
                if ys[0] < 2021: continue
                m = yes[ys].all(axis=1) & (L[end] >= 1000)
                for y in ys: m &= L[y] == L[end]
                i = m[m].index; ct = i[st.reindex(i) == "CT"]
                cop = sum(pv["own"].loc[i, y] == pv["own"].loc[i, end] for y in ys[:-1]).ge(n - 1) & (pv["own"].loc[i, end] > 0)
                print(f"to {end}, {n} years: {len(i):,} plans, ${L.loc[i, end].sum():,.0f}, workers {pv['a1'].loc[i, end].sum():,.0f}, own contributions also identical {int(cop.sum())}, none at all {int((pv['own'].loc[i, end] == 0).sum())} | CT {len(ct)} plans ${L.loc[ct, end].sum():,.0f}, workers {pv['a1'].loc[ct, end].sum():,.0f}")
