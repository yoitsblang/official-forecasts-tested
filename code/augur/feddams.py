"""High-hazard dams owned by the federal government: last inspection against their own schedule.

python -m augur.feddams
File: National Inventory of Dams, nation.csv (nid.sec.usace.army.mil/api/nation/csv). No dam is named.
"""
import json
from pathlib import Path
from .paths import DATA

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILE = DATA / "nid/nation.csv"
NOW = pd.Timestamp("2026-12-29")


def main():
    d = pd.read_csv(FILE, skiprows=1, dtype=str, low_memory=False)
    d = d[(d["Hazard Potential Classification"] == "High") & (d["Is Associated Structure?"] != "Yes")].copy()
    d["last"] = pd.to_datetime(d["Last Inspection Date"], errors="coerce")
    d["every"] = pd.to_numeric(d["Inspection Frequency"], errors="coerce")
    age = (NOW - d["last"]).dt.days / 365.25
    d["behind"], d["over5"], d["none"] = (d.every > 0) & (age > d.every + 1), age > 5, d["last"].isna()
    d["new"] = pd.to_datetime(d["Data Last Updated"], errors="coerce").dt.year == NOW.year

    def row(x):
        return {"dams": len(x), "behind": int(x.behind.sum()), "over 5 years": int(x.over5.sum()), "no date": int(x.none.sum()),
                "no emergency plan": int((x["EAP Prepared"] == "No").sum()), "newest": str(x["last"].max())[:10],
                "behind, but record changed in 2026": int((x.behind & x.new).sum())}

    fed = d[d["Primary Owner Type"] == "Federal"]
    out = {"federal": row(fed),
           "by agency": {k: row(x) for k, x in fed.groupby("Federal Agency Owners") if len(x) >= 10},
           "by owner": {k: row(x) for k, x in d.groupby("Primary Owner Type")}}
    (ROOT / "research/dams/count.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
