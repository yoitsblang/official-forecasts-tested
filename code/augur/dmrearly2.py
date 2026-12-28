"""F408 part C, all years, with the kind of plant. python -m augur.dmrearly2"""
import glob, re, zipfile
import numpy as np, pandas as pd
from .dmrcopy import D


def kinds():
    z = zipfile.ZipFile(D + "npdes_downloads.zip"); f = pd.read_csv(z.open("ICIS_PERMITS.csv"), dtype=str, encoding="latin-1", usecols=["EXTERNAL_PERMIT_NMBR", "VERSION_NMBR", "FACILITY_TYPE_INDICATOR", "PERMIT_NAME", "AGENCY_TYPE_CODE"])
    f["v"] = pd.to_numeric(f.VERSION_NMBR, errors="coerce"); return f.sort_values("v").drop_duplicates("EXTERNAL_PERMIT_NMBR").set_index("EXTERNAL_PERMIT_NMBR")  # version 0 is the newest


if __name__ == "__main__":
    F = kinds(); T = []
    for q in sorted(glob.glob(D + "early_20*.csv")): t = pd.read_csv(q); t["year"] = int(re.search(r"early_(\d+)", q).group(1)); T.append(t[t.early])
    t = pd.concat(T); t["kind"] = t.permit.map(F.FACILITY_TYPE_INDICATOR); t["name"] = t.permit.map(F.PERMIT_NAME); t["date"] = t.end.map(lambda v: pd.Timestamp.fromordinal(int(v)).date()); t["days"] = -t.latest; t.to_csv(D + "early_all.csv", index=False); print(F.FACILITY_TYPE_INDICATOR.value_counts().to_dict()); t = t[t.days <= 31]
    for n, d in (("all", t), ("public plants (POTW)", t[t.kind == "POTW"]), ("public plants with monthly average flow", t[(t.kind == "POTW") & t.flow])): print(n, "\n", d.groupby("year").agg(reports=("n", "size"), permits=("permit", "nunique"), week=("days", lambda v: (v >= 7).sum()), half=("days", lambda v: (v >= 15).sum()), numbers=("n", "sum")).to_string())
    p = t[(t.kind == "POTW") & t.flow]; print("public, all years", len(p), "permits", p.permit.nunique(), "in 3+ years", (p.groupby("permit").year.nunique() >= 3).sum()); print(p.groupby(["permit", "name"]).size().sort_values(ascending=False).head(15).to_string()); print(p.sort_values("n", ascending=False).head(15)[["permit", "name", "date", "days", "n", "prev", "next"]].to_string()); print(t[t.permit.str[:2] == "CT"].groupby(["permit", "name", "kind"]).agg(k=("n", "size"), most=("days", "max")).to_string())
