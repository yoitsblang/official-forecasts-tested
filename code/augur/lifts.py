"""F606: does a replaced subway elevator break less? Plan: research/lifts/PLAN.md
python -m augur.lifts count [stdout only]"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "lifts"; R = Path(__file__).resolve().parents[1] / "research/lifts"


def load():
    m = pd.read_csv(D / "month.csv", dtype=str); m = m.rename(columns=dict(equipment_code="c", equipment_type="ty", unscheduled_outages="un", scheduled_outages="sch", entrapments="st", _24_hour_hours_available="h", _24_hour_total_hours="tot", station_complex_mrn="stn")); m["t"] = pd.PeriodIndex(m.month.str[:7], freq="M").asi8
    for c in ("un", "sch", "st", "h", "tot"): m[c] = pd.to_numeric(m[c]).fillna(0.)
    v = pd.read_csv(D / "inventory.csv", dtype=str).drop_duplicates("equipment_code").set_index("equipment_code"); L = pd.PeriodIndex(pd.to_datetime(v.latest_installation_date.str[:10], errors="coerce"), freq="M"); L = pd.Series(L.asi8, v.index).where(L.notna()); return m.sort_values(["c", "t"]), L


def events(m, L, last=None):
    out = []; open_ = m[m.h > 0]; first = m.groupby("c").t.min(); ty = m.groupby("c").ty.first(); by = m.groupby("c").managed_by.first(); stn = m.groupby("c").stn.first(); last = last or m.t.max()
    for c, r in L.dropna().items():
        if c not in first.index or r - first[c] < 24: continue
        t = open_.t[open_.c.eq(c)].values; p = t[t < r]
        if len(p) < 24 or r - p.max() - 1 < 3: continue
        out.append(dict(c=c, ty=ty[c], by=by[c], stn=stn[c], R=int(r), close=int(p.max()), gap=int(r - p.max() - 1), before=list(map(int, np.sort(p)[-24:])), early=list(map(int, np.sort(p)[-48:-24])), aft=int(last - r)))
    return pd.DataFrame(out)


def table(m, E, y, per="h"):
    """counted and expected for each machine and window; others = same type, not replaced within the span"""
    busy = {c: (min(b), r + 36) for c, b, r in zip(E.c, E.before, E.R)}; k = m[m.h > 0]; b = k.c.map(lambda c: busy.get(c, (10**6, 10**6))[0]).values; z = k.c.map(lambda c: busy.get(c, (-1, -1))[1]).values; o = k[~((k.t >= b) & (k.t <= z))]
    g = o.groupby(["ty", "t"])[[y, "h"]].sum(); g["n"] = o.groupby(["ty", "t"]).size(); rate = g[y] / (g.h if per == "h" else g.n); I = k.set_index(["c", "t"])[[y, "h"]]; out = []
    for e in E.itertuples():
        W = {"before": e.before, "early": e.early, **{f"y{j}": list(range(e.R + 12 * j - 11, e.R + 12 * j + 1)) for j in (1, 2, 3) if e.aft >= 12 * j}}; r = dict(c=e.c, stn=e.stn)
        for n, w in W.items():
            q = [t for t in w if (e.c, t) in I.index]
            if not q: continue
            x = I.loc[[(e.c, t) for t in q]]; ex = rate.loc[[(e.ty, t) for t in q]].values; r[n + "_o"] = x[y].sum(); r[n + "_e"] = float((ex * (x.h.values if per == "h" else 1)).sum()); r[n + "_h"] = x.h.sum()
        out.append(r)
    return pd.DataFrame(out)


def effect(T, k, base="before", boot=1000, seed=0):
    T = T.dropna(subset=[f"{k}_o", f"{k}_e", f"{base}_o", f"{base}_e"]); f = lambda q: (q[f"{k}_o"].sum() / q[f"{k}_e"].sum()) / (q[f"{base}_o"].sum() / q[f"{base}_e"].sum())
    if len(T) < 8: return None
    rng = np.random.default_rng(seed); S = T.groupby("stn")[[f"{k}_o", f"{k}_e", f"{base}_o", f"{base}_e"]].sum(); B = [f(S.iloc[rng.integers(0, len(S), len(S))]) for _ in range(boot)]
    raw = (T[f"{k}_o"].sum() / T[f"{k}_h"].sum() * 1000, T[f"{base}_o"].sum() / T[f"{base}_h"].sum() * 1000); return dict(n=len(T), effect=round(f(T), 3), low=round(float(np.quantile(B, .025)), 3), high=round(float(np.quantile(B, .975)), 3), before=round(raw[1], 3), after=round(raw[0], 3), vs_others_before=round(T[f"{base}_o"].sum() / T[f"{base}_e"].sum(), 3), vs_others_after=round(T[f"{k}_o"].sum() / T[f"{k}_e"].sum(), 3))


def hours(m, E):
    """share of hours open before and in years 2 and 3; hours lost by the work"""
    I = m.set_index(["c", "t"])[["h", "tot"]]; out = []
    for e in E[E.aft >= 36].itertuples():
        s = lambda w: I.loc[[(e.c, t) for t in w if (e.c, t) in I.index]].sum(); b, a = s(e.before), s(range(e.R + 13, e.R + 37)); out.append(dict(c=e.c, ty=e.ty, before=b.h / b.tot, after=a.h / a.tot if a.tot else np.nan, lost=e.gap * 730.5))
    H = pd.DataFrame(out).dropna(); H["gain"] = (H.after - H.before) * 8766; return H


def count():
    m, L = load(); E = events(m, L); O = {}; print("replaced", E.ty.value_counts().to_dict(), "months closed, middle", E.groupby("ty").gap.median().to_dict())
    for ty in ("Elevator", "Escalator"):
        for y in ("un", "st", "sch"):
            if ty == "Escalator" and y == "st": continue
            T = table(m, E[E.ty.eq(ty)], y)
            for k in ("y1", "y2", "y3"): O[f"{ty} {y} {k}"] = effect(T, k); print(ty, y, k, O[f"{ty} {y} {k}"])
    H = hours(m, E); g = H.groupby("ty").agg(n=("c", "size"), before=("before", "mean"), after=("after", "mean"), gain=("gain", "mean"), lost=("lost", "mean")); g["years_to_make_up"] = g.lost / g.gain; print(g.round(4).to_string()); O["hours"] = g.round(4).reset_index().to_dict("records"); (R / "result.json").write_text(json.dumps(O, indent=1)); return O


if __name__ == "__main__": dict(count=count)[sys.argv[1]]()
