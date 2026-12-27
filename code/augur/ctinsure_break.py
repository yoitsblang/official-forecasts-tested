"""Attacks on F362. python -m augur.ctinsure_break"""
import json

import pandas as pd

from . import ctinsure as C


def main():
    g = pd.concat([C.people(C.load(p)) for p in ("practice", "exam")])
    g["half"] = g.opened.dt.year.astype(str) + "-" + ((g.opened.dt.month > 6) + 1).astype(str)
    R = {}
    for k in ("car", "home", "health"):
        t = g[(g.kind == k) & g.what.isin(["late", "denied"])].groupby(["half", "what"]).y.agg(["mean", "size"]).round(3).unstack()
        R[f"by half year, {k}"] = {h: [t.loc[h, ("mean", "late")], int(t.loc[h, ("size", "late")]), t.loc[h, ("mean", "denied")], int(t.loc[h, ("size", "denied")])] for h in t.index}
    h = g[(g.kind == "health") & (g.what == "late")]
    c = h.assign(new=h.opened >= "2025").groupby(["company", "new"]).y.agg(["mean", "size"]).unstack().fillna(0)
    R["health late, biggest companies, before and after"] = {i: [round(float(r[("mean", z)]), 3) for z in (False, True)] + [int(r[("size", z)]) for z in (False, True)] for i, r in c.sort_values(("size", True), ascending=False).head(6).iterrows()}
    # without the ten biggest insurers of car and home
    q = g[g.kind.isin(["car", "home"]) & g.what.isin(["late", "denied"]) & (g.opened >= "2025")]
    big = q.company.value_counts().head(10).index
    R["2025-26 without the ten biggest insurers"] = q[~q.company.isin(big)].groupby(["kind", "what"]).y.agg(["mean", "size"]).round(3).to_dict("index")
    # small sums do not count
    R["2025-26, at least 500 dollars"] = q.assign(z=q.money >= 500).groupby(["kind", "what"]).z.mean().round(3).to_dict()
    # who complains about the other driver's insurer
    q = q.assign(third=q["sub"].str.contains("Liability"))
    R["2025-26 car, liability part or own cover"] = q[q.kind == "car"].groupby(["third", "what"]).y.agg(["mean", "size"]).round(3).to_dict("index")
    # what the end was called
    for w in ("late", "denied"):
        R[f"2025-26, how it ended, {w}"] = q[q.what == w].disp.replace("", "none written").value_counts(normalize=True).head(5).round(3).to_dict()
    R["still open or closed later"] = None
    x = pd.read_csv(C.DATA / "exam.csv")
    x = x[x.opened < "2026-07"]
    R["still open or closed later"] = round(float((x.drop_duplicates("file_no").status != "Closed").mean()), 4)
    for i, j in R.items():
        print(i, j)
    (C.OUT / "break.json").write_text(json.dumps({k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in R.items()}, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
