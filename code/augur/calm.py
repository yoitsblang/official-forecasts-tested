"""Three questions to the outage and crash records. Rules: research/calm/PLAN.md
python -m augur.calm onsets 2018 ... | fars   (data only)"""
import io, json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from augur import outagedata as o
O, C, FA, OUT = DATA / "outage", DATA / "calm", DATA / "fars", Path("research/calm")


def dst(day):
    """1 while daylight time holds on that local date (second Sunday of March to first Sunday of November); day = datetime64[D]"""
    day = np.asarray(day, "datetime64[D]"); y = day.astype("datetime64[Y]"); f = lambda m: (y + np.timedelta64(m, "M").astype("timedelta64[M]")).astype("datetime64[D]") if False else (y.astype("datetime64[M]") + m).astype("datetime64[D]"); sun = lambda d: d + (6 - (d.astype(int) + 3) % 7) % 7
    return ((day >= sun(f(2)) + 7) & (day < sun(f(10)))).astype(int)


def onsets(y):
    """every jump of 10 or more homes from one quarter hour to the next; no row means nobody out"""
    G = np.load(O / f"grid/{y}.npy", mmap_mode="r"); R = []
    for a in range(0, len(G), 200):
        x = np.asarray(G[a:a + 200]); bad = x == -2; p = np.maximum(x, 0); d = np.diff(p, axis=1); i, t = np.nonzero((d >= 10) & ~bad[:, 1:] & ~bad[:, :-1]); R.append(pd.DataFrame(dict(i=(i + a).astype("int16"), t=(t + 1).astype("int32"), n=d[i, t].astype("int32"), before=p[i, t].astype("int32"))))
    R = pd.concat(R, ignore_index=True); R.to_parquet(C / f"on{y}.parquet"); print(y, len(R), flush=True)


def fars():
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as p: T = pd.concat(p.map(_fars, range(2001, 2025)), ignore_index=True)
    T.to_parquet(C / "fars.parquet"); print(len(T), T.groupby("y").agg(n=("st", "size"), sig=("signal", "mean"), dead=("dark", "sum"), xy=("lat", lambda s: s.notna().mean())).round(3).T.to_string())


def _fars(y):
    z = zipfile.ZipFile(FA / f"{y}.zip"); g = lambda k: pd.read_csv(io.BytesIO(z.read(next(n for n in z.namelist() if n.lower().split("/")[-1] == k))), encoding="latin1", low_memory=False)
    a, v = g("accident.csv"), g("vehicle.csv"); a.columns, v.columns = [["".join(ch for ch in c if ch.isascii() and (ch.isalnum() or ch == "_")).upper() for c in t] for t in (a, v)]; q = pd.DataFrame(dict(y=y, case=a.ST_CASE, st=a.STATE, fips=a.STATE * 1000 + a.COUNTY, day=pd.to_datetime(dict(year=y, month=a.MONTH, day=a.DAY), errors="coerce"), h=a.HOUR, m=a.MINUTE, lat=pd.to_numeric(a.LATITUDE, errors="coerce"), lon=pd.to_numeric(a.LONGITUD, errors="coerce"), harm=a.HARM_EV, light=a.LGT_COND, weather=a.WEATHER, peds=a.PEDS, dead=a.FATALS))
    q["road"] = a.TWAY_ID.astype(str).str.strip(); q["junction"] = a.RELJCT2 if "RELJCT2" in a else a.REL_JUNC
    if "VTRAFCON" in v: w = v.assign(s=v.VTRAFCON.isin([1, 2, 3]), k=v.VTRAFCON.isin([1, 2, 3]) & v.VTCONT_F.eq(1), stop=v.VTRAFCON.eq(20), none=v.VTRAFCON.eq(0)).groupby("ST_CASE")[["s", "k", "stop", "none"]].max(); q = q.join(w, on="case").rename(columns=dict(s="signal", k="dark"))
    else: s = a.TRA_CONT.isin([1, 2, 3, 4, 5, 6]); q["signal"], q["dark"], q["stop"], q["none"] = s, s & a.T_CONT_F.eq(1), a.TRA_CONT.eq(20), a.TRA_CONT.eq(0)
    q["lat"] = q.lat.where(q.lat.between(18, 72)); q["lon"] = q.lon.where(q.lon.between(-180, -60)); return q


if __name__ == "__main__": k = sys.argv[1]; dict(onsets=lambda: [onsets(int(y)) for y in sys.argv[2:]], fars=fars)[k]()
