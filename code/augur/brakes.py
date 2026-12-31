"""F616: New York's elevator brake deadline of January 1, 2027, counted from the city's elevator permit file. python -m augur.brakes"""
import json
import pandas as pd
F = "AUGUR_DATA/elevbuy/elv.csv"; OUT = "research/brakes/"
WIDE = r"PLUNGER|UNINTENDED|\bUCM|ROPE ?-?GRIP|3\.8\.4\.1|(?<![\d.])2\.19|DUAL.{0,8}BRAKE"; NARROW = r"PLUNGER|UNINTENDED|\bUCM|3\.8\.4\.1"; LOCK = r"LOCK.{0,14}MONITOR|MONITOR.{0,20}LOCK|3\.10\.12|DLM"
DEV = r"\b[1-5][A-Z]{1,2}\d{2,7}\b"


def load():
    d = pd.read_csv(F, dtype=str).drop_duplicates("job_filing_number"); d = d[(d.filing_number == "I1") & (d.elevatordevicetype == "Elevator") & d.filingstatus_or_filingincludes.str.contains("Alter", na=False)].copy()
    d["d"] = pd.to_datetime(d.filing_date); d["done"] = pd.to_datetime(d.signedoff_date, errors="coerce"); d["ok"] = pd.to_datetime(d.permit_entire_date, errors="coerce"); d["t"] = d.descriptionofwork.fillna("").str.upper(); d["cost"] = pd.to_numeric(d.estimated_cost, errors="coerce")
    d["wide"], d["narrow"], d["lock"] = d.t.str.contains(WIDE), d.t.str.contains(NARROW), d.t.str.contains(LOCK); d["dev"] = d.t.str.findall(DEV); return d


if __name__ == "__main__":
    d = load(); y = d.d.dt.year; T = pd.DataFrame({k: d[d[k]].groupby(y).size() for k in ("wide", "narrow", "lock")}); T["wide_buildings"] = d[d.wide].groupby(y).bin.nunique(); T["wide_done"] = d[d.wide].groupby(y).done.count(); T["narrow_done"] = d[d.narrow].groupby(y).done.count(); T["narrow_cost"] = d[d.narrow].groupby(y).cost.median(); print(T.to_string())
    r = {}
    for k in ("wide", "narrow"):
        z = d[d[k] & (d.d >= "2024-01-01")]; q = z[z.d >= "2026-01-01"]; r[k] = dict(filings=len(z), buildings=z.bin.nunique(), done=int(z.done.notna().sum()), share_done=round(z.done.notna().mean(), 3), devices=len(set(sum(z.dev, []))), filings_2026=len(q), done_2026=int(q.done.notna().sum()), second_half=round((q.d >= "2026-07-01").mean(), 3), by_month=q.groupby(q.d.dt.month).size().to_dict(), status=z.filing_status.value_counts().head(8).to_dict())
    L = d[d.lock]; r["lock"] = dict(before=int((L.d < "2020-01-01").sum()), after=int((L.d >= "2020-01-01").sum()), y2020=int((L.d.dt.year == 2020).sum()), last_quarter_2019=int(((L.d >= "2019-10-01") & (L.d < "2020-01-01")).sum())); r["guess_A_times"] = round(T.wide[2026] / T.wide[2025], 2)
    json.dump(r, open(OUT + "count.json", "w"), indent=1, default=str); T.to_csv(OUT + "years.csv"); print(json.dumps(r, default=str))
