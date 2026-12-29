"""Study F474, finding 116: Connecticut's individual river discharge permits (NPDES) past their end date.
python -m augur.riverpermits get | count     (EPA's ECHO download, about 360 MB)"""
import sys, json, zipfile
from pathlib import Path
from .paths import DATA
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; Z = DATA / "dmr/npdes_downloads.zip"; OUT = ROOT / "research/oldpermits/audit.json"
if not Z.parent.exists(): Z = ROOT / "data/npdes_downloads.zip"
URL = "https://echo.epa.gov/files/echodownloads/npdes_downloads.zip"; ASOF = pd.Timestamp("2026-12-20")


def get():
    import urllib.request
    Z.parent.mkdir(parents=True, exist_ok=True); r = urllib.request.Request(URL, headers={"User-Agent": "ResearchClient/1.0"})
    with urllib.request.urlopen(r, timeout=120) as q, open(Z, "wb") as f:
        while b := q.read(1 << 20): f.write(b)


def current(d):
    "Individual permits in force. VERSION_NMBR 0 is the current version; 1, 2, 3 ... are earlier ones."
    d = d[(d.PERMIT_TYPE_CODE == "NPD") & (d.VERSION_NMBR == "0") & d.PERMIT_STATUS_CODE.isin(["EFF", "ADC", "EXP"])].copy()
    d["end"] = pd.to_datetime(d.EXPIRATION_DATE, errors="coerce"); d["state"] = d.EXTERNAL_PERMIT_NMBR.str[:2]; return d


def overdue(d, day=ASOF): return d.end < day - pd.Timedelta(days=180)


def count():
    c = ["EXTERNAL_PERMIT_NMBR", "VERSION_NMBR", "PERMIT_TYPE_CODE", "PERMIT_STATUS_CODE", "MAJOR_MINOR_STATUS_FLAG", "FACILITY_TYPE_INDICATOR", "ISSUE_DATE", "EXPIRATION_DATE"]
    d = pd.read_csv(zipfile.ZipFile(Z).open("ICIS_PERMITS.csv"), dtype=str, encoding="latin1", usecols=c); a = current(d); ct = a[a.state == "CT"]; o = ct[overdue(ct)]
    old = lambda y: int((ct.end < ASOF - pd.DateOffset(years=y)).sum()); every = d[(d.PERMIT_TYPE_CODE == "NPD") & d.EXTERNAL_PERMIT_NMBR.str.startswith("CT")]
    r = dict(permits=len(ct), past_end=int((ct.end < ASOF).sum()), overdue=len(o), share=round(100 * len(o) / len(ct), 1), over5=old(5), over10=old(10),
             sewage=int((ct.FACILITY_TYPE_INDICATOR == "POTW").sum()), sewage_overdue=int((o.FACILITY_TYPE_INDICATOR == "POTW").sum()), marked=o.PERMIT_STATUS_CODE.value_counts().to_dict(),
             signed={int(k): int(v) for k, v in every.ISSUE_DATE.str[-4:].value_counts().sort_index().items() if int(k) >= 2015},
             stamford=ct[ct.EXTERNAL_PERMIT_NMBR.isin(["CT0101087", "CT0030279"])][["EXTERNAL_PERMIT_NMBR", "PERMIT_STATUS_CODE", "EXPIRATION_DATE"]].values.tolist())
    print(json.dumps(r, indent=1)); OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(json.dumps(r, indent=1), encoding="utf-8")


if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
