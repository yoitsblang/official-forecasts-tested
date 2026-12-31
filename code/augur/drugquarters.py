"""F693. Is a quarter of a state's Medicaid drug numbers a copy of another one? python -m augur.drugquarters <folder with yearly parquet files>"""
import sys, json, numpy as np, pandas as pd
from pathlib import Path


def load(folder, states=None):
    """products with 20 or more prescriptions, and the totals of all"""
    L, S = [], []
    for f in sorted(Path(folder).glob("[12]???.parquet")):
        d = pd.read_parquet(f, columns=["kind", "st", "ndc", "q", "units", "rx", "usd"], filters=[("st", "in", states)] if states else None); d = d[d.st != "XX"]; d["t"] = np.int32(int(f.stem) * 4 - 1) + d.q.astype("int32")
        S.append(d.groupby(["kind", "st", "t"])[["rx", "usd"]].sum().reset_index()); d = d[d.rx >= 20]; d["ndc"] = pd.to_numeric(d.ndc, errors="coerce").fillna(-1).astype("int64"); L.append(d[["kind", "st", "ndc", "t", "units", "rx"]])
    return pd.concat(L, ignore_index=True), pd.concat(S, ignore_index=True)


name = lambda t: f"{t // 4}Q{t % 4 + 1}"


def same(a, b, least=20):
    """share of products with the same prescriptions and units, number compared"""
    m = a.join(b, how="inner", lsuffix="_a", rsuffix="_b"); m = m[(m.rx_a >= least) & (m.rx_b >= least)]
    e = (m.rx_a == m.rx_b) & (m.units_a == m.units_b)
    return (float(e.mean()) if len(m) else np.nan), len(m), float((m.rx_a == m.rx_b).mean()) if len(m) else np.nan


def run(d, back=12):
    out = []
    for (k, s), g in d.groupby(["kind", "st"], observed=True):
        Q = {t: x.set_index("ndc")[["rx", "units"]] for t, x in g.groupby("t")}
        for t in sorted(Q):
            for b in range(1, back + 1):
                if t - b in Q:
                    e, n, r = same(Q[t], Q[t - b])
                    if n >= 50: out.append((k, s, t, t - b, e, n, r))
    return pd.DataFrame(out, columns=["kind", "st", "t", "of", "same", "n", "same_rx"])


def across(d):
    """fee-for-service against managed care, and state against state, in the same quarter"""
    A, B = [], []
    for t, g in d.groupby("t"):
        for s, x in g.groupby("st", observed=True):
            p = {k: y.set_index("ndc")[["rx", "units"]] for k, y in x.groupby("kind", observed=True)}
            if len(p) == 2:
                e, n, r = same(*p.values())
                if n >= 50: A.append((s, t, e, n, r))
        w = g[g.rx >= 100].copy(); w["key"] = w.ndc.astype(str) + "|" + w.rx.astype(str) + "|" + w.units.astype(str); w["ks"] = w.kind.astype(str) + " " + w.st.astype(str)
        c = w.ks.value_counts(); z = w.merge(w[["key", "ks"]], on="key"); z = z[z.ks_x < z.ks_y].groupby(["ks_x", "ks_y"]).size()
        for (a, b), n in z.items():
            if n >= 20 and n >= .05 * min(c[a], c[b]): B.append((t, a, b, int(n), int(c[a]), int(c[b])))
    return pd.DataFrame(A, columns=["st", "t", "same", "n", "same_rx"]), pd.DataFrame(B, columns=["t", "a", "b", "same", "n_a", "n_b"])


def holes(tot):
    H = []
    for (k, s), g in tot.groupby(["kind", "st"], observed=True):
        v = g.set_index("t").rx; v = v.reindex(range(v.index.min(), v.index.max() + 1))
        for t in v.index[1:-1]:
            a, b, x = v.get(t - 1), v.get(t + 1), v[t]
            if np.isnan(x): H.append((k, s, t, 0., a, b, "none"))
            elif a >= 1e5 and b >= 1e5 and x < .5 * min(a, b): H.append((k, s, t, x, a, b, "half"))
    return pd.DataFrame(H, columns=["kind", "st", "t", "rx", "before", "after", "what"])


if __name__ == "__main__":
    F = Path(sys.argv[1]); st = sorted(pd.read_parquet(F / "2010.parquet", columns=["st"]).st.unique()); PP, TT = [], []
    for g in range(6):
        d, t = load(F, st[g::6]); PP.append(run(d)); TT.append(t); print("part", g + 1, len(d), flush=True)
    P, tot = pd.concat(PP, ignore_index=True), pd.concat(TT, ignore_index=True); P.to_parquet(F / "pairs.pq"); tot.to_parquet(F / "tot.pq"); base = P.groupby(["kind", "st"], observed=True).same.median()
    print("state quarters", len(tot), "pairs", len(P), "copies", int((P.same >= .5).sum())); show = lambda x: x.assign(t=x.t.map(name), of=x.of.map(name)).round(3).to_string(index=False)
    print(show(P[P.same >= .5].sort_values("same", ascending=False).head(60))); q = P[(P.same < .5) & (P.same >= .05)]; print("part copies", len(q)); print(show(q.sort_values("same", ascending=False).head(40)))
    AA, BB = [], []
    for f in sorted(F.glob("[12]???.parquet")):
        d = pd.read_parquet(f, columns=["kind", "st", "ndc", "q", "units", "rx"]); d = d[(d.st != "XX") & (d.rx >= 20)]; d["t"] = int(f.stem) * 4 - 1 + d.q.astype("int32"); a, b = across(d); AA.append(a); BB.append(b)
    A, B = pd.concat(AA, ignore_index=True), pd.concat(BB, ignore_index=True); A.to_parquet(F / "kinds.pq"); B.to_parquet(F / "states.pq"); print("both kinds the same >= 5%"); print(A[A.same >= .05].assign(t=lambda x: x.t.map(name)).sort_values("same", ascending=False).head(40).round(3).to_string(index=False)); print("two states"); print(B.assign(t=B.t.map(name)).sort_values("same", ascending=False).head(40).to_string(index=False))
    H = holes(tot); H.to_parquet(F / "holes.pq"); print("holes", H.what.value_counts().to_dict()); print(H.assign(t=H.t.map(name)).to_string(index=False)[:6000])
