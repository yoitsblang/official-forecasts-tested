"""College data: quarterly federal loan and Pell volume by school, cash monitoring lists (public files, studentaid.gov).
usage: python -m augur.collegeget
Files land in AUGUR_DATA/college. A file already there is not fetched again."""
import time, urllib.request, urllib.parse, urllib.error
from pathlib import Path
from .paths import DATA
ROOT = DATA / "college"
BASE = "https://studentaid.gov/sites/default/files/"
LIB = "fsawg/datacenter/library/"

def loan_urls():
    for y in range(2006, 2027):
        for q in (1, 2, 3, 4):
            if y == 2026 and q > 1: continue
            if y >= 2018: u = f"{LIB}dl-dashboard-ay{y}-{y+1}-q{q}.xls"
            elif y >= 2014: u = f"{LIB}DL_Dashboard_AY{y}_{y+1}_Q{q}.xls"
            else: u = f"DL_Dashboard_AY{y}_{y+1}_Q{q}.xls"
            yield f"loans/dl_{y}q{q}.xls", u
            if y <= 2009: yield f"loans/fl_{y}q{q}.xls", f"FL_Dashboard_AY{y}_{y+1}_Q{q}.xls"

def grant_urls():
    nolib = {(2013, 3), (2014, 1)}
    for y in range(2006, 2027):
        for q in (1, 2, 3, 4):
            if y == 2026 and q > 1: continue
            a, b = f"{y%100:02d}", f"{(y+1)%100:02d}"
            if y >= 2018: u = f"{LIB}grants-ay{a}-{b}-q{q}.xls"
            else: u = ("" if (y <= 2012 or (y, q) in nolib) else LIB) + f"Q{q}{a}{b}AY.xls"
            yield f"grants/gr_{y}q{q}.xls", u

HCM = """2026-09 Schools-on-hcm-sep-2026.xlsx|2026-06 Schools-on-hcm-jun-2026.xlsx|2026-03 Schools-on-hcm-mar-2026.xlsx|2025-12 Schools-on-hcm-dec-2025.xlsx|2025-09 Schools-on-hcm-sept-2025.xlsx|2025-06 schools-on-hcm-june-2025.xlsx|2025-03 Schools-On-HCM-March-2025.xlsx|2024-12 Schools-on-HCM-December-2024.xls|2024-09 Schools-on-HCM-September-2024.xlsx|2024-06 Schools-on-HCM-June%202024.xlsx|2024-03 Schools-on-HCM-March%202024.xlsx|2023-12 Schools-on-HCM-December2023.xlsx|2023-09 Schools-on-HCM-September2023.xlsx|2023-06 Schools-on-HCM-June2023.xlsx|2023-03 Schools-on-HCM-March-2023.xls|2022-12 Schools-on-HCM-December-2022.xls|2022-09 Schools-on-HCM-September-2022.xls|2022-06 Schools-on-HCM-June%202022.xlsx|2022-03 Schools-on-HCM-March-2022.xls|2021-12 Schools-on-HCM-Dec-2021.xls|2021-09 Schools-on-HCM-Sept-2021.xls|2021-06 schools-on-hcm-june-2021.xlsx|2021-03 Schools-on-HCM-March-2021.xls|2020-12 Schools-on-HCM-Dec-2020.xls|2020-09 Schools-on-HCM-Sept-2020.xls|2020-06 Schools-on-HCM-June-2020.xls|2020-03 Schools-on-HCM-Mar-2020.xls|2019-12 Schools-on-HCM-Dec-2019.xls|2019-09 Schools-on-HCM-Sept-2019.xls|2019-06 Schools-on-HCM-June-2019.xls|2019-03 schools-on-hcm-03012019.xls|2018-12 @HCM/SchoolsonHCM1orHCM212012018.xlsx|2018-09 @HCM/SchoolsonHCM1orHCM209012018.xlsx|2018-06 @HCM/HCM1orHCM2_2018_06_01.xls|2018-03 @HCM/SchoolsonHCM1orHCM203012018.xls|2017-12 @HCM/SchoolsonHCM1orHCM2_12012017.xls|2017-09 @HCM/SchoolsonHCM1orHCM209012017.xls|2017-06 @HCM/SchoolsonHCM1orHCM2060117.xls|2017-03 @HCM/SchoolsonHCM1orHCM2030117.xls|2016-12 SchoolsonHCM1orHCM2120116.xls|2016-09 Schools-on-HCM1-HCM2-09-01-16.xls|2016-06 schools-on-hcm1-hcm2-20160601.xlsx|2016-03 SchoolsonHCM1orHCM2030116.xls|2015-12 SchoolsonHCM1orHCM2120115.xls|2015-09 SchoolsonHCM1orHCM2090115.xls|2015-06 SchoolsonHCM1orHCM2060115.xls|2015-03 SchoolsonHCM1orHCM2.xls"""

def hcm_urls():
    for ln in HCM.split("|"):
        ym, u = ln.split(" ", 1)
        yield f"hcm/hcm_{ym}.{u.rsplit('.',1)[1]}", u.replace("@", LIB)

def main():
    todo = [*loan_urls(), *grant_urls(), *hcm_urls()]
    bad = 0; got = 0
    for name, u in todo:
        f = ROOT / name
        if f.exists() and f.stat().st_size > 5000: continue
        f.parent.mkdir(parents=True, exist_ok=True)
        try:
            r = urllib.request.urlopen(urllib.request.Request(BASE + u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=60)
            b = r.read()
            if b[:4] not in (b"\xd0\xcf\x11\xe0", b"PK\x03\x04"): raise ValueError("not a workbook: " + repr(b[:30]))
            f.write_bytes(b); got += 1
        except Exception as e:
            bad += 1; print("miss", name, u, repr(e)[:90], flush=True)
            if bad > 25: print("too many misses, stop"); break
        time.sleep(0.4)
    print("have", sum(1 for n, _ in todo if (ROOT / n).exists()), "of", len(todo), "new", got, "missed", bad)

if __name__ == "__main__":
    main()
