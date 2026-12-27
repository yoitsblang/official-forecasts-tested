"""F362: what a free complaint to Connecticut's Insurance Department brings.
python -m augur.ctinsure practice|exam      plan: research/ctinsure/PLAN.md"""
import json
import subprocess
import sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "ctinsure"
DATA = DATA / "ctinsure"
KIND = [("car", r"private passenger|motorcycle|motorhome"), ("home", r"homeowner|condo|dwelling|mobile home"), ("renters", r"renter"), ("travel", r"travel"), ("pet", r"\bpet\b"),
        ("dental", r"dental"), ("disability and long-term care", r"long term care|disability"), ("life and annuity", r"life|annuit"), ("health", r"a & h|health|medicare"), ("business", r"commercial|workers|liability|business")]
WHY = [("not medically necessary", r"medical(?:ly)? necess|external review|utilization|experimental"), ("cancelled or not renewed", r"cancel|nonrenew|non-renew|rescission|terminat"), ("denied", r"denial|denied"),
       ("late", r"delay|no response"), ("paid too little", r"unsatisfactory|cash value|low|co-pay|out of network|loss of use|offer|appraisal|total loss|diminished"),
       ("price or bill", r"premium|rate|rating|refund|billing|surcharge"), ("adjuster or handling", r"adjuster|handling|procedure")]
DOCTOR = r"provider|credential|cpt code|recoupment|recoding|bundling"


def first(texts, rules, other):
    t = texts.str.lower()
    r = pd.Series(other, index=texts.index)
    for n, p in reversed(rules):
        r[t.str.contains(p, regex=True, na=False)] = n
    return r


def load(part):
    x = pd.read_csv(DATA / f"{part}.csv")
    x["opened"], x["closed"] = pd.to_datetime(x.opened), pd.to_datetime(x.closed)
    lo, hi = {"practice": ("2022-01-01", "2025-01-01"), "exam": ("2025-01-01", "2026-07-01")}[part]
    x = x[(x.opened >= lo) & (x.opened < hi) & (x.status == "Closed")]
    j = lambda s: " | ".join(sorted(set(s.dropna().astype(str))))
    x["company"] = x.company.str.strip()
    g = x.groupby(["file_no", "company"]).agg(opened=("opened", "first"), closed=("closed", "max"), cov=("coverage", j), sub=("subcoverage", j), reason=("reason", j), why=("subreason", j), disp=("disposition", j), concl=("conclusion", j), money=("recovery", "max")).reset_index()
    g["kind"] = first(g["cov"] + " | " + g["sub"], KIND, "other")
    g["what"] = first(g.why, WHY, "something else")
    g["doctor"] = g.why.str.lower().str.contains(DOCTOR, regex=True) | g.concl.str.contains("Provider Issue")
    g["y"] = (g.money.fillna(0) > 0).astype(float)
    g["days"] = (g.closed - g.opened).dt.days
    return g


WON = r"Claim Paid|Coverage Granted|Additional Money Received|Premium Refund|Policy Restored|Voluntary Reconsideration|Claim Reopened"


def people(g):
    """customers' own complaints (not those of doctors about contracts), with a second outcome: it went the customer's way"""
    g = g[~g["doctor"]].copy()
    g["won"] = ((g.y > 0) | g.concl.str.contains(WON) | g.disp.str.contains("Overturned|Compromised|Claim Reopened")).astype(float)
    return g


def company_test(a, b, y, pull=30):
    """does the insurer's own past add to kind and reason? a = earlier, b = later complaints"""
    m = a.groupby("kind")[y].mean()
    c = a.groupby(["kind", "what"])[y].agg(["sum", "size"])
    c["p"] = (c["sum"] + pull * c.index.get_level_values(0).map(m)) / (c["size"] + pull)
    base = lambda d: pd.Series(pd.MultiIndex.from_frame(d[["kind", "what"]]).map(c.p), index=d.index).astype(float).fillna(d.kind.map(m)).astype(float).fillna(a[y].mean())
    ra = a.assign(e=a[y] - base(a)).groupby(["company", "kind"]).e.agg(["sum", "size"])
    lift = ra["sum"] / (ra["size"] + pull)
    p0 = base(b)
    p1 = (p0 + pd.Series(pd.MultiIndex.from_frame(b[["company", "kind"]]).map(lift), index=b.index).astype(float).fillna(0)).clip(.003, .97)
    k = b.kind.map(m).astype(float).fillna(a[y].mean())
    return k, p0, p1


def closer(p, q, y, n=600, seed=1):
    a, c = ((p - y) ** 2).values, ((q - y) ** 2).values
    r = np.random.default_rng(seed)
    s = [1 - a[i].mean() / c[i].mean() for i in (r.integers(0, len(a), len(a)) for _ in range(n))]
    return [round(float(1 - a.mean() / c.mean()), 4), *[round(float(z), 4) for z in np.quantile(s, [.025, .975])]]


def study(part):
    g = people(load(part))
    R = {"complaints": len(g)}
    z = g[g.money > 0].groupby(["kind", "what"]).money.median()
    t = g.groupby(["kind", "what"]).agg(n=("y", "size"), money=("y", "mean"), won=("won", "mean"), days=("days", "median")).join(z.rename("middle"))
    R["table"] = {f"{a} / {b}": {k: (None if pd.isna(v) else round(float(v), 4)) for k, v in r.items()} for (a, b), r in t.iterrows() if r["n"] >= 25}
    R["kinds"] = {k: [len(d), round(float(d.y.mean()), 4), round(float(d.won.mean()), 4), float(d.days.median()), float(d[d.y > 0].money.median())] for k, d in g.groupby("kind")}
    s = lambda a, b, c="money": float(t.loc[(a, b), c])
    c = g[g.kind.isin(["car", "home"]) & g.what.isin(["late", "denied"])]
    q = c.groupby(["kind", "company", "what"]).y.agg(["mean", "size"]).unstack().dropna()
    w = q["size"].min(axis=1)
    R["same insurer, late and denied"] = same = {k: [round(float((q.loc[k]["mean"][o] * w.loc[k]).sum() / w.loc[k].sum()), 4) for o in ("late", "denied")] + [int(w.loc[k].sum())] for k in ("car", "home")}
    r = np.random.default_rng(1)
    R["late minus denied, range"] = {k: [round(float(v), 3) for v in np.quantile([a[r.integers(0, len(a), len(a))].mean() - b[r.integers(0, len(b), len(b))].mean() for _ in range(1000)], [.025, .975])]
                                     for k in ("car", "home") for a, b in [(g[(g.kind == k) & (g.what == "late")].y.values, g[(g.kind == k) & (g.what == "denied")].y.values)]}
    old = people(load("practice"))
    a = old if part == "exam" else old[old.opened < "2024"]
    b = g if part == "exam" else g[g.opened >= "2024"]
    k, p0, p1 = company_test(a, b, "y")
    R["reason against kind"], R["insurer added"] = closer(p0, k, b.y), closer(p1, p0, b.y)
    f = pd.DataFrame({"p": p0, "y": b.y}).groupby(pd.qcut(p0.rank(method="first"), 5, labels=False)).mean()
    R["stated and seen"] = f.round(4).values.tolist()
    m = {x: s(x, "late", "middle") for x in ("car", "home")}
    R["claims"] = {i: bool(v) for i, v in {
        1: s("car", "late") >= .18 and s("car", "late") >= 1.8 * s("car", "denied"), 2: s("home", "late") >= .16 and s("home", "late") >= 2 * s("home", "denied"),
        3: all(v[0] >= 1.6 * v[1] for v in same.values()), 4: s("health", "denied") >= .35 and s("health", "not medically necessary") < .06,
        5: 1500 <= m["car"] <= 4500 and 5000 <= m["home"] <= 15000, 6: all(20 <= R["kinds"][x][3] <= 42 for x in ("car", "home", "health")),
        7: R["reason against kind"][0] >= .03 and R["reason against kind"][1] > 0, 8: R["insurer added"][0] < .015,
        9: s("health", "cancelled or not renewed", "won") >= .45 and max(s(x, "cancelled or not renewed", "won") for x in ("car", "home")) < .2,
        10: max(abs(x - y) for x, y in R["stated and seen"]) <= .08}.items()}
    for i, j in R.items():
        if i == "table":
            print(t[t.n >= 25].round(3).to_string())
        else:
            print(i, j)
    (OUT / f"{part}.json").write_text(json.dumps(R, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "exam":
        subprocess.run(["curl", "-sS", "--fail", "-m", "300", "-A", "ResearchClient/1.0", "-G", "https://data.ct.gov/resource/t64r-mt64.csv", "--data-urlencode", "$where=opened >= '2025-01-01'", "--data-urlencode", "$limit=500000", "-o", str(DATA / "exam.csv")], check=True)
    study(sys.argv[1])
