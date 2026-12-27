"""Do Europe's power forecasts miss together? (F347, plan in research/together/PLAN.md; world model step 1, shared shocks)
One surprise per country and day: more demand than forecast, less wind, less sun = more power needed from other plants than planned.
Simulator: tomorrow's widths for every single series, and the pattern of misses of one whole real past day drawn for all of them at once.

  python -m augur.together build        day table from the scored forecasts of F205, F215, F217 (walk-forward, never fitted on the day itself)
  python -m augur.together practice     2022 and 2023 only
  python -m augur.together exam         January 1, 2024 to December 21, 2026, once"""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

E = DATA / "misses/echarts"; C = DATA / "together"; OUT = Path("research/together"); KIND = dict(demand=1, wind=-1, solar=-1); BLOCK = dict(day=range(24), evening=range(17, 21))
AREA = dict(West="DE FR BE NL LU AT CH", North="NO SE FI DK EE LV LT", Iberia="ES PT", East="PL CZ SK HU RO BG", South="IT GR HR SI RS ME")


def build():
    """long table: series (kind, country), day, block -> forecast, operator with its lean taken off, happened, width of our 80% range; MW, averaged over the hours of the block"""
    L = []
    for k in KIND:
        q = pd.read_parquet(E / f"scored_{k}.parquet"); q = q[q.d >= "2020-10-01"]; q["w"] = (q.hi - q.lo).clip(lower=0); n = q.groupby(["c", "d"]).h.transform("size"); q = q[n >= (23 if k != "solar" else 5)]
        for b, H in BLOCK.items():      # the sun is down in hours without a row: no forecast, no miss
            g = q[q.h.isin(H)].groupby(["c", "d"])[["a", "f", "lean", "mid", "w"]].sum() / len(H); full = q.groupby(["c", "d"]).size().index; g = g.reindex(full).fillna(0) if k == "solar" else g; L.append(g.reset_index().assign(kind=k, block=b))
    x = pd.concat(L, ignore_index=True); C.mkdir(parents=True, exist_ok=True); x.to_parquet(C / "days.parquet"); print(x.groupby(["kind", "block"]).agg(n=("a", "size"), c=("c", "nunique"), last=("d", "max")))


def load(block, by="mid"):
    x = pd.read_parquet(C / "days.parquet"); x = x[(x.block == block) & (x.c != "UK")]; x["s"] = x.kind + ":" + x.c; days = pd.date_range("2020-10-01", "2026-12-21"); p = lambda v: x.assign(v=v).pivot(index="d", columns="s", values="v").reindex(days)
    Z = p(x.kind.map(KIND) * (x.a - x[by])); W = p(x.w); ok = Z.loc["2021-10-01":"2023-12-31"].notna().mean() > .9; Z, W = Z.loc[:, ok], W.loc[:, ok]; F = p(x[by])[Z.columns]
    return days, Z, W, F


def crps(S, y):
    """S draws x days"""
    S = np.sort(S, 0); n = len(S); return np.abs(S - y).mean(0) - (S * (2 * np.arange(1, n + 1) - n - 1)[:, None]).sum(0) / n ** 2


def sims(days, Z, W, F, a, b, how, sets, N=1000, seed=5):
    """sums over each set of series, N draws per day. how: own = every series draws its own past day; whole = one past day for all; plain = past sums as they were (no widths); like = whole, days with a similar wind forecast and season drawn more often"""
    r = np.random.default_rng(seed); z = Z.values; w = W.values; fl = np.nanmedian(w, 0) * .1 + 1; w = np.maximum(w, fl); u = z / w; i0, i1 = days.get_loc(pd.Timestamp(a)), days.get_loc(pd.Timestamp(b)); D = range(i0, i1 + 1); R = np.zeros((len(sets), N, len(D))); Y = np.zeros((len(sets), len(D))); wind = [j for j, s in enumerate(Z.columns) if s.startswith("wind")]; lev = np.nansum(F.values[:, wind], 1); doy = days.dayofyear.values
    win = how.get("win", 365)
    for q, i in enumerate(D):
        P = np.arange(max(0, i - 1 - win), i - 1); live = np.isfinite(z[i]) & np.isfinite(w[i]); past = u[P] if how["h"] != "plain" else z[P]      # up to the day before yesterday
        if how["h"] == "own": e = np.empty((N, z.shape[1])); [e.__setitem__((slice(None), j), r.choice(past[:, j][np.isfinite(past[:, j])], N)) for j in np.flatnonzero(live)]
        else:
            p = np.ones(len(P))
            if how["h"] == "like": sd = np.std(np.log(lev[P])); gap = np.abs(doy[P] - doy[i]); gap = np.minimum(gap, 365 - gap); p = np.exp(-.5 * ((np.log(lev[P]) - np.log(lev[i])) / (sd * how["bw"])) ** 2 - .5 * (gap / how["bs"]) ** 2) + 1e-6
            e = past[r.choice(len(P), N, p=p / p.sum())]; bad = ~np.isfinite(e) & live
            for j in np.flatnonzero(bad.any(0)): e[bad[:, j], j] = r.choice(past[:, j][np.isfinite(past[:, j])], bad[:, j].sum())
        e = np.where(live, e if how["h"] == "plain" else e * w[i], 0); t = np.where(live, z[i], 0)
        for k, m in enumerate(sets): R[k, :, q] = e[:, m].sum(1); Y[k, q] = t[m].sum()
    return R / 1000, Y / 1000      # GW


def boot(a, b, B=2000, L=28):
    """how much smaller a is than b, percent, 95% range from redrawn four-week blocks"""
    k = np.arange(len(a)) // L; n = k.max() + 1; A = np.bincount(k, a, n); O = np.bincount(k, b, n); r = np.random.default_rng(1).integers(0, n, (B, n)); d = 1 - A[r].sum(1) / O[r].sum(1); return [round(100 * float(v), 2) for v in (1 - A.sum() / O.sum(), *np.percentile(d, [2.5, 97.5]))]


def sets_of(cols, n=200, seed=11):
    """all of Europe, each kind, each area, then random collections of 5 to 40 series"""
    c = [s.split(":") for s in cols]; r = np.random.default_rng(seed); S = {"Europe": np.ones(len(cols), bool)}
    for k in KIND: S[k] = np.array([x[0] == k for x in c])
    for a, L in AREA.items(): S[a] = np.array([x[1] in L.split() for x in c])
    for j in range(n): m = np.zeros(len(cols), bool); m[r.choice(len(cols), int(r.integers(5, 41)), replace=False)] = True; S[f"r{j}"] = m
    return S


HOW = dict(own=dict(h="own"), plain=dict(h="plain"), whole=dict(h="whole"), ours=dict(h="like", win=730, bw=1, bs=60))      # ours chosen on 2022 and 2023


def look(a, b, how, n=200, by="mid"):
    out = {}
    for bl in BLOCK:
        days, Z, W, F = load(bl, by); S = sets_of(Z.columns, n); names = list(S); o = {}; cr = {}
        for h, H in how.items():
            R, Y = sims(days, Z, W, F, a, b, H, list(S.values())); lo, hi = np.percentile(R, [10, 90], axis=1); inn = ((Y >= lo) & (Y <= hi)).mean(1); cr[h] = np.array([crps(R[k], Y[k]) for k in range(len(S))]); q99 = np.percentile(R, 99, axis=1)
            o[h] = dict(inside={k: round(float(inn[j]), 3) for j, k in enumerate(names) if k[0] != "r"}, crps={k: round(float(cr[h][j].mean()), 4) for j, k in enumerate(names) if k[0] != "r"}, sets_inside_mid=round(float(np.median(inn[9:])), 3), sets_ok=round(float(((inn[9:] >= .75) & (inn[9:] <= .85)).mean()), 3), over99=round(float((Y[0] > q99[0]).mean()), 4), spread=round(float(R[0].std(0).mean()), 2), q99=round(float(q99[0].mean()), 1), rank=np.histogram((R[0] < Y[0]).mean(0), 10, (0, 1))[0].tolist(), above={g: [round(float((R[0] > g).mean()), 4), round(float((Y[0] > g).mean()), 4), round(float((((R[0] > g).mean(0) - (Y[0] > g)) ** 2).mean()), 5)] for g in (5, 10, 15)})
        o["real_spread"] = round(float(Y[0].std()), 2); o["days"] = Y.shape[1]; o["series"] = len(Z.columns)
        best = list(how)[-1]; o["gain"] = {f"{best} against {h}": {k: boot(cr[best][j], cr[h][j]) for j, k in enumerate(names) if k[0] != "r"} | {"random sets": boot(cr[best][9:].mean(0), cr[h][9:].mean(0))} for h in how if h != best}
        out[bl] = o
    return out


def facts(a, b, by="mid"):
    """how together: correlations of misses, and what sharing backup would save"""
    out = {}
    for bl in BLOCK:
        days, Z, W, F = load(bl, by); z = Z.loc[a:b]; c = [s.split(":") for s in z.columns]; r = z.corr(method="spearman", min_periods=200).values; o = {}
        for k in KIND:
            j = [i for i, x in enumerate(c) if x[0] == k]; q = r[np.ix_(j, j)][np.triu_indices(len(j), 1)]; o[k] = [len(j), round(float(np.nanmean(q)), 3), round(float((q > 0).mean()), 3)]
        K = {k: z[[s for s in z if s.startswith(k)]].sum(axis=1) for k in KIND}; o["between kinds"] = pd.DataFrame(K).corr("spearman").round(3).values.tolist(); L = {x[1] for x in c}; N = pd.DataFrame({k: z[[s for s in z if s.endswith(":" + k)]].sum(axis=1) for k in sorted(L)}); T = N.sum(axis=1)
        q = lambda s: float(np.percentile(s, 99)); alone = sum(q(N[k]) for k in N) / 1000; rng = np.random.default_rng(2); luck = np.mean([q(sum(rng.permutation(N[k].values) for k in N)) for _ in range(200)]) / 1000; o["backup for 99 of 100 days, GW"] = dict(each_alone=round(alone, 1), shared_real=round(q(T) / 1000, 1), shared_if_unrelated=round(luck, 1)); o["spread GW"] = dict(real=round(float(T.std() / 1000), 2), if_unrelated=round(float(np.sqrt((N.std() ** 2).sum()) / 1000), 2)); e = np.linalg.eigvalsh(z.fillna(0).corr().fillna(0).values)[::-1]; o["largest shared causes, share of all movement"] = [round(float(v), 3) for v in e[:6] / e.sum()]; o["worst"] = {str(d.date()): round(float(v) / 1000, 1) for d, v in T.sort_values()[::-1][:6].items()}; out[bl] = o
    return out


def practice():
    a, b = "2022-01-01", "2023-12-31"; print(json.dumps({by: facts(a, b, by) for by in ("mid", "lean")}, indent=1)); H = dict(HOW)
    for w in (365, 730):
        for bw, bs in ((.5, 45), (.5, 1e6), (1, 60), (1e6, 45), (1e6, 90)): H[f"like{w}_{bw}_{bs}"] = dict(h="like", win=w, bw=bw, bs=bs)
    H["whole730"] = dict(h="whole", win=730); H["whole180"] = dict(h="whole", win=180)
    for bl in BLOCK:
        days, Z, W, F = load(bl); S = sets_of(Z.columns, 40)
        for h, q in H.items(): R, Y = sims(days, Z, W, F, a, b, q, list(S.values()), 600); lo, hi = np.percentile(R, [10, 90], axis=1); c = np.array([crps(R[k], Y[k]).mean() for k in range(len(S))]); inn = ((Y >= lo) & (Y <= hi)).mean(1); print(bl, f"{h:22s}", "CRPS Europe", round(c[0], 4), "areas", c[4:9].round(3), "random", round(c[9:].mean(), 4), "inside Europe", round(inn[0], 3), "random", round(np.median(inn[9:]), 3), flush=True)


def exam(a="2024-01-01", b="2026-12-21", f=OUT / "exam.json"):
    assert not f.exists(), "already opened"; o = dict(period=[a, b], sim=look(a, b, HOW), facts={by: facts(a, b, by) for by in ("mid", "lean")}, facts_by_year={y: facts(f"{y}-01-01", min(f"{y}-12-31", b)) for y in range(int(a[:4]), int(b[:4]) + 1)}); f.write_text(json.dumps(o, indent=1), encoding="utf8", newline="\n"); return o


if __name__ == "__main__":
    {"build": build, "practice": practice, "trial": lambda: exam("2022-01-01", "2023-12-31", OUT / "trial.json"), "exam": exam}[sys.argv[1]]()
