"""Nursing homes: daily payroll hours of every US nursing home, 2017 on (public files, data.cms.gov). python -m augur.nursingget
Each quarter is fetched once, turned into a small table in AUGUR_DATA/nursing/day, and the big text file is removed."""
import re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

ROOT = DATA / "nursing"; RAW = ROOT / "pbj"; DAY = ROOT / "day"
H = ["Hrs_RNDON", "Hrs_RNadmin", "Hrs_RN", "Hrs_LPNadmin", "Hrs_LPN", "Hrs_CNA", "Hrs_NAtrn", "Hrs_MedAide"]


def quarter(u):
    n = u.rsplit("/", 1)[1]; known = {"2qky-49qq.csv": "2020Q3"}; m = re.search(r"(20\d\d)_?Q(\d)|Q(\d)_(20\d\d)", n, re.I)
    return known.get(n) or (f"{m[1]}Q{m[2]}" if m[1] else f"{m[4]}Q{m[3]}")


def one(u):
    q = quarter(u); out = DAY / f"{q}.parquet"; f = RAW / f"{q}.csv"
    if out.exists(): return q, "have"
    for k in range(5):
        if f.exists() and q == "2017Q1" and f.stat().st_size > 3e8: break
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=180) as r, open(f, "wb") as w:
                while b := r.read(1 << 20): w.write(b)
            break
        except Exception as e: print(q, "retry", k, str(e)[:80], flush=True); time.sleep(20 * (k + 1))
    P = []; head = pd.read_csv(f, nrows=0, encoding="latin-1").columns; low = {c.lower().replace("lpn_admin", "lpnadmin").replace("na_trn", "natrn").replace("rn_donadmin", "rndon"): c for c in head}; ctr = [low.get((h + "_ctr").lower()) for h in H]
    use = [low[c.lower()] for c in ["PROVNUM", "STATE", "WorkDate", "MDScensus"] + H] + [c for c in ctr if c]
    for c in pd.read_csv(f, usecols=use, dtype={low["provnum"]: str, low["workdate"]: str}, encoding="latin-1", chunksize=400_000, low_memory=False):
        c = c.rename(columns={v: k for k, v in low.items()}); d = pd.DataFrame(dict(home=c.provnum.str.strip().str.zfill(6), state=c.state, date=pd.to_datetime(c.workdate, format="%Y%m%d"), census=pd.to_numeric(c.mdscensus, errors="coerce").astype("float32")))
        for h in H: d[h[4:].lower()] = pd.to_numeric(c[h.lower()], errors="coerce").astype("float32")
        d["agency"] = sum(pd.to_numeric(c[x.lower()], errors="coerce").fillna(0) for x in ctr if x).astype("float32") if any(ctr) else np.float32(np.nan); P.append(d)
    d = pd.concat(P, ignore_index=True); d["state"] = d.state.astype("category"); d.to_parquet(out, index=False); mb = f.stat().st_size / 1e6; f.unlink(); return q, f"rows {len(d)} homes {d.home.nunique()} days {d.date.nunique()} {d.date.min().date()} {d.date.max().date()} MB {mb:.0f}"


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True); DAY.mkdir(parents=True, exist_ok=True); U = (ROOT / "urls.txt").read_text().split(); U = sorted(U, key=lambda u: (quarter(u)[-1] not in "4", quarter(u)))      # the Christmas quarters first
    with ThreadPoolExecutor(2) as ex:
        for q, s in ex.map(one, U): print(time.strftime("%H:%M:%S"), q, s, flush=True)
    print("ALL DONE", len(list(DAY.glob("*.parquet"))))
