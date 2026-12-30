"""F582: which ways of paying have data on every day of a month, per subway station, against the monthly table. python -m augur.subwaymonths get | test"""
import calendar, random, sys, time, io
from pathlib import Path
from .paths import DATA
import pandas as pd, requests
D = DATA / "subwaymonths"
MONTHS = [f"{y}{m:02d}" for y in range(2021, 2027) for m in range(1, 13) if "202112" <= f"{y}{m:02d}" <= "202611"]
PICK = sorted(random.Random(582).sample(MONTHS, 12))


def get(step=4):
    """a few days at a time: the server gives up on a whole month"""
    for ym in PICK:
        f = D / f"days_{ym}.csv"
        if f.exists(): continue
        y, m = int(ym[:4]), int(ym[4:]); i = "5wq4-mkjj" if y >= 2025 else "wujg-7c2s"; last = calendar.monthrange(y, m)[1]; t = time.time(); parts = []
        for a in range(1, last + 1, int(step)):
            b = min(a + int(step) - 1, last)
            for k in range(5):
                try: r = requests.get(f"https://data.ny.gov/resource/{i}.csv", params={"$select": "station_complex_id,payment_method,date_trunc_ymd(transit_timestamp) as day,sum(ridership) as r", "$where": f"transit_timestamp between '{y}-{m:02d}-{a:02d}T00:00:00' and '{y}-{m:02d}-{b:02d}T23:59:59'", "$group": "station_complex_id,payment_method,day", "$limit": 200000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=290); r.raise_for_status(); parts.append(pd.read_csv(io.StringIO(r.text), dtype=str)); break
                except Exception as e: print(ym, a, repr(e)[:100], flush=True); time.sleep(20)
            else: break
            time.sleep(1)
        else: pd.concat(parts).to_csv(f, index=False); print(ym, sum(map(len, parts)), round(time.time() - t), flush=True)
    print("done", len(PICK))


def test():
    M = pd.read_csv(D / "monthly.csv", dtype=str); M["ym"] = M.month.str[:4] + M.month.str[5:7]; M["mon"] = M.ridership.astype(float); ever = set(M.station_complex_id); R = []
    for ym in PICK:
        f = D / f"days_{ym}.csv"
        if not f.exists(): continue
        d = pd.read_csv(f, dtype=dict(station_complex_id=str)); last = calendar.monthrange(int(ym[:4]), int(ym[4:]))[1]; g = d.groupby(["station_complex_id", "payment_method"]).agg(days=("day", "nunique"), r=("r", "sum")).unstack(); g.columns = [f"{a}_{b}" for a, b in g.columns]; g = g.reindex(columns=["days_metrocard", "days_omny", "r_metrocard", "r_omny"]).fillna(0); g["ym"] = ym; g["last"] = last; R.append(g.reset_index())
    g = pd.concat(R); g = g[g.station_complex_id.isin(ever)].merge(M[["ym", "station_complex_id", "mon"]], how="left", on=["ym", "station_complex_id"])
    g["all"] = g.r_metrocard + g.r_omny; a = g.days_metrocard == g["last"]; b = g.days_omny == g["last"]; g["rule"] = g.r_metrocard * a + g.r_omny * b; near = lambda x, y: (x - y).abs() <= .01 * y.clip(lower=1)
    g["odd"] = g.mon.isna() | (g.mon < .95 * g["all"]); g["ok"] = (g.mon.isna() & (g.rule == 0)) | (g.mon.notna() & near(g.mon, g.rule)); g["gapdays"] = pd.concat([g["last"] - g.days_metrocard, g["last"] - g.days_omny], axis=1).max(axis=1)
    print("months", PICK, "station-months", len(g)); print(f"A right {g.ok.mean():.4f} ({(~g.ok).sum()} wrong)"); o = g[g.odd]; print(f"B odd {len(o)}, explained {o.ok.mean():.3f}"); print(f"C odd ones with a gap of at most 3 days {(o.gapdays.between(1, 3)).mean():.3f}; gaps", o.gapdays.value_counts().sort_index().to_dict())
    print("sum as it stands within 1% for the not odd ones", near(g.mon, g["all"])[~g.odd].mean()); print(g[~g.ok].head(25).to_string()); g.to_pickle(D / "rule.pkl")


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
