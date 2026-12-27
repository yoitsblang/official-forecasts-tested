"""F357 attacks: can the cliff on the hold day and the 'already gone' shares be made to go away? python -m augur.lostdog_break"""
import json

import numpy as np
import pandas as pd

from augur import lostdog as L

P = [n for n in L.PLACES if n != "Riverside"]; out = {}
line = lambda d: dict(n=len(d), hold=L.holdday(L.curve(d))[0], gone={k: round(float(L.net(d)[k]), 3) for k in (3, 5, 7, 10)})


def unfinished(n):
    """Dogs with no exit in the file: counted as still there instead of left out."""
    if n == "Austin": return None
    x = pd.read_parquet(L.D / f"{n}_exam.parquet"); x = x[(x.intake_type.str.upper() == "STRAY") & x.day_out.isna()].drop_duplicates(["id", "day_in"]); return pd.DataFrame(dict(day=400, owner=False, dead=False, m=x.day_in.str[:7], t=pd.to_datetime(x.day_in.str[:10])))


if __name__ == "__main__":
    for n in P:
        d = L.load(n, "exam"); d = d[d.t < "2025-04-01"] if n == "Austin" else d; r = dict(base=line(d)); u = unfinished(n)
        if u is not None: r["unfinished still there"] = line(pd.concat([d, u], ignore_index=True)) | dict(added=len(u))
        r["foster not an exit"] = line(d[~d.outcome_type.str.upper().str.contains("FOSTER", na=False)])
        r["alive exits only"] = line(d[~d.dead]); r["first stay of each dog"] = line(d.sort_values("t").drop_duplicates("id")); r["left the first day out"] = line(d[d.day >= 1]); r["2025"], r["2026"] = line(d[d.t < "2026-01-01"]), (line(d[d.t >= "2026-01-01"]) if (d.t >= "2026-01-01").sum() > 100 else None)
        if n == "Dallas":
            a = L.dallas("exam"); r["no puppies (hold above 0)"] = line(a[a.due > 0]); r["chip"], r["no chip"] = line(a[(a.chip == 1) & (a.due > 0)]), line(a[(a.chip == 0) & (a.due > 0)]); g = a[a.due > 0]; ex = g[~g.owner]; r["others' exits before the end of the hold"] = float((ex.day < ex.due).mean()); r["on the day itself"] = float((ex.day == ex.due).mean())
            s = g[g.day >= g.due]; r["of dogs still there on that day, gone to others that day"] = float(((s.day == s.due) & ~s.owner).mean())
        out[n] = r; print("==", n); [print("  ", k, v) for k, v in r.items()]
    (L.R / "break.json").write_text(json.dumps(out, indent=1), encoding="utf8")
