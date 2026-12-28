"""F408 part C, stricter cut (claims C7, C8). python -m augur.dmrstrict pull <year> <zip> | count <year>"""
import csv, io, sys, zipfile
import numpy as np, pandas as pd
from .dmrcopy import D

FREQ = {"01/01", "99/99", "05/07", "07/07"}


def pull(y, path):
    q = pd.read_csv(D + f"early_{y}.csv"); P = set(q[q.early].permit); z = zipfile.ZipFile(path); n = [i for i in z.namelist() if i.lower().endswith(".csv")][0]
    f = io.TextIOWrapper(z.open(n), encoding="latin-1", newline=""); h = next(csv.reader([f.readline()])); i = h.index("EXTERNAL_PERMIT_NMBR"); out = []
    for line in f:
        s = line.split('","', i + 2) if line.startswith('"') else line.split(",", i + 1)
        if s[i].strip('"') in P: out.append(line)
    d = pd.read_csv(io.StringIO("".join(out)), names=h, dtype=str, keep_default_na=False); d.to_pickle(D + f"early_raw_{y}.pkl"); print(y, d.shape)


def count(y):
    from .dmrearly2 import kinds
    K = kinds(); d = pd.read_pickle(D + f"early_raw_{y}.pkl"); q = pd.read_csv(D + f"early_{y}.csv"); q["date"] = q.end.map(lambda v: pd.Timestamp.fromordinal(int(v))); q["days"] = -q.latest; q["kind"] = q.permit.map(K.FACILITY_TYPE_INDICATOR); q["name"] = q.permit.map(K.PERMIT_NAME)
    q = q[q.early & q.flow & (q.kind == "POTW") & (q.days <= 31)]; q["k"] = q.permit + q.date.dt.strftime("%m/%d/%Y"); d["k"] = d.EXTERNAL_PERMIT_NMBR + d.MONITORING_PERIOD_END_DATE
    e = d[(d.PARAMETER_CODE == "50050") & (d.DMR_VALUE_NMBR != "") & d.STATISTICAL_BASE_CODE.isin(["MK", "DB", "AB", "3K"]) & d.k.isin(set(q.k))]; fr = e.DMR_FREQ_OF_ANALYSIS_CODE; e = e[fr.isin(FREQ) | fr.str.startswith(("24", "99", "CN"))]
    s = q[q.k.isin(set(e.k)) & (q.days >= 7)]; s = s.merge(e.drop_duplicates("k")[["k", "DMR_FREQ_OF_ANALYSIS_CODE", "DMR_VALUE_NMBR", "DMR_UNIT_DESC"]], on="k"); s.to_csv(D + f"strict_{y}.csv", index=False)
    print(y, "early public reports with a monthly average flow", len(q), "| strict", len(s), "at", s.permit.nunique(), "plants | same as the month before", (s.prev >= .9).sum()); return s


if __name__ == "__main__":
    if sys.argv[1] == "pull": pull(int(sys.argv[2]), sys.argv[3])
    else:
        A = {y: count(y) for y in map(int, sys.argv[2:])}; pd.set_option("display.width", 220)
        for y, s in A.items(): print(s.sort_values(["permit", "date"])[["permit", "name", "date", "days", "n", "prev", "next", "DMR_FREQ_OF_ANALYSIS_CODE", "DMR_VALUE_NMBR"]].to_string())
        if len(A) == 2: a, b = [set(s.permit) for s in A.values()]; print("in both years", len(a & b), sorted(a & b))
