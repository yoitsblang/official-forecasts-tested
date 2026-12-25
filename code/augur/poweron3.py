"""F319, after the second count: how many CUSTOMERS are back at a given time? The number of customers of an outage falls while sections are switched back on,
and customers are handed on to other outage numbers (a new one, or one that swallows several). python -m augur.poweron3 exam|practice"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from .poweron import D, main

B = 1 << 33


class People:
    def __init__(s, x):
        x = x.sort_values(["id", "seen"]).reset_index(drop=True); s.code, s.ids = pd.factorize(x.id); s.key = s.code * B + x.seen.values.astype(np.int64); nx = x.next.fillna(x["last"]).values.astype(float); s.till = np.where(x.end.values == 1, nx, (x["last"].values + nx) / 2); s.till = np.where(x.end.values == 2, np.inf, s.till)
        s.cust = x.cust.fillna(1).clip(lower=1).values; s.x = x; s.pos = {i: k for k, i in enumerate(s.ids)}

    def out(s, c, t):
        """customers without power under number c at time t"""
        p = np.searchsorted(s.key, c.astype(np.int64) * B + t.astype(np.int64), "right") - 1; ok = (p >= 0) & (s.code[np.maximum(p, 0)] == c) & (t < s.till[np.maximum(p, 0)]); return np.where(ok, s.cust[np.maximum(p, 0)], 0.)

    def heirs(s):
        """who takes over when a number leaves the list at copy T: a number that appears between two copies before and one after, at most 300 m away or at most 3 km with the same start (2 minutes); or one within 3 km that gains at least as many customers in that copy"""
        x = s.x; gone = x[x.end == 0].copy(); gone["c"] = s.code[gone.index]; born = x.groupby(s.code).head(1); born = born.assign(c=s.code[born.index]); prev = np.r_[False, s.code[1:] == s.code[:-1]]; gain = np.where(prev, s.cust - np.r_[0, s.cust[:-1]], 0); g = x[(gain > 0)].assign(gain=gain[gain > 0], c=s.code[np.flatnonzero(gain > 0)]); T = np.sort(x.seen.unique()); E = []
        bt = {t: (q.c.values, q.lat.values, q.lon.values, q.start.values) for t, q in born.groupby("seen")}; gt = {t: (q.c.values, q.lat.values, q.lon.values, q.gain.values) for t, q in g.groupby("seen")}
        for t, q in gone.groupby("next"):
            i = np.searchsorted(T, t); near = [u for u in T[max(0, i - 2):i + 2] if abs(u - t) <= 3600]; c, la, lo, st, cu = q.c.values, q.lat.values, q.lon.values, q.start.values, q.cust.fillna(1).clip(lower=1).values
            for u in near:
                if u in bt: a, A, O, S = bt[u]; d = np.hypot((la[:, None] - A) * 111, (lo[:, None] - O) * 88); m = ((d <= .3) | ((d <= 3) & (np.abs(st[:, None] - S) <= 120))) & (c[:, None] != a); E += [(c[r], a[k], 0) for r, k in np.argwhere(m)]
            if t in gt: a, A, O, G = gt[t]; d = np.hypot((la[:, None] - A) * 111, (lo[:, None] - O) * 88); m = (d <= 3) & (G >= cu[:, None]) & (c[:, None] != a); E += [(c[r], a[np.where(m[r], d[r], 9).argmin()], 1) for r in np.flatnonzero(m.any(1))]
        return pd.DataFrame(E, columns=["a", "b", "swallowed"]).drop_duplicates(["a", "b"])

    def splits(s):
        """customers moved off a number that stays on the list: its count falls and, in the same copy (or one before or after), a number is born within 300 m, or within 3 km with the same start, or one within 3 km gains"""
        x = s.x; prev = np.r_[False, s.code[1:] == s.code[:-1]]; ch = np.where(prev, s.cust - np.r_[0, s.cust[:-1]], 0); L = x[ch < 0].assign(c=s.code[ch < 0], loss=-ch[ch < 0]); G = x[ch > 0].assign(c=s.code[ch > 0], got=ch[ch > 0], born=False); N = x[~prev].assign(c=s.code[~prev], got=s.cust[~prev], born=True); A = {t: (q.c.values, q.lat.values, q.lon.values, q.start.values, q.got.values, q.born.values) for t, q in pd.concat([G, N]).groupby("seen")}; T = np.sort(x.seen.unique()); E, moved, lost = [], 0., 0.
        for t, q in L.groupby("seen"):
            i = np.searchsorted(T, t); lost += q.loss.sum(); left = q.loss.values.astype(float).copy()
            for u in [u for u in T[max(0, i - 1):i + 2] if abs(u - t) <= 3600]:
                if u not in A: continue
                a, la, lo, st, got, born = A[u]; d = np.hypot((q.lat.values[:, None] - la) * 111, (q.lon.values[:, None] - lo) * 88); same = np.abs(q.start.values[:, None] - st) <= 120; m = np.where(born, (d <= .3) | ((d <= 3) & same), (d <= 3) & (u == t)) & (q.c.values[:, None] != a) & (got <= q.loss.values[:, None] * 1.1)
                for r, k in np.argwhere(m): E.append((q.c.values[r], a[k], 2)); g = min(left[r], got[k]); left[r] -= g; moved += g
        print("customers lost by numbers that stay:", int(lost), "| at most this share moved to another number:", round(moved / max(lost, 1), 3), flush=True); return pd.DataFrame(E, columns=["a", "b", "swallowed"]).drop_duplicates(["a", "b"])

    def family(s, roots, depth=4, split=False):
        """root, number that carries its customers on, found by following the heirs"""
        H = pd.concat([s.heirs(), s.splits()]).drop_duplicates(["a", "b"]) if split else s.heirs(); H = {a: np.unique(g) for a, g in H.groupby("a").b}; R, C = [], []          # walked root by root: a join took 20 GB
        for r in roots:
            seen, now = {r}, [r]
            for _ in range(depth):
                now = [b for a in now for b in H.get(a, ()) if b not in seen]; seen.update(now); now = list(dict.fromkeys(now))
                if not now: break
            R += [r] * len(seen); C += seen
        return pd.DataFrame(dict(root=np.array(R, np.int64), c=np.array(C, np.int64)))


def still(P, F, roots, n0, t):
    """share of each root's customers still out at t: own number and heirs, never more than there were"""
    k = pd.Series(t, index=roots); v = P.out(F.c.values, k.loc[F.root.values].values.astype(float)); return (pd.Series(v).groupby(F.root.values).sum().reindex(roots).values / n0).clip(0, 1)


def count(which="exam", split=""):
    z = pd.read_parquet(D / f"{which}_linked.parquet"); m = main(z); m = m[m.cust.notna() & (m.cust > 0)].reset_index(drop=True); x = pd.read_parquet(D / "old_states.parquet", columns="id seen last next end cust lat lon start etor auto".split()); lo, hi = m.t0.min() - 86400 * 3, m.hi.max() + 86400; x = x[(x["last"] >= lo) & (x.seen <= hi)]; P = People(x); r = m.id.map(P.pos).values.astype(np.int64); F = P.family(r, split=bool(split)); n0 = m.cust.values.astype(float); S = lambda t: still(P, F, r, n0, np.asarray(t, float)); R = {}
    e = x[x.id.isin(set(m.id)) & x.etor.notna()].sort_values(["id", "seen"]); m["auto1"] = m.id.map(e[e["auto"].notna()].drop_duplicates("id").set_index("id")["auto"]); m["man"] = m.id.map(e[e["auto"].isna()].drop_duplicates("id").set_index("id").etor); m["final"] = m.id.map(e.drop_duplicates("id", keep="last").set_index("id").etor)
    m["back1"] = 1 - S(m.etor); m["gone1"] = S(m.etor) <= 0; w = m.etor - m.t0
    for k in (.25, .5, .75, 1, 1.5, 2, 2.5, 3, 4, 6): m[f"b{k}"] = 1 - S(m.t0 + k * w)
    A = S(m.auto1.fillna(m.etor)); a = 1 - A; q = m.man.notna(); M0, M1 = S(np.maximum(m.man - 7200, m.auto1.fillna(m.etor)).fillna(m.etor)), S((m.man + 7200).fillna(m.etor)); m["official"] = np.where(q, a + np.where(m.man + 7200 > m.auto1.fillna(m.etor), np.maximum(M0 - M1, 0), 0), a); m["lastback"] = 1 - S(m.final); m.to_parquet(D / f"{which}_people{split}.parquet")
    for n, g in (("one", m[m.cust <= 1]), ("2+", m[m.cust > 1]), ("2-99", m[(m.cust > 1) & (m.cust < 100)]), ("100-999", m[(m.cust >= 100) & (m.cust < 1000)]), ("1000+", m[m.cust >= 1000]), ("all", m)):
        W = lambda c: round(float(np.average(g[c], weights=g.cust)), 3); R[n] = dict(n=len(g), customers=int(g.cust.sum()), everyone_back=round(float(g.gone1.mean()), 3), nobody_back=round(float((g.back1 <= 0).mean()), 3), customers_back=W("back1"), typical_outage=round(float(g.back1.mean()), 3), official=W("official"), last=W("lastback"), curve={k: W(f"b{k}") for k in (.25, .5, .75, 1, 1.5, 2, 2.5, 3, 4, 6)}); print(n, R[n], flush=True)
    Path(f"research/poweron/people_{which}{split}.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print("heirs", len(F) - len(r), "roots with an heir", F.groupby("root").size().gt(1).mean().round(3))


def more(which="exam"):
    """customers still out when the first time passes: how much longer; and the first line again with the two ends of every gap"""
    z = pd.read_parquet(D / f"{which}_linked.parquet"); m = main(z); m = m[(m.cust > 1)].reset_index(drop=True); x = pd.read_parquet(D / "old_states.parquet", columns="id seen last next end cust lat lon start etor auto".split()); x = x[(x["last"] >= m.t0.min() - 86400 * 3) & (x.seen <= m.hi.max() + 86400 * 3)]; P = People(x); r = m.id.map(P.pos).values.astype(np.int64); F = P.family(r); n0 = m.cust.values.astype(float); S = lambda t: still(P, F, r, n0, np.asarray(t, float)); G = {"2+": m.cust > 1, "2-99": m.cust < 100, "100-999": (m.cust >= 100) & (m.cust < 1000), "1000+": m.cust >= 1000}
    w = lambda v, g: float((v * n0)[g.values].sum()); s0 = S(m.etor); H = {h: S(m.etor + 3600 * h) for h in (1, 2, 4, 8, 12, 24)}; R = {n: dict(still_out_share=round(w(s0, g) / float(n0[g.values].sum()), 3), back_within_hours={h: round(1 - w(v, g) / w(s0, g), 3) for h, v in H.items()}, outages_nobody_back=round(float((s0[g.values] >= 1).mean()), 3)) for n, g in G.items()}
    q = P.x; mid = P.till.copy(); nx = q.next.fillna(q["last"]).values.astype(float); out = q.end.values == 0
    for n, v in (("ends at the last copy with it", q["last"].values.astype(float)), ("ends at the first copy without it", nx)): P.till = np.where(out, v, mid); R[n] = round(1 - w(S(m.etor), G["2+"]) / n0.sum(), 3)
    Path(f"research/poweron/people_more_{which}.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps(R))


if __name__ == "__main__": more(*sys.argv[2:]) if sys.argv[1] == "more" else count(*sys.argv[1:])
