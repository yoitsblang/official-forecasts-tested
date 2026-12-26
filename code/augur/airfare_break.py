"""F342, later look, not part of the test: does the table by destination beat simple habits?   python -m augur.airfare_break"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import airfare as A


def main():
    x = pd.read_parquet(A.D / "x.parquet"); f = A.follow(x); f = f[f.q >= 2022 * 4].copy(); k = ["area", "dest", "q"]; c = A.choice(x[x.q >= 2022 * 4])
    # habit: of the airports that serve the place now, the one that was most often the cheapest of the area a year before (all destinations)
    w = f.groupby(["area", "q", "pick"]).size().rename("wins").reset_index(); m = f[f.q >= 2023 * 4][k + ["pick", "now", "busy", "busyap", "best", "name", "miles"]].merge(c[k + ["ap", "fare", "pax"]], on=k).merge(w, left_on=["area", "q", "ap"], right_on=["area", "q", "pick"], how="left", suffixes=("", "_w")); m["wins"] = m.wins.fillna(0)
    h = m.sort_values(["wins", "pax"]).groupby(k).tail(1).set_index(k); r = lambda v: round(float(v), 3); o = lambda h: dict(n=len(h), table_still=r((h.now <= h.best + 1e-9).mean()), habit_still=r((h.fare <= h.best + 1e-9).mean()), busiest_still=r((h.busy <= h.best + 1e-9).mean()), any_one=r((1 / h.n).mean()), above_best=dict(table=r((h.now - h.best).mean()), habit=r((h.fare - h.best).mean()), busiest=r((h.busy - h.best).mean())))
    h["n"] = m.groupby(k).size(); O = dict(all=o(h), area={a: o(v) for a, v in h.groupby("name") if len(v) >= 100})
    d = h[h.pick != h.ap]; O["where they differ"] = o(d)
    # weight by travelers, and one area pair only once
    p = m.groupby(k).pax.sum().reindex(h.index); O["by travelers"] = dict(table_still=r(np.average(h.now <= h.best + 1e-9, weights=p)), other_airport=r(np.average(h.pick != h.busyap, weights=p)))
    s = h[h.pick != h.busyap]; O["by travelers"]["saves_when_other"] = r(np.average(s.busy - s.now, weights=p.loc[s.index]))
    Path("research/airfare/break.json").write_text(json.dumps(O, indent=1), encoding="utf8"); return O


if __name__ == "__main__":
    for a, b in main().items(): print(a, b if a != "area" else ""); a == "area" and [print("   ", i, j) for i, j in b.items()]
