"""River crests (audit G150, checked here with a separate rule): on the days a river peaks, whose level is closer?   python -m augur.rivercrest"""
import json
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path(__file__).resolve().parents[1] / "research/rivers_crests.json"


def run(rise=2):
    from . import rivers as R
    Q = pd.read_parquet(R.D / "scored.parquet"); Q["o"], Q["u"] = (Q.f - Q.a).abs(), (Q.mid - Q.a).abs(); g = Q.groupby("lid").agg(o=("o", "mean"), name=("name", "first"), a=("a", "mean"), f=("f", "mean")); keep = g.index[~g.name.str.contains("MLLW|MHHW|Mallard") & ((g.a - g.f).abs() / g.o <= .5)]; Q = Q[Q.lid.isin(keep)].copy(); Q["day"] = Q.val.dt.floor("D"); C = []
    for lid, q in Q.groupby("lid"):          # a crest: the highest day within three days either side, at least `rise` feet above the lowest of the three days before
        s = q.groupby("day").a.max().asfreq("D"); up = s - s.shift(1).rolling(3, min_periods=1).min(); top = s >= s.rolling(7, center=True, min_periods=4).max(); last = None
        for x in s.index[(top & (up >= rise)).values]:
            if last is None or (x - last).days >= 5: C.append((lid, x)); last = x
    M = Q.merge(pd.DataFrame(C, columns=["lid", "day"]), on=["lid", "day"]); r = np.random.default_rng(1); G = np.array([z[["o", "u"]].sum().values for _, z in M.groupby(["lid", "day"])]); b = [1 - (lambda s: s[1] / s[0])(G[r.integers(0, len(G), len(G))].sum(0)) for _ in range(1000)]; z = M.groupby("lid")[["o", "u"]].mean()
    out = dict(rise_feet=rise, gauges=len(keep), crests=len(C), forecasts=len(M), official_miss_feet=round(float(M.o.mean()), 3), our_miss_feet=round(float(M.u.mean()), 3), closer_by=round(float(1 - M.u.mean() / M.o.mean()), 4), range=[round(float(v), 4) for v in np.percentile(b, [2.5, 97.5])], too_low_official=round(float((M.a - M.f).mean()), 3), too_low_ours=round(float((M.a - M.mid).mean()), 3), gauges_with_crests=len(z), gauges_where_ours_is_closer=int((z.u < z.o).sum()), by_lead={int(k): round(float(1 - q.u.mean() / q.o.mean()), 4) for k, q in M.groupby("L")}); print(json.dumps(out)); return out


if __name__ == "__main__": OUT.write_text(json.dumps([run(2), run(4), run(1)], indent=1), encoding="utf8")
