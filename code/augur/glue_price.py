"""Day-ahead power prices, hourly, from SMARD (Germany's grid agency, CC BY 4.0), one request at a time -> AUGUR_DATA/together/price_<zone>.parquet"""
import json, sys, time, urllib.request as U
from pathlib import Path
from .paths import DATA
import pandas as pd
C = DATA / "together"; Z = dict(DE=4169, NL=256, DK=252, BE=4996, FR=254, AT=4170, PL=257)
get = lambda u: json.loads(U.urlopen(U.Request(u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=60).read())
for c in sys.argv[1:] or Z:
    f = C / f"price_{c}.parquet"; b = f"https://www.smard.de/app/chart_data/{Z[c]}/DE/"; L = []
    if f.exists(): continue
    T = [t for t in get(b + "index_hour.json")["timestamps"] if t >= 1.6e12]
    for t in T:
        for k in range(4):
            try: L += get(b + f"{Z[c]}_DE_hour_{t}.json")["series"]; break
            except Exception as e: time.sleep(5 * (k + 1))
        time.sleep(.3)
    x = pd.DataFrame(L, columns=["t", "eur"]).dropna(); x["t"] = pd.to_datetime(x.t, unit="ms"); x = x.drop_duplicates("t").set_index("t"); x.to_parquet(f); print(c, len(T), len(x), x.index.min(), x.index.max(), x.eur.describe().round(1).to_dict(), flush=True)
