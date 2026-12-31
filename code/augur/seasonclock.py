"""F694. How late does a state pay its drugstores, read from the seasons of medicine? python -m augur.seasonclock <folder> [exam|run]"""
import sys, numpy as np, pandas as pd
from pathlib import Path
from augur.drugbillions import cut

B = np.round(np.arange(-.4, 1.2001, .02), 2)


def load(F, y0=1991, y1=2026, kind="FFSU"):
    """array [state, product, quarter] as a table: one row per state and product, one column per quarter"""
    L = []
    for y in range(y0, y1 + 1):
        d = pd.read_parquet(Path(F) / f"{y}.parquet", columns=["kind", "st", "ndc", "q", "rx", "usd"], filters=[("kind", "==", kind)]); d = d[d.st != "XX"].reset_index(drop=True); b, n, c = cut(d); b &= b.groupby([d.st, d.q], observed=True).transform("sum") >= 20; d.loc[b, "rx"] = ((n % 10000) * 1000 + c // 10**7)[b]  # lines cut three digits early, put back (finding 210)
       
        d["p"] = pd.to_numeric(d.ndc.str[:9], errors="coerce"); d = d.dropna(subset=["p"]); d["p"] = d.p.astype("int64"); d["t"] = np.int16(y * 4 - 1) + d.q.astype("int16"); L.append(d.groupby(["st", "p", "t"], observed=True).rx.sum().astype("float32").reset_index())
    return pd.concat(L, ignore_index=True)


def window(d, t0, n=6):
    """products x states x n+1 quarters, t0-1 .. t0+n-1"""
    w = d[(d.t >= t0 - 1) & (d.t < t0 + n)]; T = list(range(t0 - 1, t0 + n)); W = w.pivot_table(index="p", columns=["st", "t"], values="rx", aggfunc="sum", observed=True).fillna(0); S = [s for s in W.columns.get_level_values(0).unique()]
    A = np.stack([W[s].reindex(columns=T, fill_value=0).to_numpy(float) for s in S], 1); bad = A.max(2) > np.maximum(20 * np.median(A, 2), 5000); A[bad] = 0  # impossible records: one quarter 20 times the state's own middle (Washington 2006, 5.1 billion prescriptions)
    return W.index.to_numpy(), S, A


def lag(s, nat, least=50, big=3000, amp=1.25, draws=0, rng=None, need=60):
    """s: products x n quarters of the state; nat: products x n+1 of the others"""
    k = (s >= least).all(1) & (nat >= big).all(1); s, nat = s[k], nat[k]
    if len(s) < need: return np.nan, len(s), np.nan
    x = np.log(nat[:, 1:]); t = np.arange(x.shape[1]); tr = np.polynomial.polynomial.polyvander(t, 1); x = x - (tr @ np.linalg.lstsq(tr, x.T, rcond=None)[0]).T; a = np.exp(x.max(1) - x.min(1)); k = a >= amp; s, nat = s[k], nat[k]
    if len(s) < need: return np.nan, len(s), np.nan
    M = nat[:, 1:][None] * (1 - B)[:, None, None] + nat[:, :-1][None] * B[:, None, None]; ok = (M > 0).all((0, 2)); M, s = M[:, ok], s[ok]
    r = np.log(s)[None] - np.log(M)
    for _ in range(3): r = r - np.median(r, 2, keepdims=True); r = r - np.median(r, 1, keepdims=True)
    e = np.abs(r).sum(2); b = float(B[e.sum(1).argmin()]); sd = np.nan
    if draws: sd = float(np.std([B[e[:, rng.integers(0, e.shape[1], e.shape[1])].sum(1).argmin()] for _ in range(draws)]))
    return b, len(s), sd


def run(d, starts, draws=50, late=None):
    O = []; rng = np.random.default_rng(1)
    for t0 in starts:
        p, S, A = window(d, t0); tot = A.sum(1)
        for i, s in enumerate(S):
            x = A[:, i]; nat = tot - x; b, n, sd = lag(x[:, 1:], nat, draws=draws, rng=rng); O.append((s, t0, b, n, sd))
            if late and np.isfinite(b) and abs(b) <= .1:
                for L in late: O.append((s + f"+{L}", t0, lag((1 - L) * x[:, 1:] + L * x[:, :-1], nat)[0] - b, n, np.nan))
        print(t0 // 4, t0 % 4 + 1, len(O), flush=True)
    return pd.DataFrame(O, columns=["st", "t", "lag", "n", "sd"])


if __name__ == "__main__":
    F = sys.argv[1]
    if sys.argv[2] == "exam":
        d = load(F, 2003, 2008); R = run(d, [2004 * 4, 2006 * 4 + 2], draws=0, late=(.25, .5, 1.0)); x = R[R.st.str.contains(r"\+")].copy(); x["L"] = x.st.str.split("+").str[1].astype(float); x["err"] = x.lag - x.L; print("windows", len(x) // 3); print(x.groupby("L").err.describe().round(3).to_string()); print("middle size of error in quarters", round(x.err.abs().median(), 3), "in days", round(x.err.abs().median() * 91, 1))
    else:
        y0, y1 = int(sys.argv[3]), int(sys.argv[4]); d = load(F, y0 - 1, y1 + 2 if y1 < 2025 else 2026); R = run(d, [t for t in range(y0 * 4, y1 * 4 + 4, 2) if t + 5 <= d.t.max()]); R.to_parquet(Path(F) / f"clock_{y0}.pq")
