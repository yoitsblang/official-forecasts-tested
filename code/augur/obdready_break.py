"""F365: tries to break the miles-until-ready result (exam half, July-December 2025). python -m augur.obdready_break"""
import json
from pathlib import Path
import pandas as pd
from .obdready import load, miles_for, GM, TOY

a = load("exam"); a = a[a.known].copy(); a["mk"] = a.make.str.upper(); f = a[a["first"]]; pc = lambda s: round(100 * float(s.mean()), 1) if len(s) else None
near = lambda q: q[q.mi.between(50, 150)]
def line(q): n = near(q); return dict(all=[len(n), pc(n.x)], gm=[int(n.mk.isin(GM).sum()), pc(n[n.mk.isin(GM)].x)], toyota=[int(n.mk.isin(TOY).sum()), pc(n[n.mk.isin(TOY)].x)], m90_gm=miles_for(q[q.mk.isin(GM)]), m90_toyota=miles_for(q[q.mk.isin(TOY)]), m90_all=miles_for(q))
R = {"first tests": line(f), "retests": line(a[~a["first"]]), "no trouble code": line(f[~f.dtc]), "state lanes": line(f[f.state]), "private garages": line(f[~f.state])}
for lo, hi in ((2001, 2009), (2010, 2014), (2015, 2019), (2020, 2026)): R[f"model years {lo}-{hi}"] = line(f[f.yr.between(lo, hi)])
for ms, nm in (((7, 8, 9), "July-September"), ((10, 11, 12), "October-December")): R[nm] = line(f[f.d.dt.month.isin(ms)])
# same model year and nearly the same miles and starts: GM and Toyota cars drawn to match
n = near(f[f.mk.isin(GM + TOY)]).copy(); n["g"] = n.mk.isin(GM); n["cell"] = n.yr.astype(int).astype(str) + "_" + pd.cut(n.mi, [49, 75, 100, 125, 150]).astype(str) + "_" + pd.cut(n.w, [-1, 4, 9, 15, 300]).astype(str)
c = n.groupby(["cell", "g"]).x.agg(["size", "mean"]).unstack(); c = c.dropna(); w = c["size"].min(axis=1); R["same year, miles and starts"] = dict(cells=len(c), gm=round(100 * float((c["mean"][True] * w).sum() / w.sum()), 1), toyota=round(100 * float((c["mean"][False] * w).sum() / w.sum()), 1), cars=int(w.sum()))
# by starts instead of miles
S = {}
for nm, q in (("all", f), ("gm", f[f.mk.isin(GM)]), ("toyota", f[f.mk.isin(TOY)])): S[nm] = {str(k): [len(z), pc(z.x)] for k, z in q.groupby(pd.cut(q.w, [-1, 1, 3, 5, 8, 12, 20, 40, 100]), observed=True)}
R["by starts"] = S
# which mix of miles and starts gives nine of ten, all makes
R["miles by starts"] = {f"{a_}-{b_} mi": {f"{c_}-{d_}": [int(len(z := f[f.mi.between(a_, b_) & f.w.between(c_, d_)])), pc(z.x)] for c_, d_ in ((0, 3), (4, 6), (7, 10), (11, 20), (21, 60))} for a_, b_ in ((26, 50), (51, 100), (101, 200), (201, 400), (401, 800))}
R["gm miles by starts"] = {f"{a_}-{b_} mi": {f"{c_}-{d_}": [int(len(z := f[f.mk.isin(GM) & f.mi.between(a_, b_) & f.w.between(c_, d_)])), pc(z.x)] for c_, d_ in ((0, 6), (7, 14), (15, 30), (31, 90))} for a_, b_ in ((51, 100), (101, 200), (201, 400), (401, 800))}
# what is still open in cars turned away at 50-150 miles
z = near(f); z = z[z.x]; R["open in those turned away"] = {k: pc(z[c + "_mon_res"].eq("X")) for k, c in (("fuel vapor", "evap_sys"), ("catalyst", "catalyst"), ("oxygen sensor", "oxy_sens"), ("sensor heater", "htd_oxy_sns"), ("EGR", "egr_sys"))}
Path("research/obdready/break.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
for k, v in R.items(): print(k, v)
