"""Two checks on the mine safety agency's open files (arlweb.msha.gov/OpenGovernmentData).

python -m augur.minefiles dust    how many company dust readings over the limit were thrown out
python -m augur.minefiles fines   overdue safety fines at mines that still run
Files expected in the folder DATA: CoalDustSamples.zip, AssessedViolations.zip, MinesProdQuarterly.zip.
No mine and no company is named in the output.
"""
import json
import sys
import zipfile
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = DATA / "msha"
END = pd.Timestamp("2026-12-31")
BINS = [0.5, 1.0, 1.3, 1.5, 1.7, 2.0, 3.0, 20.0]


def table(name, cols):
    z = zipfile.ZipFile(DATA / name)
    return pd.read_csv(z.open(z.namelist()[0]), sep="|", usecols=cols, dtype=str, encoding="latin1",
                       on_bad_lines="skip", chunksize=500_000)


def day(x):
    return pd.to_datetime(x, errors="coerce", format="%m/%d/%Y")


def dust():
    cols = ["INSP_IND", "SMP_TAKEN_DT", "CONC", "SMP_TYPE_CD", "VOID_CD", "MINE_ID", "DEVICE_TYPE_CD"]
    parts = []
    for t in table("CoalDustSamples.zip", cols):
        t = t[t.SMP_TYPE_CD.isin(["1", "2"])].copy()
        t["c"], t["d"] = pd.to_numeric(t.CONC, errors="coerce"), day(t.SMP_TAKEN_DT)
        parts.append(t[(t.d >= "2016-08-01") & (t.d <= END) & (t.c > 0) & (t.c <= 20)])
    d = pd.concat(parts)
    d["out"], insp = d.VOID_CD != "?", d.INSP_IND == "Y"
    groups = {"company monitor": d[~insp & (d.DEVICE_TYPE_CD == "CPDM")], "inspector filter": d[insp]}
    res = {}
    for name, g in groups.items():
        over = g[g.c > 1.5]
        by_mine = over.groupby("MINE_ID").out.agg(["sum", "size"]).to_numpy()
        rng = np.random.default_rng(0)
        boot = [by_mine[i].sum(0) for i in rng.integers(0, len(by_mine), (1000, len(by_mine)))]
        k = pd.cut(g.c, BINS)
        res[name] = {
            "readings": len(g), "over the limit": len(over), "of these thrown out": int(over.out.sum()),
            "share": round(over.out.mean(), 4),
            "range by mine": [round(x, 3) for x in np.percentile([b[0] / b[1] for b in boot], [2.5, 97.5])],
            "with code EFI": int((over.out & over.VOID_CD.str.contains("EFI")).sum()),
            "share thrown out by level": {str(a): [int(n), round(s, 3)] for a, n, s in
                                          zip(g.groupby(k).size().index, g.groupby(k).size(), g.groupby(k).out.mean())},
            "over the limit, by year": {int(y): [len(x), round(x.out.mean(), 3)] for y, x in over.groupby(over.d.dt.year)},
        }
    return res


def fines():
    cols = ["MINE_ID", "VIOLATOR_ID", "VIOLATOR_TYPE_CD", "ISSUE_DT", "FINAL_ORDER_DT", "DELINQUENT_DT",
            "CURRENT_ASSESSMENT_AMT", "PAID_PROPOSED_PENALTY_AMT"]
    a = pd.concat(list(table("AssessedViolations.zip", cols)))
    for c in cols[3:6]:
        a[c] = day(a[c])
    due, paid = (pd.to_numeric(a[c], errors="coerce").fillna(0) for c in cols[6:])
    a["due"], a["owe"] = due, (due - paid).clip(lower=0)
    late = a[(a.FINAL_ORDER_DT <= END) & (a.DELINQUENT_DT <= END - pd.Timedelta(days=90))]
    recent = late[late.ISSUE_DT.dt.year.between(2015, 2024)]
    ops = late[(late.VIOLATOR_TYPE_CD == "Operator") & (late.owe > 0)]
    p = pd.concat(list(table("MinesProdQuarterly.zip", ["MINE_ID", "CAL_YR", "HOURS_WORKED"])))
    p = p[(p.CAL_YR == "2026") & (pd.to_numeric(p.HOURS_WORKED, errors="coerce") > 0)]
    run = ops[ops.MINE_ID.isin(p.MINE_ID)]
    now = a[(a.VIOLATOR_TYPE_CD == "Operator") & (a.ISSUE_DT.dt.year == 2026)][["MINE_ID", "VIOLATOR_ID"]].drop_duplicates()
    same = run.merge(now, on=["MINE_ID", "VIOLATOR_ID"])
    g = same.groupby("MINE_ID").owe.sum()
    return {
        "owed on all overdue fines": round(late.owe.sum()),
        "share unpaid, violations of 2015 to 2024": round(recent.owe.sum() / recent.due.sum(), 4),
        "mines with hours in 2026": [run.MINE_ID.nunique(), round(run.owe.sum())],
        "same operator cited again in 2026": [len(g), round(g.sum())],
        "of these over 100,000 dollars": [int((g > 1e5).sum()), round(g[g > 1e5].sum())],
        "middle mine": round(g.median()),
    }


if __name__ == "__main__":
    for what in sys.argv[1:] or ["dust", "fines"]:
        out = {"dust": dust, "fines": fines}[what]()
        f = ROOT / {"dust": "research/coaldust/count.json", "fines": "research/minefines/count.json"}[what]
        f.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(what, json.dumps(out))
