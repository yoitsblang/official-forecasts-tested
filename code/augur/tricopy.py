"""Toxics Release Inventory: how often does a factory report exactly last year's number?

python -m augur.tricopy
Files: EPA TRI basic data files 2019 to 2025 (data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/<year>_US/csv).
No factory is named.
"""
import json
from pathlib import Path
from .paths import DATA

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILES = DATA / "tri"
NAMES = {"YEAR": "year", "TRIFD": "f", "TRI CHEMICAL/COMPOUND ID": "c", "FORM TYPE": "form", "UNIT OF MEASURE": "unit",
         "INDUSTRY SECTOR": "sector", "ON-SITE RELEASE TOTAL": "t", "8.9 - PRODUCTION RATIO": "ratio"}


def load():
    out = []
    for y in range(2019, 2026):
        head = {h: h.split(". ", 1)[-1] for h in pd.read_csv(FILES / f"{y}.csv", nrows=0).columns}
        use = {h: NAMES[n] for h, n in head.items() if n in NAMES}
        parts = [h for h, n in head.items() if n.startswith(("5.1 ", "5.2 ", "5.3 ", "5.4", "5.5"))]
        x = pd.read_csv(FILES / f"{y}.csv", usecols=list(use) + parts, dtype={h: str for h, n in use.items() if n in "fc"})
        # for small releases a factory may tick a range; EPA fills in its middle (5, 250 or 750 pounds)
        x["range"] = x[parts].isin([5, 250, 750]).any(axis=1)
        out.append(x.drop(columns=parts).rename(columns=use))
    d = pd.concat(out)
    return d[(d.form == "R") & (d.unit == "Pounds")].drop_duplicates(["year", "f", "c"], keep=False)


def text(v):
    return f"{v:.6g}"


def digits(v):
    return len(text(v).replace(".", "").strip("0"))


def step(v):
    t = text(v)
    return 10.0 ** -len(t.split(".")[1]) if "." in t else 10.0 ** (len(t) - len(t.rstrip("0")))


def main():
    d = load()
    old = d[["year", "f", "c", "t"]].assign(year=d.year + 1).rename(columns={"t": "before"})
    m = d.merge(old, on=["year", "f", "c"])
    m = m[(m.t >= 100) & (m.before >= 100) & (m.t % 250 != 0)]
    m = m[m.t.map(digits) >= 3].copy()
    m["same"] = m.t == m.before
    r = pd.to_numeric(m.ratio, errors="coerce")
    m["off10"], m["off25"] = (r > 0) & ((r < 0.9) | (r > 1.1)), (r > 0) & ((r < 0.75) | (r > 1.25))
    near = ((m.t - m.before).abs() / m.t.map(step)).round(3) == 1
    everything = [len(m), int(m.same.sum())]
    keep = ~m["range"]
    m, near = m[keep], near[keep]
    s, runs = m[m.same], {}
    for _, x in s.groupby(["f", "c"]):
        best = n = 0
        last = None
        for y in sorted(x.year):
            n = n + 1 if last == y - 1 else 1
            best, last = max(best, n), y
        runs[best] = runs.get(best, 0) + 1
    r = pd.to_numeric(m.ratio, errors="coerce")
    bands = {"half to 0.9": (r >= 0.5) & (r < 0.9), "0.9 to 1.1, not 1": r.between(0.9, 1.1) & (r != 1), "exactly 1": r == 1, "1.1 to 2": (r > 1.1) & (r <= 2)}
    out = {"pairs and repeats before taking out ticked ranges": everything, "repeat share by production ratio": {k: round(m.same[b].mean(), 4) for k, b in bands.items()},
           "pairs": len(m), "same": len(s), "share": round(m.same.mean(), 4), "one step off": int(near.sum()),
           "same, production off by over 10%": int(s.off10.sum()), "over 25%": int(s.off25.sum()),
           "not same, share off by over 10%": round(m[~m.same].off10.mean(), 3),
           "by year": {int(y): [len(x), int(x.same.sum()), int((x.same & x.off10).sum())] for y, x in m.groupby("year")},
           "longest run of repeats, factory and chemical": dict(sorted(runs.items())), "factories": int(s.f.nunique()),
           "by sector": {k: [len(x), int(x.same.sum())] for k, x in m.groupby("sector") if x.same.sum() >= 50}}
    (ROOT / "research/tricopy/count.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
