"""F576: recompute Connecticut's school scores from the table's own rules."""
import re, pandas as pd, numpy as np
P = "AUGUR_DATA/filedoctor/data_ct_gov/csv/h28j-iix5.csv"


def load():
    d = pd.read_csv(P, dtype=str)
    for c in d.columns:
        if re.search("point|rate$|pct|hurdle|gap$|diff", c): d[c + "_n"] = pd.to_numeric(d[c].str.replace(r"[%,]", "", regex=True), errors="coerce")
    return d


def pairs(d):
    pts = [c for c in d.columns if re.fullmatch(r"ind.*points", c) and "possible" not in c]
    out = []
    for p in pts:
        b = p[:-6]
        for q in (b + "possiblepoints", b + "pointspossible"):
            if q in d.columns: out.append((b, p, q)); break
    return out


if __name__ == "__main__":
    d = load(); pr = pairs(d); print(len(d), len(pr), [b for b, _, _ in pr])
    d["s"] = d[[p + "_n" for _, p, _ in pr]].sum(axis=1); d["q"] = d[[q + "_n" for _, _, q in pr]].sum(axis=1)
    x = d[d.totalpoints_n.notna()]; e = (x.s - x.totalpoints_n).round(2); f = (x.q - x.totalpossiblepoints_n).round(2)
    print("rows with total", len(x)); print("points diff", (e.abs() <= .5).mean(), (e.abs() <= 1).mean()); print("possible diff", (f.abs() <= .5).mean())
    r = (x.totalpoints_n / x.totalpossiblepoints_n * 100 - x.outcomeratepct_n); print("score", (r.abs() <= .06).mean(), r.abs().max())
    x = x.assign(e=e, f=f, r=r); y = x.groupby("schoolyear").agg(n=("e", "size"), pts=("e", lambda v: (v.abs() > 1).sum()), pos=("f", lambda v: (v.abs() > .5).sum()), sc=("r", lambda v: (v.abs() > .1).sum())); print(y)
    print(x[(e.abs() > 1) | (f.abs() > .5) | (r.abs() > .1)][["schoolyear", "category", "totalpoints", "s", "totalpossiblepoints", "q", "outcomeratepct", "r"]].head(25).to_string())


def category(d, score):
    """1 from 85, 2 from 70, 3 below; one step down for a flag (gap, or under 95% tested), never two. 4 and 5 are set by other rules."""
    base = pd.cut(score.round(6), [-1, 70, 85, 999], right=False, labels=[3, 2, 1]).astype(int)
    down = ((d.achievementgapflag == "1") | (d.gradgapflag == "1") | (d.ind3partrateflag == "1")).astype(int)
    return (base + down * (base < 3)).clip(upper=3)
