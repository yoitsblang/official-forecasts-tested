"""Deep quakes and the official aftershock forecast, worldwide outside the US.  Plan: research/aftershock/PLAN.md, second test

  python -m augur.oafdeep
"""
import json
import numpy as np, pandas as pd
from .oaf import km, law, bayes, loss, OUT, DEEP
from .oafget import BOX

A = dict(a=-2.47, b=1., p=.88, c=.018); SIG = .63; SHIFT = -1.75; W = 20 / 1440
circle = lambda m: np.maximum(10., 10 ** (.69 * np.asarray(m, float) - 3.22))


def world():
    q = pd.read_parquet("AUGUR_DATA/quakes/m45_2010_2026.parquet"); q["d"] = (q.time.dt.tz_localize(None) - pd.Timestamp("2010-01-01")) / pd.Timedelta(days=1); q = q.sort_values("d").reset_index(drop=True)
    us = np.zeros(len(q), bool)
    for a, b, c, d, _ in BOX.values(): us |= q.latitude.between(a, b).values & q.longitude.between(c, d).values
    q["us"] = us; return q


def count(q, wide=False, span=30, big=5.95, M=5):
    t, la, lo, mg, dp = (q[c].values for c in ("d", "latitude", "longitude", "mag", "depth")); out = []; end = pd.Timestamp("2026-12-22")
    for k in np.where((mg >= big) & ~q.us.values & (t >= 60) & (t + W + span <= (end - pd.Timestamp("2010-01-01")).days))[0]:
        i = np.searchsorted(t, t[k] - 365); r = km(la[k], lo[k], la[i:k], lo[i:k]); prior = (mg[i:k] >= mg[k]) & (r <= 2 * circle(mg[i:k]) + 5) & (t[k] - t[i:k] <= np.where(mg[i:k] >= 6, 365, 30))
        if prior.any(): continue
        j = np.searchsorted(t, [t[k] + W, t[k] + W + span]); R = circle(mg[k]) if not wide else max(50., 3 * circle(mg[k])); near = km(la[k], lo[k], la[j[0]:j[1]], lo[j[0]:j[1]]) <= R; out.append((q.time.iat[k], la[k], lo[k], dp[k], mg[k], int((mg[j[0]:j[1]][near] >= M - .05).sum())))
    z = pd.DataFrame(out, columns="time lat lon depth m y".split()); z["e"] = law(**A, m=z.m, M=M, t0=W, t1=W + span); o = np.zeros(len(z)); z["po"] = bayes(z.e, o, o, np.full(len(z), SIG))[0]; z["fix"] = np.where(z.depth >= DEEP, bayes(z.e * 10 ** SHIFT, o, o, np.full(len(z), SIG))[0], z.po); z["hit"] = (z.y > 0).astype(int); return z


def ratio(z, col="po", n=2000, seed=3):
    rng = np.random.default_rng(seed); i = rng.integers(0, len(z), (n, len(z))); s, h = z[col].values, z.hit.values; v = s[i].sum(1) / np.maximum(h[i].sum(1), .5); return dict(quakes=len(z), said=round(float(s.mean()), 4), came=round(float(h.mean()), 4), hits=int(h.sum()), times=round(float(s.sum() / max(h.sum(), .5)), 2), lo=round(float(np.quantile(v, .025)), 2), hi=round(float(np.quantile(v, .975)), 2), count_said=round(float(z.e.mean()), 3), count_came=round(float(z.y.mean()), 3))


def gain(z, seed=3, n=2000):
    a, b = loss(z.hit, z.fix.clip(1e-5, 1 - 1e-5)).values, loss(z.hit, z.po).values; i = np.random.default_rng(seed).integers(0, len(z), (n, len(z))); v = 100 * (1 - a[i].mean(1) / b[i].mean(1)); return [round(float(x), 1) for x in (100 * (1 - a.mean() / b.mean()), np.quantile(v, .025), np.quantile(v, .975))]


if __name__ == "__main__":
    q = world(); z = count(q); w = count(q, wide=True); d, s = z[z.depth >= DEEP], z[z.depth < DEEP]
    R = {"W1 deep": ratio(d), "W2 shallow": ratio(s), "W3 repair on deep": gain(d), "W4 deep, wide circle": ratio(w[w.depth >= DEEP]), "shallow, wide circle": ratio(w[w.depth < DEEP]), "by depth": {f"{a}-{b}": ratio(z[(z.depth >= a) & (z.depth < b)]) for a, b in ((0, 35), (35, 50), (50, 70), (70, 100), (100, 150), (150, 300), (300, 800))}, "by size, deep": {f"{a}-{b}": ratio(d[(d.m >= a) & (d.m < b)]) for a, b in ((5.9, 6.45), (6.45, 6.95), (6.95, 9))}}
    z.to_parquet("AUGUR_DATA/oaf/deep_world.parquet"); (OUT / "results_deep.json").write_text(json.dumps(R, indent=1), encoding="utf8"); print(json.dumps(R, indent=1).replace("\n  ", " "))
