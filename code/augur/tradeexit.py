"""F717: which Connecticut trade contractors will stop soon? (plan research/tradeexit/PLAN.md).  python -m augur.tradeexit"""
import hashlib, json
import numpy as np, pandas as pd
F = "AUGUR_DATA/tradeexit/c.parquet"; T = {"ELC": "electrical", "PLM": "plumbing", "HTG": "heating and cooling"}; E = [-1, 5, 10, 15, 20, 25, 30, 35, 40, 200]; N = ["0-5", "5-10", "10-15", "15-20", "20-25", "25-30", "30-35", "35-40", "40+"]


def load():
    d = pd.read_parquet(F); d["i"] = pd.to_datetime(d.issuedate, errors="coerce"); d["e"] = pd.to_datetime(d.expirationdate, errors="coerce"); d["on"] = (d.active.astype(str) == "1") & ~(d.e < "2027-01-01")      # the register's "active" also marks retired and lapsed licenses whose date has passed (found by the second count G372)
    d = d[d.i.notna() & (d.e.notna() | d.on) & ~d.status.isin(["EXPIRED APPLICATION", "DENIED"])].copy()
    d["who"] = d.name.fillna("").str.upper().str.replace(r"[^A-Z ]", "", regex=True).str.split().map(lambda p: hashlib.sha256(" ".join(sorted(p)).encode()).hexdigest()[:16]); d["reset"] = d.i.between("1999-09-01", "1999-11-30"); return d


def people(d, s):
    """one row per person and trade with a contractor license in force on January 1 of year s: years held (longest), gone three years later (none left in force)"""
    a = pd.Timestamp(f"{s}-01-01"); z = pd.Timestamp(f"{s + 3}-01-01"); x = d[(d.i < a) & (d.on | (d.e >= a))].copy(); x["y"] = (a - x.i).dt.days / 365.25; x["keep"] = x.on | (x.e >= z)
    later = d[(d.i < z) & (d.on | (d.e >= z))]; has = set(zip(later.who, later.credentialtype)); g = x.groupby(["who", "credentialtype"]).agg(y=("y", "max"), reset=("reset", "max"), ct=("state", lambda q: (q == "CT").any())).reset_index()
    g["gone"] = [(w, k) not in has for w, k in zip(g.who, g.credentialtype)]; g["b"] = pd.cut(g.y, E, labels=N).astype(str); g.loc[g.reset, "b"] = "1999"; return g


def loss(p, y): p = np.clip(p, .001, .999); return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def main():
    d = load(); P = {s: people(d, s) for s in range(2018, 2024)}; tr = pd.concat([P[s] for s in (2018, 2019, 2020)]); te = P[2023]; tr, te = tr[tr.ct], te[te.ct]
    c = tr.groupby("b").gone.agg(["mean", "size"]); k = tr.groupby("credentialtype").gone.mean() / tr.gone.mean(); pr = lambda x: (x.b.map(c["mean"]) * x.credentialtype.map(k)).clip(.01, .9).values.astype(float); y = te.gone.values.astype(float); t = te.groupby("b").gone.agg(["mean", "size"])
    p = pr(te); base = np.full(len(te), tr.gone.mean()); rng = np.random.default_rng(1); dl = [(lambda i: loss(base[i], y[i]) - loss(p[i], y[i]))(rng.integers(0, len(y), len(y))) for _ in range(500)]; u = (pd.Series(p).rank().values[y == 1].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (1 - y).sum())
    o = d[(d.i < "2027-01-01") & d.on]; now = o.assign(y=(pd.Timestamp("2027-01-01") - o.i).dt.days / 365.25).groupby(["who", "credentialtype"]).agg(y=("y", "max"), reset=("reset", "max"), ct=("state", lambda q: (q == "CT").any())).reset_index(); now = now[now.ct].copy(); now["b"] = pd.cut(now.y, E, labels=N).astype(str); now.loc[now.reset, "b"] = "1999"; now["p"] = pr(now)
    first = d[d.state == "CT"].groupby(["who", "credentialtype"]).i.min(); new = first.dt.year.value_counts().reindex(range(2016, 2027)).to_dict()
    left = {}
    for s in range(2018, 2026): a, b = [d[(d.i < f"{q}-01-01") & (d.on | (d.e >= f"{q}-01-01")) & (d.state == "CT")] for q in (s, s + 1)]; A, B = [set(zip(q.who, q.credentialtype)) for q in (a, b)]; left[s] = (len(A), len(A - B), len(B - A))
    O = dict(learn=c.round(3).reindex(N + ["1999"]).to_dict("index"), test=t.round(3).reindex(N + ["1999"]).to_dict("index"), loss_rule=round(loss(p, y), 4), loss_same=round(loss(base, y), 4), better_low=round(float(np.quantile(dl, .025)), 4), auc=round(float(u), 3), test_expected=round(float(p.sum())), test_gone=int(y.sum()), now=len(now), now_by_trade=now.credentialtype.value_counts().to_dict(), now_30plus=round(float(((now.y >= 30) | now.reset).mean()), 3), now_years=now.b.value_counts().reindex(N + ["1999"]).to_dict(), exits_next3=round(float(now.p.sum())), new_by_year=new, count_left_new=left)
    json.dump(O, open("research/tradeexit/result.json", "w"), indent=1, default=str); print(json.dumps(O, indent=None, default=str)); return d, now


if __name__ == "__main__": main()
