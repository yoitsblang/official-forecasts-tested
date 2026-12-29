"""F461: acres of federal land by county in the PILT list. python -m augur.pilt get"""
import re, html, time, sys, urllib.request, pathlib
OUT = pathlib.DATA / "pilt"; RAW = OUT / "raw"
ST = "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR".split()
URL = "https://pilt.doi.gov/counties.cfm?term=%s&state_code=%s&fiscal_yr=%d"

def get(terms=("agency", "county"), years=range(2026, 2009, -1)):
    RAW.mkdir(parents=True, exist_ok=True)
    for t in terms:
        for y in years:
            for s in ST:
                f = RAW / f"{t}_{y}_{s}.htm"
                if f.exists(): continue
                for k in range(4):
                    try:
                        b = urllib.request.urlopen(urllib.request.Request(URL % (t, s, y), headers={"User-Agent": "ResearchClient/1.0"}), timeout=60).read()
                        if len(b) > 8000: f.write_bytes(b); break
                    except Exception as e: print(t, y, s, e, flush=True)
                    time.sleep(20 * (k + 1))
                time.sleep(0.6)
            print(t, y, time.strftime("%H:%M"), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "get": get()
