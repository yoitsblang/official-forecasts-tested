"""F716: sudden lasting changes in monthly public counts (plan research/stepwatch/PLAN.md).  python -m augur.stepwatch"""
import json
import numpy as np, pandas as pd
D = "AUGUR_DATA/newstarts/"; S = {"Connecticut": "ct", "Colorado": "Colorado", "Delaware": "Delaware", "Illinois": "Illinois", "Washington": "Washington"}
IX = [str(p) for p in pd.period_range("2012-01", "2026-12", freq="M")]


def series():
    T = {}
    for st, f in S.items():
        d = pd.read_parquet(D + f + ".parquet").rename(columns={"credentialtype": "kind"}); t = d[d.m.isin(IX)].pivot_table(index="m", columns="kind", values="n", aggfunc="sum").reindex(IX).fillna(0)
        for k in t:
            if t[k]["2019-01":].mean() >= 20: T[(st, k)] = t[k].values
    return T


def jumps(v):
    """for every month i: how far the 6 months from i on lie from the 12 before, in log, after taking out the month of the year (each month against its own earlier years)"""
    L = np.log(v + 1); n = len(L); J = np.full(n, np.nan); H = np.full(n, np.nan)
    for i in range(36, n - 2):
        s = np.zeros(12)
        for m in range(12):      # usual month pattern from the three years before i
            js = [j for j in range(i - 36, i) if j % 12 == m]; s[m] = np.mean([L[j] - L[max(0, j - 6):min(i, j + 7)].mean() for j in js])
        s -= s.mean(); x = L - s[np.arange(n) % 12] * 3 / 4; J[i] = np.median(x[i:i + 6]) - np.median(x[i - 12:i]); w = x[i + 4:i + 10]; H[i] = np.median(w) - np.median(x[i - 12:i]) if len(w) >= 2 else np.nan
    return J, H


def find(v, a, b, ua, ub):
    """strongest step between months a and b; unit: usual size of jumps between ua and ub"""
    J, H = jumps(v); u = J[ua:ub]; u = u[np.isfinite(u)]
    if len(u) < 18 or (v[ua - 12:ub] < 3).mean() > .2: return None
    z = J / max(1.4826 * np.median(np.abs(u - np.median(u))), .04); g = [i for i in range(a, b) if np.isfinite(z[i]) and abs(z[i]) >= 4 and np.isfinite(H[i]) and H[i] * J[i] > 0 and abs(H[i]) >= .5 * abs(J[i])]
    if not g: return ()
    i = max(g, key=lambda i: abs(z[i])); L = np.log(v + 1); near = range(max(a, i - 3), min(b, i + 4)); c = max(near, key=lambda j: abs(L[j:j + 3].mean() - L[j - 3:j].mean()))      # the sharpest edge near it
    return IX[c], float(z[i]), float(np.exp(J[i]) - 1)


def main():
    T = series(); i = IX.index; R, old = [], []
    for (st, k), v in T.items():
        r = find(v, i("2022-01"), i("2026-08"), i("2015-01"), i("2019-12"))
        if r: R.append((st, k, *r, v[i("2025-01"):].mean()))
        for p, q in ((("2015-01", "2017-06"), ("2017-07", "2019-12")), (("2017-07", "2019-12"), ("2015-01", "2017-06"))): f = find(v, i(p[0]), i(p[1]), i(q[0]), i(q[1])); old.append(None if f is None else bool(f))
    R = pd.DataFrame(R, columns="state kind month z change monthly".split()).sort_values("z", key=abs, ascending=False); R.to_csv("research/stepwatch/steps.csv", index=False); o = [x for x in old if x is not None]
    print("series", len(T), "with a step", len(R), "| old halves tested", len(o), "alarms", sum(o)); print(R.head(40).round(2).to_string()); json.dump(dict(series=len(T), steps=len(R), old_tested=len(o), old_alarms=int(sum(o))), open("research/stepwatch/result.json", "w"))


if __name__ == "__main__": main()
