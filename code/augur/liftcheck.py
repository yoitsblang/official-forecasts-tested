"""F606, second part: machines reopened since 2024, and those reopened since December 2025, not counted on their own when the rule was written.
Matrices instead of the loops of lifts.py, so it also checks that code. Plan: plans/lifts.md
python -m augur.liftcheck"""
import json
from types import SimpleNamespace as NS
import numpy as np, pandas as pd
from augur.lifts import load, events, R as OUT
m, L = load(); E = events(m, L); t0 = m.t.min(); T = int(m.t.max() - t0 + 1); C = sorted(m.c.unique()); ix = {c: i for i, c in enumerate(C)}; info = m.drop_duplicates("c").set_index("c")
M = {y: np.zeros((len(C), T)) for y in ("un", "st", "sch", "h")}
m["all"] = m.un + m.sch; M["all"] = np.zeros((len(C), T))
for y in M: M[y][m.c.map(ix).values, (m.t - t0).values] = m[y].values
ty = info.ty.reindex(C).values; by = info.managed_by.reindex(C).values; stn = info.stn.reindex(C).values; Ls = L.reindex(C).values
rep = {e.c: e for e in E.itertuples()}; mask = np.ones((len(C), T), bool)
for c, e in rep.items(): mask[ix[c], max(min(e.before) - t0, 0):min(e.R + 36 - t0, T - 1) + 1] = False
def rates(y, per="h"):
    R = {}
    for k in ("Elevator", "Escalator"):
        q = (ty == k)[:, None] & mask & (M["h"] > 0); d = (M["h"] * q).sum(0) if per == "h" else q.sum(0); R[k] = (M[y] * q).sum(0) / np.where(d > 0, d, np.nan)
    return R
def oe(c, w, y, R, per="h"):
    w = np.array([t - t0 for t in w]); w = w[(w >= 0) & (w < T)]; w = w[M["h"][ix[c], w] > 0]
    if not len(w): return None
    x = M["h"][ix[c], w] if per == "h" else 1.; return M[y][ix[c], w].sum(), float((R[ty[ix[c]]][w] * x).sum()), M["h"][ix[c], w].sum()
def win(e, k): return range(e.R + 12 * k - 11, e.R + 12 * k + 1)
def run(ev, y, k, base="before", per="h", R=None):
    R = R or rates(y, per); o = []
    for e in ev:
        if e.aft < 12 * k: continue
        b = oe(e.c, getattr(e, base), y, R, per) if len(getattr(e, base)) else None; a = oe(e.c, win(e, k), y, R, per)
        if a and b: o.append((*a[:2], *b[:2], stn[ix[e.c]]))
    return o
def eff(o, boot=600, seed=1):
    f = lambda z: (z[:, 0].sum() / z[:, 1].sum()) / (z[:, 2].sum() / z[:, 3].sum()); z = np.array([r[:4] for r in o], float); s = np.array([str(r[4]) for r in o]); g = [z[s == u].sum(0) for u in np.unique(s)]; g = np.array(g); rng = np.random.default_rng(seed); B = [f(g[rng.integers(0, len(g), len(g))]) for _ in range(boot)]; return f"n={len(z)} {f(z):.3f} ({np.quantile(B, .025):.2f} to {np.quantile(B, .975):.2f})"
P = lambda s: pd.Period(s, freq="M").ordinal


def go(ev, y, start=1, base="before", drop=0):
    """after = months start to 12 after the month of reopening, or up to the end of the table; at least 2 months must have passed"""
    q = rates(y); o = []
    for e in ev:
        w = range(e.R + start, e.R + min(12, e.aft) + 1)
        if e.aft < 2 or not len(w) or not len(getattr(e, base)): continue
        a, b = oe(e.c, w, y, q), oe(e.c, getattr(e, base), y, q)
        if a and b: o.append((*a, *b, stn[ix[e.c]]))
    o = sorted(o, key=lambda r: r[1] - r[0])[drop:]; z = np.array([r[:6] for r in o], float); own = (z[:, 0] / z[:, 1]) / np.where(z[:, 3] > 0, z[:, 3] / z[:, 4], np.nan)
    return dict(effect=eff([(r[0], r[1], r[3], r[4], r[6]) for r in o]), per_1000_hours_before=round(z[:, 3].sum() / z[:, 5].sum() * 1000, 3), per_1000_hours_after=round(z[:, 0].sum() / z[:, 2].sum() * 1000, 3), others_before=round(z[:, 3].sum() / z[:, 4].sum(), 2), others_after=round(z[:, 0].sum() / z[:, 1].sum(), 2), middle=round(float(np.nanmedian(own)), 2), worse=int(np.nansum(own > 1)), of=int(np.isfinite(own).sum()), stations=len({r[6] for r in o}))


def main():
    pick = lambda k, a: list(E[E.ty.eq(k) & (E.R >= P(a))].itertuples()); new, fresh, esc, escf = pick("Elevator", "2024-01"), pick("Elevator", "2025-12"), pick("Escalator", "2024-01"), pick("Escalator", "2025-12"); J = {}
    for n, ev, ys in (("elevators since 2024", new, ("un", "st", "sch", "all")), ("elevators since December 2025, untouched", fresh, ("un", "st")), ("escalators since 2024", esc, ("un",)), ("escalators since December 2025, untouched", escf, ("un",))):
        for y in ys: J[f"{n}: {y}"] = go(ev, y)
    for y in ("un", "st"):
        J[f"without the first 3 months: {y}"] = go(new, y, start=4); J[f"before = two years earlier: {y}"] = go(new, y, base="early"); J[f"without the 10 worst: {y}"] = go(new, y, drop=10)
        pool = [c for c in C if ty[ix[c]] == "Elevator" and c not in rep and not (Ls[ix[c]] >= P("2022-01"))]; rng = np.random.default_rng(5); J[f"false dates, never replaced: {y}"] = go([NS(c=c, R=e.R, before=e.before, early=e.early, aft=e.aft) for e in new for c in rng.choice(pool, 3, replace=False)], y)
        q = rates(y); add = [c for c in C if ty[ix[c]] == "Elevator" and c not in rep and Ls[ix[c]] >= P("2024-01") and (M["h"][ix[c]] > 0).argmax() + t0 >= Ls[ix[c]] - 1]; z = [oe(c, range(int(Ls[ix[c]]) + 1, int(Ls[ix[c]]) + 13), y, q) for c in add]; z = [x for x in z if x]; J[f"elevators at new places since 2024 against others: {y}"] = dict(n=len(z), times=round(sum(x[0] for x in z) / sum(x[1] for x in z), 2))
    (OUT / "summary.json").write_text(json.dumps(J, indent=1)); [print(k, v) for k, v in J.items()]


if __name__ == "__main__": main()
