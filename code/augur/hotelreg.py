"""F709: Connecticut's hotel register (Public Act 26-98).  python -m augur.hotelreg [count|picture|seal]"""
import sys, time
from datetime import datetime
from pathlib import Path
import requests

EXPECTED, WORKPLACES = 600, 409        # the legislature's own fiscal note ("at least 600"); federal count of workplaces, trade group 7211, private, April to June 2026


def count():
    r = requests.get("https://data.ct.gov/resource/ngch-56tr.json", params={"$where": "credentialtype='HMI'", "$limit": 5000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=60).json()
    r = [x for x in r if not x["name"].upper().startswith("UNREGISTERED")]; a = sum(x["active"] == "1" for x in r); print(time.strftime("%Y-%m-%d %H:%M"), "active", a, "other", len(r) - a); return a, len(r) - a


def picture(n=9):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Segoe UI"}); BG = "#fbfaf7"; f = plt.figure(figsize=(12.5, 6.2)); f.patch.set_facecolor(BG); a = f.add_axes([.02, .1, .96, .68]); a.set_facecolor(BG)
    k = [(i // 12, 11 - i % 12) for i in range(EXPECTED)]; a.scatter(*zip(*k), s=100, color="#d5d1c5"); a.scatter(*zip(*k[:n]), s=100, color="#c8472f"); a.set_xlim(-.8, 49.8); a.set_ylim(-.8, 11.8); a.axis("off")
    f.text(.025, .92, "Connecticut's new hotel register on the day the rule starts", fontsize=18, weight="bold"); f.text(.025, .845, f"{n} places are on the list", fontsize=14, color="#c8472f", weight="bold"); f.text(.19, .845, "of at least 600 that the legislature's analysts expected. One dot is one hotel, motel or inn.", fontsize=14, color="#555")
    f.text(.025, .035, "Source: Connecticut license table, read January 1, 2027, 3:00 PM; estimate of 600 from the legislature's fiscal note on Public Act 26-98.", fontsize=10, color="#777"); f.savefig("public_repo/findings/img/hotel-register.png", dpi=120, facecolor=BG)


def seal():
    from . import predictions as P
    how = {"method": "manual", "how": "F709: python -m augur.hotelreg count on the due date or the first day after it"}
    A = [P.P("CTHOTEL-JAN", "Connecticut", "weeks", "2027-01-31", "Between 30 and 260 hotels, motels and inns are on Connecticut's new register at the end of January (most likely 100). The state expects at least 600.", .80, "Nine were on it when the rule started. Two other new state registers had about a third of their half-year number after one month.", "A reminder by mail from the state would fill it quickly.", how, point=100, lo=30, hi=260),
         P.P("CTHOTEL-JAN300", "Connecticut", "weeks", "2027-01-31", "At the end of January, fewer than half of the 600 hotels, motels and inns that Connecticut expects have signed up.", .92, "Nine were on the list when the rule started.", "Hotel chains can sign up many places in one day.", how),
         P.P("CTHOTEL-JUN", "Connecticut", "months", "2027-06-30", "Between 130 and 520 hotels, motels and inns are on Connecticut's new register at the end of June (most likely 320).", .80, "Real estate wholesalers, the last new register, went from 17 to 138 in half a year.", "Small inns may never hear of it.", how, point=320, lo=130, hi=520)]
    have = {c["id"] for r in P._recs() if r["kind"] == "batch" for c in r["payload"]["predictions"]}; A = [c for c in A if c["id"] not in have]
    if A: P._append("batch", dict(made=datetime.now().isoformat(timespec="seconds"), batch=f"HOTEL{datetime.now():%Y%m%d}", predictions=A)); print("sealed", len(A), P.verify())


if __name__ == "__main__": globals()[sys.argv[1] if len(sys.argv) > 1 else "count"]()
