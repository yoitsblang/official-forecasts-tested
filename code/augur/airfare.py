"""F342: which nearby airport is really cheaper?   python -m augur.airfare load | practice | exam
Source: US Department of Transportation, Consumer Airfare Report, Table 1a (airport pairs), data.transportation.gov tfrh-tu9e."""
import json, sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "airfare"; LOW = {"NK", "F9", "G4", "SY", "MX", "XP"}      # seats sold without a cabin bag or with a fee for it


def load():
    """Long form: one row per area, airport, destination and quarter. Both ends of a pair can be the area with the choice."""
    t = pd.read_csv(D / "raw/t1a.csv", low_memory=False); t.columns = [c.lower() for c in t.columns]; O = []
    for a, b in ((1, 2), (2, 1)): O.append(pd.DataFrame({"area": t[f"citymarketid_{a}"], "name": t[f"city{a}"], "ap": t[f"airport_{a}"], "dest": t[f"citymarketid_{b}"], "dname": t[f"city{b}"], "dap": t[f"airport_{b}"], "q": t.year * 4 + t.quarter - 1, "miles": t.nsmiles, "pax": t.passengers, "fare": t.fare, "big": t.carrier_lg, "bshare": t.large_ms, "low": t.carrier_low, "lshare": t.lf_ms, "lfare": t.fare_low}))
    x = pd.concat(O, ignore_index=True); x = x[x.fare.between(20, 2000) & (x.pax > 0)]; w = x.pax * x.fare
    # several airports at the other end: one average fare per airport of the area
    g = x.assign(w=w, nob=x.pax * np.minimum(1, np.where(x.big.isin(LOW), x.bshare, 0) + np.where(x.low.isin(LOW) & (x.low != x.big), x.lshare, 0))).groupby(["area", "ap", "dest", "q"]).agg(name=("name", "last"), dname=("dname", "last"), miles=("miles", "mean"), pax=("pax", "sum"), w=("w", "sum"), nob=("nob", "sum"), low=("low", "last"), big=("big", "last")).reset_index(); g["fare"] = g.w / g.pax; g["nobag"] = g.nob / g.pax; g = g.drop(columns=["w", "nob"]); g = g[g.pax >= 10]; g.to_parquet(D / "x.parquet"); return g


def choice(x):
    """Only area, destination, quarter with two airports or more. rank 0 = cheapest; busiest = most passengers."""
    k = ["area", "dest", "q"]; x = x[x.groupby(k).ap.transform("size") >= 2].copy(); x["busy"] = x.pax == x.groupby(k).pax.transform("max"); x["best"] = x.fare == x.groupby(k).fare.transform("min"); return x


def follow(x, col="fare", back=4):
    """For each choice: the airport that was cheapest `back` quarters ago; its fare now against the busiest airport now, against the passenger mean of the others, against the best now."""
    x = choice(x); k = ["area", "dest", "q"]; p = x[["area", "dest", "q", "ap", col, "pax"]].assign(q=lambda d: d.q + back).rename(columns={col: "then", "pax": "pthen"}); m = x.merge(p, on=["area", "dest", "q", "ap"]); m = m[m.groupby(k).ap.transform("size") >= 2]
    m = m.sort_values(k + ["then"]); m["r"] = m.groupby(k).cumcount(); g = m.groupby(k); first = m[m.r == 0].set_index(k); sec = m[m.r == 1].set_index(k); busy = m.loc[g.pthen.idxmax()].set_index(k); best = g[col].min(); n = g.size()
    f = pd.DataFrame({"name": first.name, "dname": first.dname, "miles": first.miles, "pick": first.ap, "now": first[col], "gap": sec.then - first.then, "second": sec[col], "busy": busy[col], "busyap": busy.ap, "busythen": busy.then, "best": best, "n": n, "pax": g.pax.sum(), "others": (g.apply(lambda v: v[col].sum()) - first[col]) / (n - 1), "nobag": first.nobag, "busynobag": busy.nobag}).reset_index(); f["still"] = f.now <= f.best + 1e-9; return f


GAP = [-1, 10, 20, 30, 60, 5000]; GN = ["under 10", "10 to 20", "20 to 30", "30 to 60", "60 and more"]; BAG = 45


def share(v):
    d = v.busy - v.now; o = v.pick != v.busyap; r = lambda z: round(float(z), 3); return dict(n=len(v), still=r(v.still.mean()), other_airport=r(o.mean()), saves_when_other=r(d[o].mean()) if o.any() else None, saves_middle_when_other=r(d[o].median()) if o.any() else None, dearer_when_other=r((d[o] < 0).mean()) if o.any() else None, saves=r(d.mean()), against_others=r((v.others - v.now).mean()), possible=r((v.busy - v.best).mean()), fare=r(v.busy.mean()))


def smooth(x):
    """Another rule: the mean fare of four quarters (four to seven quarters ago) instead of one quarter."""
    k = ["area", "dest", "ap"]; O = [x[k + ["q", "fare"]].assign(q=x.q + i) for i in range(4)]; m = pd.concat(O).groupby(k + ["q"]).fare.agg(["mean", "size"]).reset_index(); m = m[m["size"] == 4].rename(columns={"mean": "past"}); return x.merge(m[k + ["q", "past"]], on=k + ["q"], how="inner")


def rank(x, a, b):
    """Share still cheapest and money saved by the one-quarter rule and the four-quarter rule, on the same choices."""
    y = smooth(x); k = ["area", "dest", "q"]; p = y.assign(q=y.q + 4)[k + ["ap", "past", "fare", "pax"]].rename(columns={"fare": "then", "pax": "pthen"}); m = choice(x)[(lambda d: (d.q >= a) & (d.q < b))].merge(p, on=k + ["ap"]); m = m[m.groupby(k).ap.transform("size") >= 2]; O = {}
    for n, c in (("one quarter", "then"), ("four quarters", "past")): g = m.loc[m.groupby(k)[c].idxmin()]; best = m.groupby(k).fare.transform("min").loc[g.index]; O[n] = dict(n=len(g), still=round(float((g.fare <= best + 1e-9).mean()), 3), above_best=round(float((g.fare - best).mean()), 2))
    return O


def facts(x, a, b):
    """x: all quarters up to the end; choices of quarters a to b."""
    f = follow(x); f = f[(f.q >= a) & (f.q < b)]; h = x.assign(fare=x.fare + BAG * x.nobag); z = follow(h); z = z[(z.q >= a) & (z.q < b)]; hub = f[f.pick != f.busyap]
    ranks = f.groupby(["name", "pick"]).size().sort_values(ascending=False); O = dict(all=share(f), by_gap={k: share(v) for k, v in f.groupby(pd.cut(f.gap, GAP, labels=GN), observed=True)}, area={k: share(v) for k, v in f.groupby("name") if len(v) >= 100}, with_bag=share(z), short=share(f[f.miles < 750]), long=share(f[f.miles >= 1500]), rules=rank(x, a, b), picks={f"{k[0]} | {k[1]}": int(n) for k, n in ranks.head(30).items()})
    O["by_gap, other airport only"] = {k: share(v) for k, v in hub.groupby(pd.cut(hub.gap, GAP, labels=GN), observed=True)}; O["years"] = {str(k): share(v) for k, v in f.groupby(f.q // 4)}; O["two years back"] = share((lambda w: w[(w.q >= a) & (w.q < b)])(follow(x, back=8))); return O


def practice():
    x = pd.read_parquet(D / "x.parquet"); x = x[x.q < 2023 * 4]; o = {"2015 to 2019": facts(x, 2015 * 4, 2020 * 4), "2022": facts(x, 2022 * 4, 2023 * 4), "2020 and 2021": facts(x, 2020 * 4, 2022 * 4)}; Path("research/airfare/practice.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def show(o):
    for k, v in o.items():
        if k == "claims": print(v); continue
        print("==", k); [print(" ", a, b if not isinstance(b, dict) or a in ("all", "with_bag", "short", "long", "rules", "two years back", "picks") else "") or ([print("     ", c, d) for c, d in b.items()] if a in ("by_gap", "area", "by_gap, other airport only", "years") else None) for a, b in v.items()]


def exam():
    """Once: first quarter of 2023 to second quarter of 2026."""
    x = pd.read_parquet(D / "x.parquet"); o = {"all": facts(x, 2023 * 4, 2027 * 4)}; A = o["all"]; Y = A["years"].values(); G = A["by_gap"]; Z = A["area"]; ar = lambda n: next(v for k, v in Z.items() if k.startswith(n)); ev = lambda g: all(g(v) for v in Y); C = {}
    C[1] = ev(lambda v: .72 <= v["still"] <= .85); C[2] = ev(lambda v: .48 <= v["other_airport"] <= .70); C[3] = ev(lambda v: 25 <= v["saves_when_other"] <= 55 and v["dearer_when_other"] <= .22); C[4] = .45 <= G["under 10"]["still"] <= .65 and G["30 to 60"]["still"] >= .86 and G["60 and more"]["still"] >= .92; C[5] = A["with_bag"]["saves_when_other"] >= .8 * A["all"]["saves_when_other"]
    C[6] = all(ar(n)["still"] >= .84 for n in ("Dallas", "Chicago", "Houston")); ny = ar("New York")["still"]; C[7] = .45 <= ny <= .70 and all(ny <= v["still"] for v in Z.values() if v["n"] >= 400); C[8] = ar("San Francisco")["other_airport"] >= .65 and ar("San Francisco")["saves_when_other"] >= 30; C[9] = .66 <= A["two years back"]["still"] <= .80; C[10] = A["short"]["still"] - A["long"]["still"] >= .04
    o["claims"] = {k: bool(v) for k, v in C.items()}; Path("research/airfare/exam.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


if __name__ == "__main__":
    if sys.argv[1] == "load": g = load(); print(len(g), g.q.min() // 4, g.q.max() // 4, g.q.max() % 4 + 1); print(g.groupby("q").size().tail(8)); print(choice(g[g.q == g.q.max()]).groupby("name").agg(ap=("ap", lambda v: sorted(set(v))), n=("dest", "nunique")).sort_values("n", ascending=False).head(30).to_string())
    if sys.argv[1] == "practice": show(practice())
    if sys.argv[1] == "exam": show(exam())
