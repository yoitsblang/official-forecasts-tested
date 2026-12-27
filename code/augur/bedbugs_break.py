"""Attacks on F360. python -m augur.bedbugs_break"""
import json

import numpy as np
import pandas as pd

from . import bedbugs as B


def main():
    R = {}
    for part in ("practice", "exam"):
        p, f, v = B.panel(part)
        k = p.set_index(["b", "y"])[["inf", "filed", "units"]].rename(columns={"filed": "form"})
        m = v.join(k, on=["b", "y"]).dropna(subset=["inf"])
        m["cert"] = pd.to_datetime(m.cert)
        m["knew"] = m.cert.notna() & (m.cert < m.form)
        g = m.groupby(["b", "y"]).agg(inf=("inf", "first"), knew=("knew", "any"), apts=("apt", "nunique"), units=("units", "first"))
        r = {}
        for n, d in (("owner signed for the repair before filing", g[g.knew]), ("no signature before filing", g[~g.knew])):
            z = (d.inf == 0).values
            q = np.quantile([np.random.default_rng(i).choice(z, len(z)).mean() for i in range(1000)], [.025, .975])
            r[n] = [round(float(z.mean()), 4), *q.round(3).tolist(), len(d)]
        r["form names fewer apartments than the city found (0 included)"] = [round(float((g.inf < g.apts).mean()), 4), len(g)]
        a = f.sort_values("filed").drop_duplicates(["b", "y"], keep="last").set_index(["b", "y"]).inf
        w = v.groupby(["b", "y"]).size().reset_index()
        w = w[w.y.isin(B.YEARS[part])]
        r["last form at any time says 0"] = [round(float((a.reindex(pd.MultiIndex.from_frame(w[["b", "y"]].astype(int))).dropna() == 0).mean()), 4)]
        r["violations by year"] = v.groupby("y").agg(n=("id", "size"), b=("b", "nunique")).to_dict("index")
        # found again: the same apartment or another one
        nx = v[v.seen.dt.month.between(2, 10)].assign(y=lambda d: d.y - 1)[["b", "y", "apt"]].drop_duplicates().merge(v[["b", "y", "apt"]].drop_duplicates().rename(columns={"apt": "old"}), on=["b", "y"])
        nx = nx[nx.y.isin(B.YEARS[part])]
        s = nx.assign(same=nx.apt == nx.old).groupby(["b", "y"]).agg(same=("same", "any"), other=("same", lambda t: (~t).any()))
        nn = nx.assign(same=nx.apt == nx.old).groupby(["b", "y", "apt"]).same.any()
        r["found again: apartments that are the same one"] = [round(float(nn.mean()), 3), len(nn)]
        r["size of the buildings with a record, middle"] = float(g.units.median())
        R[part] = r
        print(part)
        for i, j in r.items():
            print("  ", i, j)
    (B.OUT / "break.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
