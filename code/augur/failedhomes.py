"""How soon are federally aided apartment properties inspected again after a failed inspection?

python -m augur.failedhomes
File: HUD, multifamily inspection scores (www.hud.gov/stat/mfh/inspection-scores), read as a table without header:
property number, then three groups of inspection number, score ("91a", "72c*") and date. No building is named.
"""
import json
from pathlib import Path
from .paths import DATA

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILE = DATA / "hudreac/mf_raw.pkl"
OLDER = DATA / "hudscore/all.parquet"  # HUD's older copies: August 2025, April 2026
FROM, TO, END = pd.Timestamp("2023-10-01"), pd.Timestamp("2025-07-31"), pd.Timestamp("2026-10-28")


def inspections():
    raw = pd.read_pickle(FILE).iloc[1:]
    d = pd.concat([raw[[0, a, a + 1, a + 2]].set_axis(["p", "id", "score", "day"], axis=1) for a in (3, 6, 9)])
    d["p"], d["s"] = d.p.astype(str).str.strip(), pd.to_numeric(d.score.astype(str).str.extract(r"(\d+)")[0])
    d["day"] = pd.to_datetime(d.day, errors="coerce").dt.normalize()
    return d.dropna(subset=["s", "day"]).drop_duplicates("id")[["p", "day", "s"]]


def waits(d):
    d = d.sort_values(["p", "day"]).reset_index(drop=True)
    d["next"], d["again"] = d.groupby("p").day.shift(-1), d.groupby("p").s.shift(-1)
    d["months"] = (d.next - d.day).dt.days / 30.44
    return d[(d.day >= FROM) & (d.day <= TO)]


def summary(x):
    seen = x[x.next.notna()]
    return {"inspections": len(x), "seen within 12 months": round((x.months <= 12).mean(), 3),
            "within 15 months": round((x.months <= 15).mean(), 3), "not seen by the end": int(x.next.isna().sum()),
            "middle wait, months": round(x.months.fillna(999).median(), 1), "failed again": round((seen.again < 60).mean(), 3)}


def main():
    d = inspections()
    w = waits(d)
    f = w[w.s < 60]
    old = pd.read_parquet(OLDER)
    old = old[(old.k == "mf") & old.v.isin([25, 26])]
    old = pd.DataFrame({"p": old.PROPERTY_ID.astype(str).str.replace(r"\.0$", "", regex=True), "day": old.date.dt.normalize(), "s": old.s})
    u = waits(pd.concat([d, old]).drop_duplicates(["p", "day"]))
    last = d.sort_values("day").drop_duplicates("p", keep="last")
    due = last.s.map(lambda s: 3 if s >= 90 else 2 if s >= 80 else 1)
    age = (END - last.day).dt.days / 365.25
    out = {"failed (under 60)": summary(f), "60 to 79": summary(w[(w.s >= 60) & (w.s < 80)]),
           "failed, by quarter": {str(q): [len(x), round((x.months <= 15).mean(), 2)] for q, x in f.groupby(f.day.dt.to_period("Q"))},
           "failed, with failures only in older copies": summary(u[u.s < 60]),
           "overdue by half a year or more, late October 2026": int((age > due + 0.5).sum()), "properties": len(last)}
    (ROOT / "research/failedhomes/count.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
