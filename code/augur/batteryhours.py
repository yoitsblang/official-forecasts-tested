"""F481: did Connecticut's paid batteries run in the grid's highest hours? Rules: research/batteryhours/PLAN.md.
python -m augur.batteryhours get | count"""
import json, sys, urllib.request
import numpy as np, pandas as pd
D = "AUGUR_DATA/ess/"; GRID = "AUGUR_DATA/misses/pudl/eia930.parquet"

def get():
    for f, i in (("shape", "jjyf-pk6e"), ("events", "fp4w-6kus"), ("enroll", "uy2c-bbdw")):
        open(D + f + ".csv", "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://data.ct.gov/resource/{i}.csv?$limit=600000", headers={"User-Agent": "ResearchClient/1.0"}), timeout=300).read())

def grid():
    x = pd.read_parquet(GRID, columns=["balancing_authority_code_eia", "datetime_utc", "demand_reported_mwh"], filters=[("balancing_authority_code_eia", "==", "ISNE")])
    s = x.dropna().set_index("datetime_utc").demand_reported_mwh; s.index = (s.index - pd.Timedelta(hours=1)).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); s = s[~s.index.duplicated()].sort_index(); return s[s.between(5000, 30000)]

def shape():
    d = pd.read_csv(D + "shape.csv"); d.columns = ["date", "t", "kw", "sector"]; d["h"] = pd.to_datetime(d.t).dt.floor("h"); return (-d.groupby(["h", "sector"]).kw.mean()).unstack() / 1000

def count():
    g, b = grid(), shape(); print("grid", g.index[0], g.index[-1], "battery", b.index[0], b.index[-1], b.shape, list(b)); b["all"] = b.sum(axis=1); ev = pd.read_csv(D + "events.csv"); ev = ev[ev.event_status == "Completed"]; out = {}
    for y in (2023, 2024, 2025, 2026):
        s = g[str(y)]; top = s.groupby(s.index.date).idxmax(); top = s.loc[top].sort_values(ascending=False).head(10); su = b[(b.index.year == y) & b.index.month.isin([6, 7, 8, 9])]; best = su["all"].max(); r = []
        for t, v in top.items():
            o = b["all"].get(t, np.nan); day = b["all"][str(t.date())] if str(t.date()) in b.index.strftime("%Y-%m-%d") else pd.Series([np.nan]); e = ev[ev.event_date_et.str[:10] == str(t.date())]; inside = [f"{x.event_type[:1]}{x.edc[:2]}{x.start_et[11:16]}-{x.end_et[11:16]}" for x in e.itertuples()]
            r.append([str(t)[:16], int(v), round(o, 1), round(day.max(), 1), str(day.idxmax())[11:16] if day.notna().any() else "", bool(o >= .25 * best), inside])
        out[y] = {"best": round(best, 1), "top": r}; print(y, "best hour", round(best, 1)); [print("  ", *q) for q in r]
        pl = [b["all"].get(t - pd.Timedelta(days=7), np.nan) for t in top.index]; print("   placebo a week earlier", np.round(pl, 1), " all weekdays 17-20:", round(su["all"][(su.index.hour.isin([17, 18, 19])) & (su.index.dayofweek < 5)].mean(), 1))
    print(b[(b.index.month.isin([6, 7, 8, 9]))].groupby([b.index[b.index.month.isin([6, 7, 8, 9])].year]).max().round(1)); json.dump(out, open("research/batteryhours/audit.json", "w"), indent=1, default=float)

if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
